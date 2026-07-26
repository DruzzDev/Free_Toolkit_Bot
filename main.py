"""
Entry point for the Telegram Toolkit Bot.
"""
import asyncio

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from config.settings import settings
from database.db import init_db
from handlers import error_handler
from handlers.admin import broadcast, manage_items, panel, settings as admin_settings, users_points
from handlers.user import dashboard, help_referral_support, start, toolkit
from middlewares.ban_check import BanCheckMiddleware
from middlewares.force_join import ForceJoinMiddleware
from middlewares.throttling import ThrottlingMiddleware
from utils.logger import logger


async def main() -> None:
    settings.validate()
    await init_db()

    bot = Bot(token=settings.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()

    # Middlewares (order matters: throttle -> ban check -> force join)
    dp.update.middleware(ThrottlingMiddleware())
    dp.update.middleware(BanCheckMiddleware())
    dp.update.middleware(ForceJoinMiddleware())

    # Routers: admin routers first so owner-only filters take priority
    dp.include_router(error_handler.router)
    dp.include_router(panel.router)
    dp.include_router(manage_items.router)
    dp.include_router(users_points.router)
    dp.include_router(broadcast.router)
    dp.include_router(admin_settings.router)

    dp.include_router(start.router)
    dp.include_router(dashboard.router)
    dp.include_router(help_referral_support.router)
    dp.include_router(toolkit.router)

    logger.info("Starting Telegram Toolkit Bot...")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped.")
