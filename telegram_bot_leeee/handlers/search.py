from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message
from aiogram.exceptions import TelegramBadRequest
from database.db import async_session_maker
from database.models import PlayerProfile, TeamProfile, User
import keyboards as kb
from sqlalchemy import select
from sqlalchemy.orm import joinedload

router = Router()


class PlayerForm(StatesGroup):
    role = State()
    about = State()
    photo = State()
    confirm = State()


class TeamForm(StatesGroup):
    team_name = State()
    looking_for = State()
    about_project = State()
    photo = State()
    confirm = State()


@router.message(F.text == "🔍 Поиск команды")
async def cmd_search_start(message: Message):
    await message.answer("Выбери нужный режим поиска:", reply_markup=kb.search_type_kb)


@router.callback_query(F.data == "type_player")
async def process_player_type(callback: CallbackQuery):
    await callback.message.edit_text(
        "Раздел для одиночных участников:", reply_markup=kb.player_menu_kb
    )
    await callback.answer()


@router.callback_query(F.data == "type_team")
async def process_team_type(callback: CallbackQuery):
    await callback.message.edit_text(
        "Раздел для сформированных команд:", reply_markup=kb.team_menu_kb
    )
    await callback.answer()


# --- ВЕТКА: Заполнение анкеты одиночки ---
@router.callback_query(F.data == "create_player_profile")
async def start_player_form(callback: CallbackQuery, state: FSMContext):
    await state.set_state(PlayerForm.role)
    await callback.message.edit_text(
        "Выбери свою основную роль на хакатоне:", reply_markup=kb.roles_kb
    )
    await callback.answer()


@router.callback_query(PlayerForm.role, F.data.startswith("role_"))
async def process_role(callback: CallbackQuery, state: FSMContext):
    selected_role = callback.data.split("_")[1]
    if selected_role == "Noob":
        selected_role = "Новичок (Хочу попробовать)"

    await state.update_data(role=selected_role)
    await state.set_state(PlayerForm.about)
    await callback.message.edit_text(
        "Расскажи немного о себе (опыт, стек технологий, ссылки):"
    )
    await callback.answer()


@router.message(PlayerForm.about)
async def process_about(message: Message, state: FSMContext):
    await state.update_data(about=message.text)
    await state.set_state(PlayerForm.photo)
    await message.answer(
        "Отлично! Теперь отправь свое фото (или фото для аватарки анкеты).",
        reply_markup=kb.skip_photo_kb,
    )


@router.callback_query(PlayerForm.photo, F.data == "skip_photo")
async def skip_player_photo(callback: CallbackQuery, state: FSMContext):
    await state.update_data(photo_id=None)
    await show_player_preview(callback.message, state, callback.from_user)
    await callback.answer()


@router.message(PlayerForm.photo, F.photo)
async def process_player_photo(message: Message, state: FSMContext):
    await state.update_data(photo_id=message.photo[-1].file_id)
    await show_player_preview(message, state, message.from_user)


async def show_player_preview(message_obj, state: FSMContext, user_from):
    data = await state.get_data()
    async with async_session_maker() as session:
        user = await session.get(User, user_from.id)

    preview_text = (
        f"📋 **Предпросмотр твоей анкеты:**\n\n"
        f"👤 **Имя:** {user.full_name}\n"
        f"🎓 **Институт:** {user.institute} | **Группа:** {user.university_group}\n"
        f"📚 **Направление:** {user.major}\n"
        f"💯 **ЕГЭ:** {user.ege_score}\n"
        f"🛠 **Роль:** {data['role']}\n"
        f"📝 **О себе:** {data['about']}\n"
        f"💬 **Контакты:** @{user.username or 'не указан'} | {user.vk_link}\n\nВсё верно?"
    )
    await state.set_state(PlayerForm.confirm)

    photo_id = data.get("photo_id")
    if photo_id:
        await message_obj.answer_photo(
            photo=photo_id,
            caption=preview_text,
            reply_markup=kb.confirm_player_kb,
            parse_mode="Markdown",
        )
    else:
        await message_obj.answer(
            preview_text, reply_markup=kb.confirm_player_kb, parse_mode="Markdown"
        )


@router.callback_query(PlayerForm.confirm, F.data == "confirm_save_player")
async def save_player_profile(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    async with async_session_maker() as session:
        user = await session.get(User, callback.from_user.id)
        profile = PlayerProfile(
            user_id=user.telegram_id,
            role=data["role"],
            about=data["about"],
            photo_id=data.get("photo_id"),
        )
        session.add(profile)
        await session.commit()

    await state.clear()

    # Try to delete preview message if possible to clean up
    try:
        await callback.message.delete()
    except Exception:
        pass

    await callback.message.answer(
        "🎉 **Твоя анкета успешно опубликована!** Теперь команды смогут найти" " тебя."
    )
    await callback.answer()


# --- ВЕТКА: Заполнение карточки команды ---
@router.callback_query(F.data == "create_team_profile")
async def start_team_form(callback: CallbackQuery, state: FSMContext):
    await state.set_state(TeamForm.team_name)
    await callback.message.edit_text("Введи название вашей команды:")
    await callback.answer()


@router.message(TeamForm.team_name)
async def process_team_name(message: Message, state: FSMContext):
    await state.update_data(team_name=message.text)
    await state.set_state(TeamForm.looking_for)
    await message.answer(
        "Укажи, кого именно вы ищете в команду (например: 1 Python-разработчик и"
        " 1 Designer):"
    )


@router.message(TeamForm.looking_for)
async def process_looking_for(message: Message, state: FSMContext):
    await state.update_data(looking_for=message.text)
    await state.set_state(TeamForm.about_project)
    await message.answer("Расскажи о вашей идее / проекте / стеке технологий:")


@router.message(TeamForm.about_project)
async def process_about_project(message: Message, state: FSMContext):
    await state.update_data(about_project=message.text)
    await state.set_state(TeamForm.photo)
    await message.answer(
        "Отлично! Теперь отправь фото команды или логотип проекта.",
        reply_markup=kb.skip_photo_kb,
    )


@router.callback_query(TeamForm.photo, F.data == "skip_photo")
async def skip_team_photo(callback: CallbackQuery, state: FSMContext):
    await state.update_data(photo_id=None)
    await show_team_preview(callback.message, state, callback.from_user)
    await callback.answer()


@router.message(TeamForm.photo, F.photo)
async def process_team_photo(message: Message, state: FSMContext):
    await state.update_data(photo_id=message.photo[-1].file_id)
    await show_team_preview(message, state, message.from_user)


async def show_team_preview(message_obj, state: FSMContext, user_from):
    data = await state.get_data()
    async with async_session_maker() as session:
        user = await session.get(User, user_from.id)

    preview_text = (
        f"📋 **Предпросмотр карточки команды:**\n\n"
        f"🚀 **Команда:** {data['team_name']}\n"
        f"👑 **Капитан:** {user.full_name} (@{user.username})\n"
        f"🔍 **Кто нужен:** {data['looking_for']}\n"
        f"📝 **О нас:** {data['about_project']}\n\nВсё верно?"
    )
    await state.set_state(TeamForm.confirm)

    photo_id = data.get("photo_id")
    if photo_id:
        await message_obj.answer_photo(
            photo=photo_id,
            caption=preview_text,
            reply_markup=kb.confirm_team_kb,
            parse_mode="Markdown",
        )
    else:
        await message_obj.answer(
            preview_text, reply_markup=kb.confirm_team_kb, parse_mode="Markdown"
        )


@router.callback_query(TeamForm.confirm, F.data == "confirm_save_team")
async def save_team_profile(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    async with async_session_maker() as session:
        user = await session.get(User, callback.from_user.id)
        team = TeamProfile(
            leader_id=user.telegram_id,
            team_name=data["team_name"],
            looking_for=data["looking_for"],
            about_project=data["about_project"],
            photo_id=data.get("photo_id"),
        )
        session.add(team)
        await session.commit()

    await state.clear()

    try:
        await callback.message.delete()
    except Exception:
        pass

    await callback.message.answer(
        "🎉 **Карточка команды опубликована!** Игроки смогут откликнуться."
    )
    await callback.answer()


# --- ВЕТКА: Просмотр анкет игроков ---
async def render_player_card(callback: CallbackQuery, page: int = 0):
    async with async_session_maker() as session:
        stmt = (
            select(PlayerProfile)
            .options(joinedload(PlayerProfile.user))
            .where(
                PlayerProfile.is_active == True,
                # PlayerProfile.user_id != callback.from_user.id, # Убрано для тестирования, чтобы видеть свою анкету
            )
            .order_by(PlayerProfile.id.desc())
        )
        result = await session.execute(stmt)
        players = result.scalars().all()

        if not players:
            await callback.message.edit_text(
                "😔 Пока нет доступных анкет игроков.",
                reply_markup=kb.team_menu_kb,
            )
            return

        page = min(page, len(players) - 1)
        player = players[page]
        user = player.user
        card_text = (
            f"👤 **Анкета участника** ({page + 1}/{len(players)})\n\n"
            f"👨‍🎓 **Имя:** {user.full_name}\n"
            f"🎓 **Институт:** {user.institute} | **Группа:** {user.university_group}\n"
            f"📚 **Направление:** {user.major}\n"
            f"💯 **ЕГЭ:** {user.ege_score}\n"
            f"🛠 **Роль:** {player.role}\n"
            f"📝 **О себе:**\n{player.about}\n"
            f"💬 **Контакты:** @{user.username or 'не указан'} | {user.vk_link}\n"
        )

        try:
            await callback.message.delete()
        except Exception:
            pass

        try:
            if player.photo_id:
                await callback.message.answer_photo(
                    photo=player.photo_id,
                    caption=card_text,
                    reply_markup=kb.get_player_card_kb(
                        page, len(players), user.username
                    ),
                    parse_mode="Markdown",
                )
            else:
                await callback.message.answer(
                    card_text,
                    reply_markup=kb.get_player_card_kb(
                        page, len(players), user.username
                    ),
                    parse_mode="Markdown",
                )
        except TelegramBadRequest as e:
            if "message is not modified" not in str(e):
                raise


@router.callback_query(F.data == "view_players")
async def start_view_players(callback: CallbackQuery):
    await render_player_card(callback, 0)
    await callback.answer()


@router.callback_query(F.data.startswith("player_page_"))
async def process_player_page(callback: CallbackQuery):
    page = int(callback.data.split("_")[2])
    await render_player_card(callback, page)
    await callback.answer()


# --- ВЕТКА: Просмотр анкет команд ---
async def render_team_card(callback: CallbackQuery, page: int = 0):
    async with async_session_maker() as session:
        stmt = (
            select(TeamProfile)
            .options(joinedload(TeamProfile.leader))
            .where(
                TeamProfile.is_active == True,
                # TeamProfile.leader_id != callback.from_user.id, # Убрано для тестирования
            )
            .order_by(TeamProfile.id.desc())
        )
        result = await session.execute(stmt)
        teams = result.scalars().all()

        if not teams:
            await callback.message.edit_text(
                "😔 Пока нет открытых вакансий в команды.",
                reply_markup=kb.player_menu_kb,
            )
            return

        page = min(page, len(teams) - 1)
        team = teams[page]
        leader = team.leader
        card_text = (
            f"👥 Карточка команды ({page + 1}/{len(teams)})\n\n"
            f"🚀 Название: {team.team_name}\n"
            f"👑 Капитан: {leader.full_name} ({leader.university_group})\n"
            f"🔍 Кого ищут:\n{team.looking_for}\n\n"
            f"📝 О проекте:\n{team.about_project}\n"
        )

        try:
            await callback.message.delete()
        except Exception:
            pass

        try:
            if team.photo_id:
                await callback.message.answer_photo(
                    photo=team.photo_id,
                    caption=card_text,
                    reply_markup=kb.get_team_card_kb(page, len(teams), leader.username),
                    parse_mode="Markdown",
                )
            else:
                await callback.message.answer(
                    card_text,
                    reply_markup=kb.get_team_card_kb(page, len(teams), leader.username),
                    parse_mode="Markdown",
                )
        except TelegramBadRequest as e:
            if "message is not modified" not in str(e):
                raise


@router.callback_query(F.data == "view_teams")
async def start_view_teams(callback: CallbackQuery):
    await render_team_card(callback, 0)
    await callback.answer()


@router.callback_query(F.data.startswith("team_page_"))
async def process_team_page(callback: CallbackQuery):
    page = int(callback.data.split("_")[2])
    await render_team_card(callback, page)
    await callback.answer()


@router.callback_query(F.data == "noop")
async def process_noop(callback: CallbackQuery):
    await callback.answer()
