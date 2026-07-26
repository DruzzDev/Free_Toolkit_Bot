"""
Broadcast system: sends a message/media to all users with progress tracking.
"""
import asyncio

from aiogram import Bot
from aiogram.exceptions import TelegramForbiddenError, TelegramRetryAfter, TelegramBadRequest
from aiogram.types import Message

from database.db import async_session
from models.models import BroadcastLog
from services.user_service import get_all_user_ids


async def broadcast_message(bot: Bot, source: Message, admin_id: int, forward: bool = False) -> tuple[int, int]:
    """
    Sends `source` (copy or forward) to every non-banned user.
    Returns (success_count, failed_count).
    """
    user_ids = await get_all_user_ids(active_only=True)
    success, failed = 0, 0

    for uid in user_ids:
        try:
            if forward:
                await bot.forward_message(chat_id=uid, from_chat_id=source.chat.id, message_id=source.message_id)
            else:
                await bot.copy_message(chat_id=uid, from_chat_id=source.chat.id, message_id=source.message_id)
            success += 1
        except TelegramRetryAfter as e:
            await asyncio.sleep(e.retry_after)
            failed += 1
        except (TelegramForbiddenError, TelegramBadRequest):
            failed += 1
        except Exception:
            failed += 1
        await asyncio.sleep(0.05)  # gentle rate limiting

    async with async_session() as session:
        session.add(BroadcastLog(sent_by=admin_id, success_count=success, failed_count=failed))
        await session.commit()

    return success, failed


async def get_total_broadcasts_sent() -> int:
    from sqlalchemy import func, select
    async with async_session() as session:
        result = await session.execute(select(func.count(BroadcastLog.id)))
        return result.scalar_one()
