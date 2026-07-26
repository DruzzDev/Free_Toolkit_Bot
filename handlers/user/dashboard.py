"""
User dashboard: profile summary, purchase history, earn-points info.
"""
from aiogram import F, Router
from aiogram.types import CallbackQuery

from keyboards.user_kb import back_kb, dashboard_kb
from services.referral_service import get_referral_link
from services.user_service import get_purchase_history, get_user
from utils.formatting import bold, esc, quote_block

router = Router(name="dashboard")


@router.callback_query(F.data == "menu:dashboard")
async def show_dashboard(callback: CallbackQuery) -> None:
    user = await get_user(callback.from_user.id)
    if not user:
        await callback.answer("Please /start the bot first.", show_alert=True)
        return

    ref_link = await get_referral_link(user.telegram_id)
    purchases = await get_purchase_history(user.telegram_id)

    lines = "\n".join([
        f"{bold('User Name')}: {esc(user.full_name)}",
        f"{bold('Username')}: @{esc(user.username) if user.username else 'N/A'}",
        f"{bold('Telegram ID')}: {esc(user.telegram_id)}",
        f"{bold('Current Points')}: {esc(user.points)}",
        f"{bold('Referral Count')}: {esc(user.referral_count)}",
        f"{bold('Referral Link')}: {esc(ref_link)}",
        f"{bold('Unlocked Resources')}: {esc(len(purchases))}",
        f"{bold('Join Date')}: {esc(user.joined_at.strftime('%Y-%m-%d'))}",
    ])
    text = f"{bold('📊 Your Dashboard')}\n\n{quote_block(lines)}"
    await callback.message.edit_text(text, reply_markup=dashboard_kb(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "dashboard:my_resources")
async def my_resources(callback: CallbackQuery) -> None:
    purchases = await get_purchase_history(callback.from_user.id)
    if not purchases:
        text = f"{bold('📦 My Resources')}\n\n{quote_block('You have not unlocked any resources yet.')}"
    else:
        grouped: dict[str, list[str]] = {"script": [], "file": [], "api": []}
        for p in purchases:
            grouped.setdefault(p.category, []).append(p.item_name)

        labels = {"script": "Purchased Script Ban", "file": "Purchased Bot Files", "api": "Purchased APIs"}
        blocks = []
        for cat, label in labels.items():
            items = grouped.get(cat, [])
            if items:
                item_list = "\n".join(f"• {esc(name)}" for name in items)
                blocks.append(f"{bold(label)}\n{item_list}")
        text = f"{bold('📦 My Resources')}\n\n{quote_block(chr(10).join(blocks))}"

    await callback.message.edit_text(text, reply_markup=back_kb("menu:dashboard"), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "dashboard:earn_points")
async def earn_points(callback: CallbackQuery) -> None:
    ref_link = await get_referral_link(callback.from_user.id)
    lines = "\n".join([
        "Invite friends using your referral link below.",
        f"Each verified invite gives you referral bonus points.",
        "",
        f"{bold('Your Link')}: {esc(ref_link)}",
    ])
    text = f"{bold('🎯 Earn Points')}\n\n{quote_block(lines)}"
    await callback.message.edit_text(text, reply_markup=back_kb("menu:dashboard"), parse_mode="HTML")
    await callback.answer()
