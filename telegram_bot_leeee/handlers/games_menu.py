from aiogram import F, Router
from aiogram.types import CallbackQuery, Message
from database.db import async_session_maker, get_or_create_game_stats
import keyboards as kb

router = Router()


@router.message(F.text == "🎮 Мини-игры")
async def show_games_menu(message: Message):
    await message.answer(
        "Добро пожаловать в раздел мини-игр! 🎮\n"
        "Выбери игру, в которую хочешь сыграть:",
        reply_markup=kb.games_menu_kb,
    )


@router.callback_query(F.data == "games_stats")
async def show_games_stats(callback: CallbackQuery):
    async with async_session_maker() as session:
        stats_code = await get_or_create_game_stats(
            session, callback.from_user.id, "code"
        )
        stats_seq = await get_or_create_game_stats(
            session, callback.from_user.id, "sequence"
        )
        stats_conn = await get_or_create_game_stats(
            session, callback.from_user.id, "connections"
        )

    text = (
        "📊 **Твоя статистика:**\n\n"
        "**🔢 Код**\n"
        f"Сыграно: {stats_code.games_played} | Очки: {stats_code.score} | Рекорд: {stats_code.best_result or '-'}\n\n"
        "**➡️ Следующее число**\n"
        f"Сыграно: {stats_seq.games_played} | Очки: {stats_seq.score}\n\n"
        "**🔗 Слова-связки**\n"
        f"Сыграно: {stats_conn.games_played} | Очки: {stats_conn.score}\n"
    )

    await callback.message.edit_text(text, parse_mode="Markdown")
    await callback.answer()
