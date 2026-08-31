import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import asyncio
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message
from database.db import init_db
from handlers.search import router as search_router
from handlers.games_menu import router as games_menu_router
from handlers.game_code import router as game_code_router
from handlers.game_sequence import router as game_sequence_router
from handlers.game_connections import router as game_connections_router
from handlers.questions import router as questions_router
from handlers.events import router as events_router
from handlers.admin_panel import router as admin_panel_router
import keyboards as kb

BOT_TOKEN = "8721366712:AAHgMYsPH3OI5WWzO_y4L0Y_CcXnru9s8VQ"

dp = Dispatcher()


from database.db import async_session_maker
from database.models import User

from handlers.registration import router as registration_router

# cmd_start moved to registration.py


async def main():
    await init_db()
    bot = Bot(token=BOT_TOKEN)
    dp.include_router(registration_router)
    dp.include_router(search_router)
    dp.include_router(games_menu_router)
    dp.include_router(game_code_router)
    dp.include_router(game_sequence_router)
    dp.include_router(game_connections_router)
    dp.include_router(questions_router)
    dp.include_router(events_router)
    dp.include_router(admin_panel_router)
    print("🚀 Бот успешно запущен и подключен ")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
