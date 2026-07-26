"""
User management commands and admin Users/Points menu buttons.
"""
from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from filters.is_owner import IsOwner
from keyboards.admin_kb import back_to_admin_kb
from services.toolkit_service import CATEGORY_LABELS  # noqa: F401
from services.user_service import (
    add_points,
    get_purchase_history,
    get_top_users,
    get_user,
    set_ban,
    set_points,
)
from utils.formatting import bold, esc, quote_block

router = Router(name="admin_users_points")
router.message.filter(IsOwner())
router.callback_query.filter(IsOwner())


def _parse_id_amount(text: str) -> tuple[int, int] | None:
    parts = text.split()
    if len(parts) != 3:
        return None
    try:
        return int(parts[1]), int(parts[2])
    except ValueError:
        return None


@router.message(Command("free_point"))
async def cmd_free_point(message: Message) -> None:
    parsed = _parse_id_amount(message.text)
    if not parsed:
        await message.answer(quote_block("Usage: /free_point USER_ID AMOUNT"), parse_mode="HTML")
        return
    user_id, amount = parsed
    new_balance = await add_points(user_id, amount)
    if new_balance is None:
        await message.answer(quote_block("User not found."), parse_mode="HTML")
        return
    await message.answer(
        quote_block(bold(f"✅ Added {amount} points to {user_id}. New balance: {new_balance}")),
        parse_mode="HTML",
    )


@router.message(Command("remove_point"))
async def cmd_remove_point(message: Message) -> None:
    parsed = _parse_id_amount(message.text)
    if not parsed:
        await message.answer(quote_block("Usage: /remove_point USER_ID AMOUNT"), parse_mode="HTML")
        return
    user_id, amount = parsed
    new_balance = await add_points(user_id, -abs(amount))
    if new_balance is None:
        await message.answer(quote_block("User not found."), parse_mode="HTML")
        return
    await message.answer(
        quote_block(bold(f"✅ Removed {amount} points from {user_id}. New balance: {new_balance}")),
        parse_mode="HTML",
    )


@router.message(Command("reset_point"))
async def cmd_reset_point(message: Message) -> None:
    parts = message.text.split()
    if len(parts) != 2:
        await message.answer(quote_block("Usage: /reset_point USER_ID"), parse_mode="HTML")
        return
    try:
        user_id = int(parts[1])
    except ValueError:
        await message.answer(quote_block("Invalid USER_ID."), parse_mode="HTML")
        return
    new_balance = await set_points(user_id, 0)
    if new_balance is None:
        await message.answer(quote_block("User not found."), parse_mode="HTML")
        return
    await message.answer(quote_block(bold(f"✅ Points reset for {user_id}.")), parse_mode="HTML")


@router.message(Command("ban"))
async def cmd_ban(message: Message) -> None:
    parts = message.text.split()
    if len(parts) != 2:
        await message.answer(quote_block("Usage: /ban USER_ID"), parse_mode="HTML")
        return
    ok = await set_ban(int(parts[1]), True)
    text = "✅ User banned." if ok else "User not found."
    await message.answer(quote_block(bold(text)), parse_mode="HTML")


@router.message(Command("unban"))
async def cmd_unban(message: Message) -> None:
    parts = message.text.split()
    if len(parts) != 2:
        await message.answer(quote_block("Usage: /unban USER_ID"), parse_mode="HTML")
        return
    ok = await set_ban(int(parts[1]), False)
    text = "✅ User unbanned." if ok else "User not found."
    await message.answer(quote_block(bold(text)), parse_mode="HTML")


@router.message(Command("userinfo"))
async def cmd_userinfo(message: Message) -> None:
    parts = message.text.split()
    if len(parts) != 2:
        await message.answer(quote_block("Usage: /userinfo USER_ID"), parse_mode="HTML")
        return
    try:
        user_id = int(parts[1])
    except ValueError:
        await message.answer(quote_block("Invalid USER_ID."), parse_mode="HTML")
        return

    user = await get_user(user_id)
    if not user:
        await message.answer(quote_block("User not found."), parse_mode="HTML")
        return

    purchases = await get_purchase_history(user_id)
    lines = "\n".join([
        f"{bold('Name')}: {esc(user.full_name)}",
        f"{bold('Username')}: @{esc(user.username) if user.username else 'N/A'}",
        f"{bold('Telegram ID')}: {esc(user.telegram_id)}",
        f"{bold('Points')}: {esc(user.points)}",
        f"{bold('Referrals')}: {esc(user.referral_count)}",
        f"{bold('Banned')}: {esc(user.is_banned)}",
        f"{bold('Purchases')}: {esc(len(purchases))}",
        f"{bold('Joined')}: {esc(user.joined_at.strftime('%Y-%m-%d'))}",
    ])
    await message.answer(f"{bold('👤 User Info')}\n\n{quote_block(lines)}", parse_mode="HTML")


@router.callback_query(F.data == "admin:users")
async def admin_users_menu(callback: CallbackQuery) -> None:
    top_users = await get_top_users(15)
    lines = "\n".join(
        f"{i+1}. {esc(u.full_name or u.telegram_id)} (ID: {u.telegram_id}) — {esc(u.points)} pts, "
        f"{esc(u.referral_count)} refs"
        for i, u in enumerate(top_users)
    ) or "No users yet."
    commands = "\n".join([
        "/free_point USER_ID AMOUNT",
        "/remove_point USER_ID AMOUNT",
        "/reset_point USER_ID",
        "/ban USER_ID",
        "/unban USER_ID",
        "/userinfo USER_ID",
    ])
    text = (
        f"{bold('👥 Users')}\n\n"
        f"{quote_block(bold('Top Users') + chr(10) + lines)}\n\n"
        f"{quote_block(bold('Available Commands') + chr(10) + commands)}"
    )
    await callback.message.edit_text(text, reply_markup=back_to_admin_kb(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "admin:points")
async def admin_points_menu(callback: CallbackQuery) -> None:
    commands = "\n".join([
        "/free_point USER_ID AMOUNT — grant points",
        "/remove_point USER_ID AMOUNT — deduct points",
        "/reset_point USER_ID — reset to 0",
    ])
    text = f"{bold('💰 Points Management')}\n\n{quote_block(commands)}"
    await callback.message.edit_text(text, reply_markup=back_to_admin_kb(), parse_mode="HTML")
    await callback.answer()
