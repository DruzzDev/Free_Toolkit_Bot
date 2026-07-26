"""
/help command, Help menu button, Referral menu button, Support menu button.
"""
from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from config.settings import settings
from keyboards.user_kb import back_kb, main_menu_kb
from services.referral_service import get_referral_link
from services.user_service import get_user
from utils.formatting import bold, esc, quote_block

router = Router(name="help_referral_support")

HELP_TEXT = "\n\n".join([
    f"{bold('How Points Work')}\nEarn points via referrals or admin grants, then spend them to unlock "
    f"Script Ban, Bot Files, and Free APIs.",
    f"{bold('How Referral Works')}\nShare your personal referral link. When a new user joins through it, "
    f"passes Force Join, and starts the bot, you earn bonus points automatically (once per user).",
    f"{bold('How to Unlock Resources')}\nOpen Toolkit, pick a category, select an item, and press Unlock. "
    f"If you have enough points they are deducted and the resource is delivered instantly.",
    f"{bold('How Force Join Works')}\nYou must join all required channels/groups before using the bot. "
    f"Press Verify after joining to confirm.",
    f"{bold('How Dashboard Works')}\nView your profile, points, referral stats, and everything you've "
    f"unlocked so far.",
])


def help_text_full() -> str:
    return f"{bold('❓ Help & Guide')}\n\n{quote_block(HELP_TEXT)}"


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer(help_text_full(), reply_markup=main_menu_kb(), parse_mode="HTML")


@router.callback_query(F.data == "menu:help")
async def menu_help(callback: CallbackQuery) -> None:
    await callback.message.edit_text(help_text_full(), reply_markup=back_kb(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "menu:referral")
async def menu_referral(callback: CallbackQuery) -> None:
    user = await get_user(callback.from_user.id)
    ref_link = await get_referral_link(callback.from_user.id)
    lines = "\n".join([
        f"{bold('Your Referral Link')}: {esc(ref_link)}",
        f"{bold('Total Referrals')}: {esc(user.referral_count if user else 0)}",
        f"{bold('Bonus per Referral')}: {esc(settings.referral_bonus_points)} points",
    ])
    text = f"{bold('🎁 Referral Program')}\n\n{quote_block(lines)}"
    await callback.message.edit_text(text, reply_markup=back_kb(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "menu:support")
async def menu_support(callback: CallbackQuery) -> None:
    text = f"{bold('💬 Support')}\n\n{quote_block('Need help? Contact the owner: @druzzdev2')}"
    await callback.message.edit_text(text, reply_markup=back_kb(), parse_mode="HTML")
    await callback.answer()
