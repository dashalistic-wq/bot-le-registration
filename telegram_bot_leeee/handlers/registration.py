from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database.db import async_session_maker
from database.models import User
import keyboards as kb

router = Router()


class RegistrationForm(StatesGroup):
    full_name = State()
    birth_date = State()
    ege_score = State()
    institute = State()
    major = State()
    university_group = State()
    vk_link = State()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    async with async_session_maker() as session:
        user = await session.get(User, message.from_user.id)

    if user and user.vk_link:
        # Уже полностью зарегистрирован
        keyboard = kb.get_main_kb(is_admin=user.is_admin)
        await message.answer(
            f"Привет, {user.full_name}! 👋\nДобро пожаловать в главное меню бота хакатона.",
            reply_markup=keyboard,
        )
    else:
        # Нужна регистрация
        await message.answer(
            "Добро пожаловать в бота хакатона! 🚀\n"
            "Чтобы получить доступ к поиску команд и мини-играм, тебе нужно заполнить базовый профиль.\n\n"
            "Пожалуйста, введи свое ФИО (полностью):"
        )
        await state.set_state(RegistrationForm.full_name)


@router.message(RegistrationForm.full_name)
async def process_full_name(message: Message, state: FSMContext):
    await state.update_data(full_name=message.text)
    await state.set_state(RegistrationForm.birth_date)
    await message.answer("Дата рождения (в формате ДД.ММ.ГГГГ):")


@router.message(RegistrationForm.birth_date)
async def process_birth_date(message: Message, state: FSMContext):
    await state.update_data(birth_date=message.text)
    await state.set_state(RegistrationForm.ege_score)
    await message.answer("Введи свою сумму баллов ЕГЭ (только число):")


@router.message(RegistrationForm.ege_score)
async def process_ege_score(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("Пожалуйста, введи число.")
        return
    await state.update_data(ege_score=int(message.text))
    await state.set_state(RegistrationForm.institute)
    await message.answer("В каком институте ты учишься?")


@router.message(RegistrationForm.institute)
async def process_institute(message: Message, state: FSMContext):
    await state.update_data(institute=message.text)
    await state.set_state(RegistrationForm.major)
    await message.answer("Укажи свое направление подготовки (специальность):")


@router.message(RegistrationForm.major)
async def process_major(message: Message, state: FSMContext):
    await state.update_data(major=message.text)
    await state.set_state(RegistrationForm.university_group)
    await message.answer("Введи свою учебную группу:")


@router.message(RegistrationForm.university_group)
async def process_group(message: Message, state: FSMContext):
    await state.update_data(university_group=message.text)
    await state.set_state(RegistrationForm.vk_link)
    await message.answer("И последнее: скинь ссылку на свою страницу ВКонтакте:")


@router.message(RegistrationForm.vk_link)
async def process_vk_link(message: Message, state: FSMContext):
    data = await state.get_data()
    vk_link = message.text

    async with async_session_maker() as session:
        user = await session.get(User, message.from_user.id)
        if not user:
            user = User(
                telegram_id=message.from_user.id, username=message.from_user.username
            )
            session.add(user)

        user.full_name = data["full_name"]
        user.birth_date = data["birth_date"]
        user.ege_score = data["ege_score"]
        user.institute = data["institute"]
        user.major = data["major"]
        user.university_group = data["university_group"]
        user.vk_link = vk_link

        await session.commit()

    await state.clear()
    keyboard = kb.get_main_kb(is_admin=user.is_admin)
    await message.answer(
        "🎉 **Регистрация успешно завершена!**\n\n"
        "Теперь тебе доступно главное меню. Выбирай нужное действие внизу 👇",
        reply_markup=keyboard,
        parse_mode="Markdown",
    )
