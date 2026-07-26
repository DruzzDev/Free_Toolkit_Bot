"""
Filter that restricts handlers to the bot owner only.
"""
from aiogram.filters import BaseFilter
from aiogram.types import Message, CallbackQuery

from config.settings import settings


class IsOwner(BaseFilter):
    async def __call__(self, event: Message | CallbackQuery) -> bool:
        user = event.from_user
        return bool(user and user.id == settings.owner_id)
