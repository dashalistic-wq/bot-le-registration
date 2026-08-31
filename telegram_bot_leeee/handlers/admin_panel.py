from aiogram import F, Router
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database.db import async_session_maker
from database.models import User, Question
from handlers.admin_filters import IsAdminFilter, IsMainAdminFilter
from sqlalchemy import select
import keyboards as kb

router = Router()
router.message.filter(IsAdminFilter())
router.callback_query.filter(IsAdminFilter())


class AdminAddState(StatesGroup):
    username = State()


class AdminRemoveState(StatesGroup):
    username = State()


class BroadcastState(StatesGroup):
    text = State()


class AnswerQuestionState(StatesGroup):
    question_id = State()
    text = State()


@router.message(F.text == "🛡 Админ-панель")
async def show_admin_panel(message: Message):
    async with async_session_maker() as session:
        user = await session.get(User, message.from_user.id)
        is_main = user.is_main_admin if user else False

    kb_markup = kb.main_admin_panel_kb if is_main else kb.admin_panel_kb
    await message.answer(
        "Добро пожаловать в Админ-панель. Выберите действие:", reply_markup=kb_markup
    )


# --- Управление админами (Только для Главного) ---


@router.callback_query(F.data == "admin_add", IsMainAdminFilter())
async def add_admin_start(callback: CallbackQuery, state: FSMContext):
    await state.set_state(AdminAddState.username)
    await callback.message.answer(
        "Введи @username пользователя, которого хочешь назначить администратором:"
    )
    await callback.answer()


@router.message(AdminAddState.username, IsMainAdminFilter())
async def add_admin_process(message: Message, state: FSMContext):
    target_username = message.text.replace("@", "")
    async with async_session_maker() as session:
        stmt = select(User).where(User.username == target_username)
        result = await session.execute(stmt)
        target = result.scalars().first()

        if not target:
            await message.answer(
                f"Пользователь с ником @{target_username} не найден в базе. Он должен хотя бы раз запустить бота."
            )
        else:
            target.is_admin = True
            await session.commit()
            await message.answer(
                f"✅ Пользователь @{target_username} назначен администратором."
            )
    await state.clear()


@router.callback_query(F.data == "admin_remove", IsMainAdminFilter())
async def remove_admin_start(callback: CallbackQuery, state: FSMContext):
    await state.set_state(AdminRemoveState.username)
    await callback.message.answer(
        "Введи @username администратора, которого хочешь разжаловать:"
    )
    await callback.answer()


@router.message(AdminRemoveState.username, IsMainAdminFilter())
async def remove_admin_process(message: Message, state: FSMContext):
    target_username = message.text.replace("@", "")
    async with async_session_maker() as session:
        stmt = select(User).where(User.username == target_username)
        result = await session.execute(stmt)
        target = result.scalars().first()

        if not target:
            await message.answer(
                f"Пользователь с ником @{target_username} не найден в базе."
            )
        elif target.is_main_admin:
            await message.answer("Нельзя разжаловать главного администратора!")
        else:
            target.is_admin = False
            await session.commit()
            await message.answer(
                f"❌ Пользователь @{target_username} больше не администратор."
            )
    await state.clear()


# --- Рассылка ---


@router.callback_query(F.data == "admin_broadcast")
async def broadcast_start(callback: CallbackQuery, state: FSMContext):
    await state.set_state(BroadcastState.text)
    await callback.message.answer(
        "Пришли пост для рассылки (это может быть текст, фото с подписью, видео и т.д.):"
    )
    await callback.answer()


@router.message(BroadcastState.text)
async def broadcast_process(message: Message, state: FSMContext):
    count = 0
    async with async_session_maker() as session:
        stmt = select(User)
        result = await session.execute(stmt)
        users = result.scalars().all()

    await message.answer("Начинаю рассылку...")
    for user in users:
        try:
            await message.copy_to(user.telegram_id)
            count += 1
        except Exception:
            pass  # ignore errors like blocked bot

    await message.answer(f"✅ Рассылка завершена. Успешно отправлено: {count} чел.")
    await state.clear()


# --- Вопросы ---


@router.callback_query(F.data == "admin_questions")
async def view_questions(callback: CallbackQuery):
    async with async_session_maker() as session:
        stmt = (
            select(Question)
            .where(Question.is_answered == False)
            .order_by(Question.id.asc())
            .limit(5)
        )
        result = await session.execute(stmt)
        questions = result.scalars().all()

    if not questions:
        await callback.message.answer("🎉 Нет актуальных неотвеченных вопросов!")
    else:
        for q in questions:
            await callback.message.answer(
                f"❓ **Вопрос #{q.id}:**\n{q.text}",
                reply_markup=kb.get_answer_kb(q.id),
                parse_mode="Markdown",
            )
    await callback.answer()


@router.callback_query(F.data.startswith("answer_q_"))
async def answer_question_start(callback: CallbackQuery, state: FSMContext):
    q_id = int(callback.data.split("_")[2])

    # Check if already answered
    async with async_session_maker() as session:
        q = await session.get(Question, q_id)
        if not q or q.is_answered:
            await callback.answer(
                "Этот вопрос уже закрыт или кто-то другой отвечает на него!",
                show_alert=True,
            )
            return

    await state.set_state(AnswerQuestionState.text)
    await state.update_data(question_id=q_id)
    await callback.message.answer(f"Введи ответ на вопрос #{q_id}:")
    await callback.answer()


@router.message(AnswerQuestionState.text)
async def answer_question_process(message: Message, state: FSMContext):
    data = await state.get_data()
    q_id = data["question_id"]
    answer_text = message.text

    async with async_session_maker() as session:
        q = await session.get(Question, q_id)
        if q and not q.is_answered:
            q.is_answered = True
            q.answered_by = message.from_user.id
            q.answer_text = answer_text
            await session.commit()

            # Send answer to user
            try:
                await message.bot.send_message(
                    q.user_id,
                    f"🔔 **Ответ на ваш вопрос:**\n_{q.text}_\n\n**Ответ:** {answer_text}",
                    parse_mode="Markdown",
                )
                await message.answer("✅ Ответ успешно отправлен пользователю!")
            except Exception:
                await message.answer(
                    "⚠️ Ответ сохранен, но не удалось отправить сообщение пользователю (возможно, бот заблокирован)."
                )
        else:
            await message.answer("⚠️ Кто-то другой уже ответил на этот вопрос.")

    await state.clear()


# --- Модерация (Заглушки пока что) ---


@router.callback_query(F.data == "admin_users")
async def manage_users(callback: CallbackQuery):
    await callback.answer(
        "Функционал управления юзерами в разработке.", show_alert=True
    )


@router.callback_query(F.data == "admin_teams")
async def manage_teams(callback: CallbackQuery):
    await callback.answer(
        "Функционал управления командами в разработке.", show_alert=True
    )
