from aiogram import F, Router
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database.db import async_session_maker, update_game_score
from games_logic.connections_game import ConnectionsGameEngine
import keyboards as kb

router = Router()


class ConnectionsGameState(StatesGroup):
    playing = State()


@router.callback_query(F.data == "play_connections")
async def start_connections_game(callback: CallbackQuery, state: FSMContext):
    engine = ConnectionsGameEngine()
    task = engine.get_random_task()

    await state.set_state(ConnectionsGameState.playing)
    await state.update_data(task=task)

    words_str = " — ? — ".join(task["words"])

    await callback.message.edit_text(
        f"🔗 **Игра «Слова-связки»**\n\n"
        f"Найдите слово, которое связывает все эти слова. Оно должно образовывать устойчивое словосочетание с каждым из них.\n\n"
        f"Загадка:\n**{words_str}**\n\n"
        f"Напиши правильный ответ в чат.",
        reply_markup=kb.in_game_connections_kb,
        parse_mode="Markdown",
    )
    await callback.answer()


@router.message(ConnectionsGameState.playing, F.text)
async def process_connections_guess(message: Message, state: FSMContext):
    data = await state.get_data()
    task = data.get("task")
    if not task:
        return

    engine = ConnectionsGameEngine()
    guess = message.text

    if engine.check_answer(task, guess):
        score = engine.calculate_score(task["difficulty"])
        async with async_session_maker() as session:
            await update_game_score(session, message.from_user.id, "connections", score)

        full_chain = f" — **{task['answer']}** — ".join(task["words"])

        await message.answer(
            f"🎉 **Правильно!**\n\n"
            f"Связка: {full_chain}\n\n"
            f"Ты заработал {score} очков!",
            reply_markup=kb.games_menu_kb,
            parse_mode="Markdown",
        )
        await state.clear()
    else:
        await message.answer(
            "❌ Неверно. Попробуй еще раз или нажми «Сдаться».",
            reply_markup=kb.in_game_connections_kb,
        )


@router.callback_query(F.data == "connections_surrender")
async def surrender_connections_game(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    if not data:
        await callback.answer("Игра уже закончена.", show_alert=True)
        return

    task = data.get("task")

    async with async_session_maker() as session:
        await update_game_score(session, callback.from_user.id, "connections", 0)

    await state.clear()
    full_chain = f" — **{task['answer']}** — ".join(task["words"])
    await callback.message.edit_text(
        f"🏳️ **Ты сдался.**\n" f"Правильный ответ был: {full_chain}",
        reply_markup=kb.games_menu_kb,
        parse_mode="Markdown",
    )
    await callback.answer()
