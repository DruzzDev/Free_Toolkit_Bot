"""
Toolkit menu: Script Bin / Bot Files / Free APIs browsing and unlocking.
"""
from aiogram import Bot, F, Router
from aiogram.types import CallbackQuery

from keyboards.user_kb import category_list_kb, item_detail_kb, toolkit_menu_kb
from services.toolkit_service import (
    AlreadyPurchased,
    CATEGORY_LABELS,
    InsufficientPoints,
    get_item,
    list_items,
    purchase_item,
)
from services.user_service import get_user
from utils.formatting import bold, esc, quote_block

router = Router(name="toolkit")


@router.callback_query(F.data == "menu:toolkit")
async def toolkit_menu(callback: CallbackQuery) -> None:
    text = f"{bold('🧰 Toolkit')}\n\n{quote_block('Choose a category to browse available resources.')}"
    await callback.message.edit_text(text, reply_markup=toolkit_menu_kb(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("toolkit:"))
async def category_list(callback: CallbackQuery) -> None:
    category = callback.data.split(":")[1]
    items = await list_items(category)
    label = CATEGORY_LABELS[category]

    if not items:
        text = f"{bold(label)}\n\n{quote_block('No items available yet. Check back later.')}"
        await callback.message.edit_text(text, reply_markup=toolkit_menu_kb(), parse_mode="HTML")
        await callback.answer()
        return

    text = f"{bold(label)}\n\n{quote_block(f'{len(items)} item(s) available. Tap one to view details.')}"
    await callback.message.edit_text(text, reply_markup=category_list_kb(category, items), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("item:"))
async def item_detail(callback: CallbackQuery) -> None:
    _, category, item_id = callback.data.split(":")
    item = await get_item(category, int(item_id))
    if not item:
        await callback.answer("This item no longer exists.", show_alert=True)
        return

    label = CATEGORY_LABELS[category]
    lines = [f"{bold('Name')}: {esc(item.name)}", f"{bold('Price')}: {esc(item.price)} points"]
    if category == "script":
        lines.append(f"{bold('Type')}: MediaFire Link")
    elif category == "file":
        lines.append(f"{bold('Type')}: {esc(item.file_type)}")
    elif category == "api":
        lines.append(f"{bold('Type')}: Free API")

    text = f"{bold(label)}\n\n{quote_block(chr(10).join(lines))}"
    await callback.message.edit_text(text, reply_markup=item_detail_kb(category, item.id), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("unlock:"))
async def unlock_item(callback: CallbackQuery, bot: Bot) -> None:
    _, category, item_id = callback.data.split(":")
    item_id = int(item_id)

    user = await get_user(callback.from_user.id)
    if not user:
        await callback.answer("Please /start the bot first.", show_alert=True)
        return

    try:
        await purchase_item(callback.from_user.id, category, item_id)
    except InsufficientPoints:
        await callback.answer("You don't have enough points.", show_alert=True)
        return
    except AlreadyPurchased:
        pass  # fall through and re-deliver the resource
    except ValueError:
        await callback.answer("Item not found.", show_alert=True)
        return

    item = await get_item(category, item_id)
    if category == "script":
        text = (
            f"{bold('✅ Unlocked: ' + item.name)}\n\n"
            f"{quote_block(bold('Download') + ': ' + esc(item.mediafire_link))}"
        )
        await callback.message.answer(text, parse_mode="HTML")
    elif category == "api":
        text = (
            f"{bold('✅ Unlocked: ' + item.name)}\n\n"
            f"{quote_block(bold('API Link') + ': ' + esc(item.api_link))}"
        )
        await callback.message.answer(text, parse_mode="HTML")
    elif category == "file":
        caption = f"{bold('✅ Unlocked: ' + item.name)}"
        await bot.send_document(
            chat_id=callback.from_user.id, document=item.telegram_file_id, caption=caption, parse_mode="HTML"
        )

    await callback.answer("Resource delivered!")
