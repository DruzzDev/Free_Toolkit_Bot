"""
Gates every update behind Force Join, except the /start command and the
verify button themselves (those are handled inside handlers/user/start.py).
"""
from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware
from aiogram.filters import CommandStart
from aiogram.types import CallbackQuery, Message, TelegramObject

from config.settings import settings
from keyboards.user_kb import force_join_kb
from services.force_join_service import get_missing_chats
from utils.formatting import bold, quote_block

EXEMPT_CALLBACK_PREFIXES = ("force_join:",)


class ForceJoinMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        if not settings.force_join_chats:
            return await handler(event, data)

        user = data.get("event_from_user")
        bot = data.get("bot")
        if user is None or bot is None:
            return await handler(event, data)

        if user.id == settings.owner_id:
            return await handler(event, data)

        if isinstance(event, Message) and event.text and event.text.startswith("/start"):
            return await handler(event, data)

        if isinstance(event, CallbackQuery) and event.data and event.data.startswith(EXEMPT_CALLBACK_PREFIXES):
            return await handler(event, data)

        missing = await get_missing_chats(bot, user.id)
        if missing:
            text = quote_block(bold("Join all required channels/groups before continuing."))
            kb = force_join_kb(missing)
            if isinstance(event, CallbackQuery):
                await event.answer("Please join all required chats first.", show_alert=True)
                try:
                    await event.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
                except Exception:
                    pass
            elif isinstance(event, Message):
                await event.answer(text, reply_markup=kb, parse_mode="HTML")
            return

        return await handler(event, data)
