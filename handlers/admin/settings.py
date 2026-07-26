"""
Admin Settings menu (view current runtime config).
"""
from aiogram import F, Router
from aiogram.types import CallbackQuery

from config.settings import settings
from filters.is_owner import IsOwner
from keyboards.admin_kb import back_to_admin_kb
from utils.formatting import bold, esc, quote_block

router = Router(name="admin_settings")
router.callback_query.filter(IsOwner())


@router.callback_query(F.data == "admin:settings")
async def show_settings(callback: CallbackQuery) -> None:
    chats = ", ".join(settings.force_join_chats) or "None configured"
    lines = "\n".join([
        f"{bold('Script Ban Price')}: {esc(settings.script_price)} pts",
        f"{bold('Bot File Price')}: {esc(settings.file_price)} pts",
        f"{bold('API Price')}: {esc(settings.api_price)} pts",
        f"{bold('Referral Bonus')}: {esc(settings.referral_bonus_points)} pts",
        f"{bold('Force Join Chats')}: {esc(chats)}",
        f"{bold('Owner ID')}: {esc(settings.owner_id)}",
    ])
    text = f"{bold('⚙️ Settings')}\n\n{quote_block(lines)}\n\nEdit values in your .env file and restart the bot."
    await callback.message.edit_text(text, reply_markup=back_to_admin_kb(), parse_mode="HTML")
    await callback.answer()
