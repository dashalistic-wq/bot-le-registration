from aiogram.filters import BaseFilter
from aiogram.types import Message, CallbackQuery
from database.db import async_session_maker
from database.models import User
from sqlalchemy import select


class IsAdminFilter(BaseFilter):
    async def __call__(self, event: Message | CallbackQuery) -> bool:
        user_id = event.from_user.id
        async with async_session_maker() as session:
            user = await session.get(User, user_id)
            if user and user.is_admin:
                return True
        return False


class IsMainAdminFilter(BaseFilter):
    async def __call__(self, event: Message | CallbackQuery) -> bool:
        user_id = event.from_user.id
        async with async_session_maker() as session:
            user = await session.get(User, user_id)
            if user and user.is_main_admin:
                return True
        return False
