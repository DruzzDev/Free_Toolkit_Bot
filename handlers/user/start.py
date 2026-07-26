"""
/start command, referral capture, and Force-Join verification flow.
"""
from aiogram import Bot, F, Router
from aiogram.filters import CommandStart
from aiogram.types import CallbackQuery, Message

from config.settings import settings
from keyboards.user_kb import force_join_kb, main_menu_kb
from services.force_join_service import get_missing_chats
from services.referral_service import get_referral_link, register_pending_referral, try_reward_referral
from services.user_service import get_or_create_user
from utils.formatting import bold, esc, quote_block

router = Router(name="start")


async def _send_force_join_prompt(message_or_cb, missing: list[str]) -> None:
    text = quote_block(bold("Join all required channels/groups before continuing."))
    kb = force_join_kb(missing)
    if isinstance(message_or_cb, CallbackQuery):
        await message_or_cb.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    else:
        await message_or_cb.answer(text, reply_markup=kb, parse_mode="HTML")


def _welcome_text(user, ref_link: str) -> str:
    info_lines = "\n".join([
        f"{bold('User Name')}: {esc(user.full_name)}",
        f"{bold('User ID')}: {esc(user.telegram_id)}",
        f"{bold('Current Points')}: {esc(user.points)}",
        f"{bold('Referral Link')}: {esc(ref_link)}",
        f"{bold('Total Referrals')}: {esc(user.referral_count)}",
        f"{bold('Owner')}: @druzzdev2",
    ])
    parts = [
        f"{bold('Welcome')} {esc(user.full_name or 'there')}!",
        "",
        quote_block(info_lines),
        "",
        quote_block("ᴘʀᴇᴍɪᴜᴍ ᴛᴇʟᴇɢʀᴀᴍ ᴛᴏᴏʟᴋɪᴛ ʙᴏᴛ — ᴜɴʟᴏᴄᴋ sᴄʀɪᴘᴛs ʙᴀɴ, ʙᴏᴛ ғɪʟᴇs, ᴀɴᴅ ғʀᴇᴇ ᴀᴘɪs ᴜsɪɴɢ ᴘᴏɪɴᴛs."),
    ]
    return "\n".join(parts)


def _back_text(user, ref_link: str) -> str:
    info_lines = "\n".join([
        f"{bold('Current Points')}: {esc(user.points)}",
        f"{bold('Referral Link')}: {esc(ref_link)}",
        f"{bold('Total Referrals')}: {esc(user.referral_count)}",
    ])
    parts = [
        f"{bold('Welcome back')}, {esc(user.full_name)}!",
        "",
        quote_block(info_lines),
    ]
    return "\n".join(parts)


async def send_welcome(message: Message, user) -> None:
    ref_link = await get_referral_link(user.telegram_id)
    text = _welcome_text(user, ref_link)
    if settings.welcome_image_url:
        try:
            await message.answer_photo(
                photo=settings.welcome_image_url, caption=text, reply_markup=main_menu_kb(), parse_mode="HTML"
            )
            return
        except Exception:
            pass  # fall back to plain text if the image URL fails
    await message.answer(text, reply_markup=main_menu_kb(), parse_mode="HTML")


@router.message(CommandStart())
async def cmd_start(message: Message, bot: Bot) -> None:
    payload = message.text.split(maxsplit=1)
    referrer_id = None
    if len(payload) > 1 and payload[1].isdigit():
        referrer_id = int(payload[1])

    user, created = await get_or_create_user(
        telegram_id=message.from_user.id,
        username=message.from_user.username,
        full_name=message.from_user.full_name,
        referred_by=referrer_id,
    )

    if created and referrer_id:
        await register_pending_referral(referrer_id, message.from_user.id)

    missing = await get_missing_chats(bot, message.from_user.id)
    if missing:
        await _send_force_join_prompt(message, missing)
        return

    if created and referrer_id:
        rewarded_id = await try_reward_referral(message.from_user.id)
        if rewarded_id:
            try:
                await bot.send_message(
                    rewarded_id,
                    quote_block(bold(f"🎉 You earned +{settings.referral_bonus_points} points from a referral!")),
                    parse_mode="HTML",
                )
            except Exception:
                pass

    await send_welcome(message, user)


@router.callback_query(F.data == "force_join:verify")
async def verify_force_join(callback: CallbackQuery, bot: Bot) -> None:
    missing = await get_missing_chats(bot, callback.from_user.id)
    if missing:
        await _send_force_join_prompt(callback, missing)
        await callback.answer("You still need to join all required chats.", show_alert=True)
        return

    user, created = await get_or_create_user(
        telegram_id=callback.from_user.id,
        username=callback.from_user.username,
        full_name=callback.from_user.full_name,
    )

    if user.referred_by:
        rewarded_id = await try_reward_referral(callback.from_user.id)
        if rewarded_id:
            try:
                await bot.send_message(
                    rewarded_id,
                    quote_block(bold(f"🎉 You earned +{settings.referral_bonus_points} points from a referral!")),
                    parse_mode="HTML",
                )
            except Exception:
                pass

    await callback.answer("Verified! Welcome aboard.")
    await callback.message.delete()
    await send_welcome(callback.message, user)


@router.callback_query(F.data == "menu:main")
async def back_to_main(callback: CallbackQuery) -> None:
    user, _ = await get_or_create_user(
        telegram_id=callback.from_user.id,
        username=callback.from_user.username,
        full_name=callback.from_user.full_name,
    )
    ref_link = await get_referral_link(user.telegram_id)
    text = _back_text(user, ref_link)
    await callback.message.edit_text(text, reply_markup=main_menu_kb(), parse_mode="HTML")
    await callback.answer()
