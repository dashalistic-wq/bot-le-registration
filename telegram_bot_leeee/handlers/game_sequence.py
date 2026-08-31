from aiogram import F, Router
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database.db import async_session_maker, update_game_score
from games_logic.sequence_game import SequenceGameEngine
import keyboards as kb

router = Router()


class SequenceGameState(StatesGroup):
    playing = State()


@router.callback_query(F.data == "play_sequence")
async def start_sequence_game(callback: CallbackQuery, state: FSMContext):
    engine = SequenceGameEngine()
    task = engine.get_random_task()

    await state.set_state(SequenceGameState.playing)
    await state.update_data(task=task)

    seq_str = " → ".join(map(str, task["sequence"])) + " → ?"

    await callback.message.edit_text(
        f"🔢 **Игра «Следующее число»**\n\n"
        f"Сложность: {task['difficulty']}\n\n"
        f"Продолжи последовательность:\n`{seq_str}`\n\n"
        f"Напиши правильный ответ в чат.",
        reply_markup=kb.in_game_sequence_kb,
        parse_mode="Markdown",
    )
    await callback.answer()


@router.message(SequenceGameState.playing, F.text.regexp(r"^-?\d+$"))
async def process_sequence_guess(message: Message, state: FSMContext):
    data = await state.get_data()
    task = data.get("task")
    if not task:
        return

    engine = SequenceGameEngine()
    guess = int(message.text)

    if engine.check_answer(task, guess):
        score = engine.calculate_score(task["difficulty"])
        async with async_session_maker() as session:
            await update_game_score(session, message.from_user.id, "sequence", score)

        await message.answer(
            f"🎉 **Правильно!**\n\n"
            f"Объяснение: {task['explanation']}\n\n"
            f"Ты заработал {score} очков!",
            reply_markup=kb.games_menu_kb,
            parse_mode="Markdown",
        )
        await state.clear()
    else:
        await message.answer(
            "❌ Неверно. Попробуй еще раз или нажми «Сдаться».",
            reply_markup=kb.in_game_sequence_kb,
        )


@router.message(SequenceGameState.playing)
async def invalid_sequence_format(message: Message):
    await message.answer("⚠️ Пожалуйста, введи только число (например: 42).")


@router.callback_query(F.data == "sequence_surrender")
async def surrender_sequence_game(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    if not data:
        await callback.answer("Игра уже закончена.", show_alert=True)
        return

    task = data.get("task")

    async with async_session_maker() as session:
        await update_game_score(session, callback.from_user.id, "sequence", 0)

    await state.clear()
    await callback.message.edit_text(
        f"🏳️ **Ты сдался.**\n"
        f"Правильный ответ был: {task['answer']}\n"
        f"Объяснение: {task['explanation']}",
        reply_markup=kb.games_menu_kb,
        parse_mode="Markdown",
    )
    await callback.answer()
