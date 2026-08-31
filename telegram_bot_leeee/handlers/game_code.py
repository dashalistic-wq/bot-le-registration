from aiogram import F, Router
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database.db import async_session_maker, update_game_score
from games_logic.code_game import CodeGameEngine
import keyboards as kb

router = Router()


class CodeGameState(StatesGroup):
    playing = State()


@router.callback_query(F.data == "play_code")
async def start_code_game(callback: CallbackQuery, state: FSMContext):
    engine = CodeGameEngine(length=4, max_attempts=8)
    secret = engine.generate_code()

    await state.set_state(CodeGameState.playing)
    await state.update_data(
        secret_code=secret, attempts=0, max_attempts=engine.max_attempts
    )

    await callback.message.edit_text(
        "🔢 **Игра «Код» началась!**\n\n"
        "Я загадал секретный код из 4 цифр (цифры могут повторяться).\n"
        f"У тебя {engine.max_attempts} попыток.\n\n"
        "Отправь мне 4 цифры в чат, чтобы сделать попытку.",
        reply_markup=kb.in_game_code_kb,
        parse_mode="Markdown",
    )
    await callback.answer()


@router.message(CodeGameState.playing, F.text.regexp(r"^\d{4}$"))
async def process_code_guess(message: Message, state: FSMContext):
    data = await state.get_data()
    secret = data["secret_code"]
    attempts = data["attempts"] + 1
    max_attempts = data["max_attempts"]

    guess = message.text
    engine = CodeGameEngine(length=4, max_attempts=max_attempts)

    exact, partial = engine.check_guess(secret, guess)

    if exact == 4:
        # Угадал!
        score = engine.calculate_score(attempts, is_win=True)
        async with async_session_maker() as session:
            await update_game_score(
                session, message.from_user.id, "code", score, result_val=attempts
            )

        await message.answer(
            f"🎉 **Правильно!** Код разгадан за {attempts} попыток.\n"
            f"Ты заработал {score} очков!\n\n"
            f"Секретный код: {secret}",
            reply_markup=kb.games_menu_kb,
            parse_mode="Markdown",
        )
        await state.clear()
        return

    # Не угадал
    if attempts >= max_attempts:
        async with async_session_maker() as session:
            await update_game_score(
                session, message.from_user.id, "code", 0
            )  # проигрыш

        await message.answer(
            f"❌ **Попытки закончились!**\n"
            f"Правильный код был: {secret}\n\n"
            f"Повезет в следующий раз!",
            reply_markup=kb.games_menu_kb,
            parse_mode="Markdown",
        )
        await state.clear()
        return

    await state.update_data(attempts=attempts)

    await message.answer(
        f"Попытка {attempts}/{max_attempts}: {guess}\n"
        f"🎯 На месте: {exact}\n"
        f"↔️ Цифра есть, но не на месте: {partial}",
        reply_markup=kb.in_game_code_kb,
    )


@router.message(CodeGameState.playing)
async def invalid_code_format(message: Message):
    await message.answer("⚠️ Пожалуйста, введи ровно 4 цифры (например: 1234).")


@router.callback_query(F.data == "code_surrender")
async def surrender_code_game(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    if not data:
        await callback.answer("Игра уже закончена.", show_alert=True)
        return

    secret = data.get("secret_code")

    async with async_session_maker() as session:
        await update_game_score(session, callback.from_user.id, "code", 0)

    await state.clear()
    await callback.message.edit_text(
        f"🏳️ **Ты сдался.**\n" f"Правильный код был: {secret}",
        reply_markup=kb.games_menu_kb,
        parse_mode="Markdown",
    )
    await callback.answer()
