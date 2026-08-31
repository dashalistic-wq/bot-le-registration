from aiogram import F, Router
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database.db import async_session_maker
from database.models import Event
from handlers.admin_filters import IsAdminFilter
from sqlalchemy import select

router = Router()


class AddEventState(StatesGroup):
    waiting_for_post = State()
    waiting_for_date = State()


# --- Пользовательская часть ---


@router.message(F.text == "📅 Грядущие мероприятия")
async def show_events(message: Message):
    async with async_session_maker() as session:
        stmt = select(Event).order_by(Event.id.asc())
        result = await session.execute(stmt)
        events = result.scalars().all()

    if not events:
        await message.answer(
            "Пока что нет грядущих мероприятий. Следите за обновлениями!"
        )
        return

    for event in events:
        text = f"📅 **Дата:** {event.date_str}\n\n{event.description}"
        if event.photo_id:
            await message.answer_photo(
                photo=event.photo_id, caption=text, parse_mode="Markdown"
            )
        else:
            await message.answer(text, parse_mode="Markdown")


# --- Админская часть ---


@router.callback_query(F.data == "admin_add_event", IsAdminFilter())
async def add_event_start(callback: CallbackQuery, state: FSMContext):
    await state.set_state(AddEventState.waiting_for_post)
    await callback.message.answer(
        "Пришли описание мероприятия (можно просто текст, а можно фото с текстом).\n\n"
        "*(Если передумал, напиши 'отмена')*"
    )
    await callback.answer()


@router.message(AddEventState.waiting_for_post, IsAdminFilter())
async def add_event_post(message: Message, state: FSMContext):
    if message.text and message.text.lower() == "отмена":
        await state.clear()
        await message.answer("Добавление мероприятия отменено.")
        return

    photo_id = None
    description = ""

    if message.photo:
        photo_id = message.photo[-1].file_id
        description = message.caption or ""
    elif message.text:
        description = message.text
    else:
        await message.answer("Пожалуйста, отправь текст или фото с подписью.")
        return

    await state.update_data(photo_id=photo_id, description=description)
    await state.set_state(AddEventState.waiting_for_date)
    await message.answer(
        "Отлично. Теперь напиши дату и время проведения (например: '25 декабря, 18:00'):"
    )


@router.message(AddEventState.waiting_for_date, IsAdminFilter())
async def add_event_date(message: Message, state: FSMContext):
    if message.text and message.text.lower() == "отмена":
        await state.clear()
        await message.answer("Добавление мероприятия отменено.")
        return

    date_str = message.text
    data = await state.get_data()

    async with async_session_maker() as session:
        new_event = Event(
            description=data["description"],
            photo_id=data["photo_id"],
            date_str=date_str,
        )
        session.add(new_event)
        await session.commit()

    await state.clear()
    await message.answer(
        "✅ Мероприятие успешно добавлено! Пользователи уже могут его увидеть."
    )
