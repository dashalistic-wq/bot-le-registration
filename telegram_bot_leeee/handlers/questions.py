from aiogram import F, Router
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database.db import async_session_maker, get_all_admins
from database.models import Question
import keyboards as kb

router = Router()


class AskQuestionState(StatesGroup):
    waiting_for_text = State()


@router.message(F.text == "❓ Задать вопрос")
async def start_ask_question(message: Message, state: FSMContext):
    await state.set_state(AskQuestionState.waiting_for_text)
    await message.answer(
        "Напиши свой вопрос, и кто-нибудь из администраторов обязательно тебе ответит:",
        reply_markup=kb.ReplyKeyboardMarkup(
            keyboard=[[kb.KeyboardButton(text="❌ Отмена")]], resize_keyboard=True
        ),
    )


@router.message(F.text == "❌ Отмена", AskQuestionState.waiting_for_text)
async def cancel_ask_question(message: Message, state: FSMContext):
    await state.clear()
    is_admin = False  # Or fetch from DB to show admin button
    from database.models import User

    async with async_session_maker() as session:
        user = await session.get(User, message.from_user.id)
        if user:
            is_admin = user.is_admin
    await message.answer("Отменено.", reply_markup=kb.get_main_kb(is_admin))


@router.message(AskQuestionState.waiting_for_text)
async def process_ask_question(message: Message, state: FSMContext):
    question_text = message.text
    user_id = message.from_user.id

    async with async_session_maker() as session:
        # Check admin for keyboard return
        from database.models import User

        user = await session.get(User, message.from_user.id)
        is_admin = user.is_admin if user else False
        username_str = (
            f"@{user.username}" if user and user.username else f"User {user_id}"
        )

        # Save question
        new_q = Question(user_id=user_id, text=question_text)
        session.add(new_q)
        await session.commit()
        await session.refresh(new_q)
        q_id = new_q.id

        admins = await get_all_admins(session)

    await state.clear()
    await message.answer(
        "✅ Твой вопрос отправлен администраторам! Ожидай ответа.",
        reply_markup=kb.get_main_kb(is_admin),
    )

    # Notify admins
    # Note: in real app, we should use a broadcaster or just loop
    # For now, we assume dp or bot instance is available.
    # The message should just be sent via the message bot instance:
    for admin in admins:
        try:
            await message.bot.send_message(
                admin.telegram_id,
                f"🚨 **Новый вопрос** от {username_str}:\n\n{question_text}",
                reply_markup=kb.get_answer_kb(q_id),
                parse_mode="Markdown",
            )
        except Exception:
            pass  # Admin blocked bot or something
