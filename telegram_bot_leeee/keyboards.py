from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)


def get_main_kb(is_admin: bool = False) -> ReplyKeyboardMarkup:
    keyboard = [
        [KeyboardButton(text="🔍 Поиск команды")],
        [
            KeyboardButton(text="❓ Задать вопрос"),
            KeyboardButton(text="🎮 Мини-игры"),
        ],
        [KeyboardButton(text="📅 Грядущие мероприятия")],
    ]
    if is_admin:
        keyboard.append([KeyboardButton(text="🛡 Админ-панель")])
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


search_type_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(
                text="👤 Я одиночка (Ищу команду)", callback_data="type_player"
            )
        ],
        [
            InlineKeyboardButton(
                text="👥 Мы команда (Ищем человека)", callback_data="type_team"
            )
        ],
    ]
)

player_menu_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(
                text="📝 Заполнить / Изменить анкету",
                callback_data="create_player_profile",
            )
        ],
        [
            InlineKeyboardButton(
                text="👀 Смотреть вакансии в команды", callback_data="view_teams"
            )
        ],
    ]
)

team_menu_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(
                text="📢 Создать карточку команды",
                callback_data="create_team_profile",
            )
        ],
        [
            InlineKeyboardButton(
                text="🔍 Искать свободных игроков", callback_data="view_players"
            )
        ],
    ]
)

roles_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(text="💻 Backend", callback_data="role_Backend"),
            InlineKeyboardButton(text="🎨 Frontend", callback_data="role_Frontend"),
        ],
        [
            InlineKeyboardButton(text="✨ UI/UX Design", callback_data="role_Designer"),
            InlineKeyboardButton(text="📊 Analyst / PM", callback_data="role_PM"),
        ],
        [
            InlineKeyboardButton(
                text="🌱 Я ничего не умею, но хочу попробовать!",
                callback_data="role_Noob",
            )
        ],
    ]
)

confirm_player_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(
                text="✅ Все верно, опубликовать",
                callback_data="confirm_save_player",
            )
        ],
        [
            InlineKeyboardButton(
                text="🔄 Заполнить заново",
                callback_data="create_player_profile",
            )
        ],
    ]
)

confirm_team_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(
                text="✅ Все верно, опубликовать",
                callback_data="confirm_save_team",
            )
        ],
        [
            InlineKeyboardButton(
                text="🔄 Заполнить заново", callback_data="create_team_profile"
            )
        ],
    ]
)


def get_player_card_kb(
    current_index: int, total_count: int, username: str | None
) -> InlineKeyboardMarkup:
    buttons = []
    if username:
        buttons.append(
            [
                InlineKeyboardButton(
                    text="💬 Написать кандидату", url=f"https://t.me/{username}"
                )
            ]
        )

    nav_buttons = []
    if current_index > 0:
        nav_buttons.append(
            InlineKeyboardButton(
                text="⬅️ Назад", callback_data=f"player_page_{current_index - 1}"
            )
        )
    nav_buttons.append(
        InlineKeyboardButton(
            text=f"{current_index + 1}/{total_count}", callback_data="noop"
        )
    )
    if current_index < total_count - 1:
        nav_buttons.append(
            InlineKeyboardButton(
                text="Вперед ➡️", callback_data=f"player_page_{current_index + 1}"
            )
        )

    buttons.append(nav_buttons)
    buttons.append([InlineKeyboardButton(text="🔙 В меню", callback_data="type_team")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_team_card_kb(
    current_index: int, total_count: int, leader_username: str | None
) -> InlineKeyboardMarkup:
    buttons = []
    if leader_username:
        buttons.append(
            [
                InlineKeyboardButton(
                    text="💬 Написать капитану",
                    url=f"https://t.me/{leader_username}",
                )
            ]
        )

    nav_buttons = []
    if current_index > 0:
        nav_buttons.append(
            InlineKeyboardButton(
                text="⬅️ Назад", callback_data=f"team_page_{current_index - 1}"
            )
        )
    nav_buttons.append(
        InlineKeyboardButton(
            text=f"{current_index + 1}/{total_count}", callback_data="noop"
        )
    )
    if current_index < total_count - 1:
        nav_buttons.append(
            InlineKeyboardButton(
                text="Вперед ➡️", callback_data=f"team_page_{current_index + 1}"
            )
        )

    buttons.append(nav_buttons)
    buttons.append(
        [InlineKeyboardButton(text="🔙 В меню", callback_data="type_player")]
    )
    return InlineKeyboardMarkup(inline_keyboard=buttons)


games_menu_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="🔢 Код (Mastermind)", callback_data="play_code")],
        [
            InlineKeyboardButton(
                text="➡️ Следующее число", callback_data="play_sequence"
            )
        ],
        [
            InlineKeyboardButton(
                text="🔗 Слова-связки", callback_data="play_connections"
            )
        ],
        [InlineKeyboardButton(text="📊 Моя статистика", callback_data="games_stats")],
    ]
)

in_game_code_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="🏳️ Сдаться", callback_data="code_surrender")]
    ]
)

in_game_sequence_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="🏳️ Сдаться", callback_data="sequence_surrender")]
    ]
)

in_game_connections_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="🏳️ Сдаться", callback_data="connections_surrender")]
    ]
)

skip_photo_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="⏭️ Пропустить", callback_data="skip_photo")]
    ]
)

admin_panel_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(
                text="📬 Актуальные вопросы", callback_data="admin_questions"
            )
        ],
        [InlineKeyboardButton(text="📢 Рассылка", callback_data="admin_broadcast")],
        [
            InlineKeyboardButton(
                text="➕ Добавить мероприятие", callback_data="admin_add_event"
            )
        ],
        [
            InlineKeyboardButton(
                text="👥 Управление юзерами", callback_data="admin_users"
            ),
            InlineKeyboardButton(
                text="🛡 Управление командами", callback_data="admin_teams"
            ),
        ],
    ]
)

main_admin_panel_kb = InlineKeyboardMarkup(
    inline_keyboard=admin_panel_kb.inline_keyboard
    + [
        [
            InlineKeyboardButton(text="➕ Назначить админа", callback_data="admin_add"),
            InlineKeyboardButton(
                text="➖ Удалить админа", callback_data="admin_remove"
            ),
        ]
    ]
)


def get_answer_kb(question_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✍️ Ответить", callback_data=f"answer_q_{question_id}"
                )
            ]
        ]
    )
