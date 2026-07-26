"""
Force-Join verification: checks that a user is a member of every
required channel/group before granting bot access.
"""
from aiogram import Bot
from aiogram.exceptions import TelegramBadRequest

from config.settings import settings

NOT_MEMBER_STATUSES = {"left", "kicked"}


async def get_missing_chats(bot: Bot, user_id: int) -> list[str]:
    """Returns the list of chat identifiers the user has NOT joined."""
    missing: list[str] = []
    for chat in settings.force_join_chats:
        try:
            member = await bot.get_chat_member(chat_id=chat, user_id=user_id)
            if member.status in NOT_MEMBER_STATUSES:
                missing.append(chat)
        except TelegramBadRequest:
            # Bot isn't an admin in that chat, or chat is invalid -- treat as missing
            missing.append(chat)
    return missing


async def has_joined_all(bot: Bot, user_id: int) -> bool:
    missing = await get_missing_chats(bot, user_id)
    return len(missing) == 0
