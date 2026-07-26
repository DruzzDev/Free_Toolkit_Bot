"""
Global error handler: logs unhandled exceptions instead of crashing the bot.
"""
from aiogram import Router
from aiogram.types import ErrorEvent

from utils.logger import logger

router = Router(name="error_handler")


@router.error()
async def handle_errors(event: ErrorEvent) -> bool:
    logger.exception("Unhandled exception while processing update: %s", event.exception)
    return True
