"""
Admin main dashboard and statistics.
"""
from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from filters.is_owner import IsOwner
from keyboards.admin_kb import admin_main_kb, back_to_admin_kb
from services.broadcast_service import get_total_broadcasts_sent
from services.referral_service import get_referral_link  # noqa: F401 (kept for symmetry/imports)
from services.toolkit_service import count_items
from services.user_service import get_top_users, get_user_stats
from utils.formatting import bold, esc, quote_block

router = Router(name="admin_panel")
router.message.filter(IsOwner())
router.callback_query.filter(IsOwner())


async def _admin_overview_text() -> str:
    stats = await get_user_stats()
    total_scripts = await count_items("script")
    total_files = await count_items("file")
    total_apis = await count_items("api")
    total_broadcasts = await get_total_broadcasts_sent()
    top_users = await get_top_users(5)

    total_downloads = 0
    from services.toolkit_service import list_items
    for cat in ("script", "file", "api"):
        for item in await list_items(cat):
            total_downloads += item.total_downloads

    top_lines = "\n".join(
        f"{i+1}. {esc(u.full_name or u.username or u.telegram_id)} — {esc(u.points)} pts"
        for i, u in enumerate(top_users)
    ) or "No users yet."

    lines = "\n".join([
        f"{bold('Total Users')}: {esc(stats['total_users'])}",
        f"{bold('Total Script Ban')}: {esc(total_scripts)}",
        f"{bold('Total Bot Files')}: {esc(total_files)}",
        f"{bold('Total APIs')}: {esc(total_apis)}",
        f"{bold('Total Downloads')}: {esc(total_downloads)}",
        f"{bold('Total Referrals')}: {esc(stats['total_referrals'])}",
        f"{bold('Total Broadcast Sent')}: {esc(total_broadcasts)}",
        "",
        f"{bold('Top Users')}:",
        top_lines,
    ])
    return f"{bold('🛠 Admin Dashboard')}\n\n{quote_block(lines)}"


@router.message(Command("admin"))
async def cmd_admin(message: Message) -> None:
    await message.answer(await _admin_overview_text(), reply_markup=admin_main_kb(), parse_mode="HTML")


@router.callback_query(F.data == "admin:main")
async def admin_main(callback: CallbackQuery) -> None:
    await callback.message.edit_text(await _admin_overview_text(), reply_markup=admin_main_kb(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "admin:stats")
async def admin_stats(callback: CallbackQuery) -> None:
    stats = await get_user_stats()
    total_scripts = await count_items("script")
    total_files = await count_items("file")
    total_apis = await count_items("api")

    lines = "\n".join([
        f"{bold('Total Users')}: {esc(stats['total_users'])}",
        f"{bold('Today Users')}: {esc(stats['today_users'])}",
        f"{bold('Weekly Users')}: {esc(stats['weekly_users'])}",
        f"{bold('Monthly Users')}: {esc(stats['monthly_users'])}",
        f"{bold('Total Referrals')}: {esc(stats['total_referrals'])}",
        f"{bold('Total Scripts')}: {esc(total_scripts)}",
        f"{bold('Total Files')}: {esc(total_files)}",
        f"{bold('Total APIs')}: {esc(total_apis)}",
    ])
    text = f"{bold('📈 Statistics')}\n\n{quote_block(lines)}"
    await callback.message.edit_text(text, reply_markup=back_to_admin_kb(), parse_mode="HTML")
    await callback.answer()
