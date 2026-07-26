"""
Admin CRUD for Script Bin, Bot Files, and Free APIs, plus the
standalone Delete Tool menu.
"""
from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from filters.is_owner import IsOwner
from keyboards.admin_kb import (
    admin_main_kb,
    confirm_delete_kb,
    manage_category_kb,
    manage_items_kb,
)
from services.toolkit_service import (
    CATEGORY_LABELS,
    add_api,
    add_bot_file,
    add_script,
    delete_item,
    edit_link,
    get_item,
    list_items,
    rename_item,
)
from states.admin_states import AddAPI, AddBotFile, AddScript, EditItem
from utils.formatting import bold, esc, quote_block

router = Router(name="admin_manage_items")
router.message.filter(IsOwner())
router.callback_query.filter(IsOwner())


# ---------- Category management entry ----------

@router.callback_query(F.data.startswith("admin:manage:"))
async def manage_category(callback: CallbackQuery) -> None:
    category = callback.data.split(":")[2]
    label = CATEGORY_LABELS[category]
    text = f"{bold(label)}\n\n{quote_block('Choose an action.')}"
    await callback.message.edit_text(text, reply_markup=manage_category_kb(category), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("admin:list:"))
async def list_category(callback: CallbackQuery) -> None:
    category = callback.data.split(":")[2]
    items = await list_items(category)
    label = CATEGORY_LABELS[category]

    if not items:
        text = f"{bold(label)}\n\n{quote_block('No items yet.')}"
    else:
        lines = "\n".join(
            f"#{item.id} • {esc(item.name)} • {esc(item.price)} pts • {esc(item.total_downloads)} downloads"
            for item in items
        )
        text = f"{bold(label)}\n\n{quote_block(lines)}"

    await callback.message.edit_text(text, reply_markup=manage_category_kb(category), parse_mode="HTML")
    await callback.answer()


# ---------- Add flow ----------

ADD_STATE_MAP = {
    "script": (AddScript.waiting_name, "Send the Script Name."),
    "file": (AddBotFile.waiting_name, "Send the Bot File Name."),
    "api": (AddAPI.waiting_name, "Send the API Name."),
}


@router.callback_query(F.data.startswith("admin:add:"))
async def start_add(callback: CallbackQuery, state: FSMContext) -> None:
    category = callback.data.split(":")[2]
    next_state, prompt = ADD_STATE_MAP[category]
    await state.update_data(category=category)
    await state.set_state(next_state)
    text = f"{bold('➕ Add Item')}\n\n{quote_block(prompt)}"
    await callback.message.edit_text(text, parse_mode="HTML")
    await callback.answer()


@router.message(AddScript.waiting_name)
async def add_script_name(message: Message, state: FSMContext) -> None:
    await state.update_data(name=message.text.strip())
    await state.set_state(AddScript.waiting_link)
    await message.answer(
        f"{bold('➕ Add Script')}\n\n{quote_block('Now send the MediaFire Link.')}", parse_mode="HTML"
    )


@router.message(AddScript.waiting_link)
async def add_script_link(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    item = await add_script(data["name"], message.text.strip(), message.from_user.id)
    await state.clear()
    text = f"{bold('✅ Script Added')}\n\n{quote_block(f'{item.name} — {item.price} points')}"
    await message.answer(text, reply_markup=manage_category_kb("script"), parse_mode="HTML")


@router.message(AddAPI.waiting_name)
async def add_api_name(message: Message, state: FSMContext) -> None:
    await state.update_data(name=message.text.strip())
    await state.set_state(AddAPI.waiting_link)
    await message.answer(
        f"{bold('➕ Add API')}\n\n{quote_block('Now send the API Link.')}", parse_mode="HTML"
    )


@router.message(AddAPI.waiting_link)
async def add_api_link(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    item = await add_api(data["name"], message.text.strip(), message.from_user.id)
    await state.clear()
    text = f"{bold('✅ API Added')}\n\n{quote_block(f'{item.name} — {item.price} points')}"
    await message.answer(text, reply_markup=manage_category_kb("api"), parse_mode="HTML")


@router.message(AddBotFile.waiting_name)
async def add_file_name(message: Message, state: FSMContext) -> None:
    await state.update_data(name=message.text.strip())
    await state.set_state(AddBotFile.waiting_file)
    await message.answer(
        f"{bold('➕ Add Bot File')}\n\n{quote_block('Now send the file itself (as a Document).')}",
        parse_mode="HTML",
    )


@router.message(AddBotFile.waiting_file, F.document)
async def add_file_document(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    doc = message.document
    item = await add_bot_file(
        name=data["name"],
        file_id=doc.file_id,
        file_type=doc.mime_type or "document",
        admin_id=message.from_user.id,
    )
    await state.clear()
    text = f"{bold('✅ Bot File Added')}\n\n{quote_block(f'{item.name} — {item.price} points')}"
    await message.answer(text, reply_markup=manage_category_kb("file"), parse_mode="HTML")


@router.message(AddBotFile.waiting_file)
async def add_file_wrong_type(message: Message) -> None:
    await message.answer(
        quote_block("Please send the file as a Document (attachment), not text."), parse_mode="HTML"
    )


# ---------- Delete flow (per-category) ----------

@router.callback_query(F.data.startswith("admin:delete_menu:"))
async def delete_menu(callback: CallbackQuery) -> None:
    category = callback.data.split(":")[2]
    items = await list_items(category)
    if not items:
        await callback.answer("Nothing to delete.", show_alert=True)
        return
    text = f"{bold('🗑 Select item to delete')}\n\n{quote_block('Tap an item below.')}"
    await callback.message.edit_text(
        text, reply_markup=manage_items_kb(category, items, "confirm_pre_delete"), parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("admin:confirm_pre_delete:"))
async def confirm_pre_delete(callback: CallbackQuery) -> None:
    _, _, category, item_id = callback.data.split(":")
    item = await get_item(category, int(item_id))
    if not item:
        await callback.answer("Item not found.", show_alert=True)
        return
    text = f"{bold('⚠️ Confirm Deletion')}\n\n{quote_block(f'Delete {item.name}? This cannot be undone.')}"
    await callback.message.edit_text(text, reply_markup=confirm_delete_kb(category, item.id), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("admin:confirm_delete:"))
async def confirm_delete(callback: CallbackQuery) -> None:
    _, _, category, item_id = callback.data.split(":")
    ok = await delete_item(category, int(item_id))
    msg = "✅ Item deleted." if ok else "Item not found."
    text = f"{bold(msg)}"
    await callback.message.edit_text(text, reply_markup=manage_category_kb(category), parse_mode="HTML")
    await callback.answer()


# ---------- Standalone "Delete Tool" (any category) ----------

@router.callback_query(F.data == "admin:delete_tool")
async def delete_tool_menu(callback: CallbackQuery) -> None:
    from keyboards.admin_kb import back_to_admin_kb
    from aiogram.utils.keyboard import InlineKeyboardBuilder

    kb = InlineKeyboardBuilder()
    kb.button(text="📜 Delete Script", callback_data="admin:delete_menu:script")
    kb.button(text="🗂 Delete File", callback_data="admin:delete_menu:file")
    kb.button(text="🔌 Delete API", callback_data="admin:delete_menu:api")
    kb.button(text="🔙 Back", callback_data="admin:main")
    kb.adjust(1)

    text = f"{bold('🗑 Delete Tool')}\n\n{quote_block('Choose a category to delete an item from.')}"
    await callback.message.edit_text(text, reply_markup=kb.as_markup(), parse_mode="HTML")
    await callback.answer()


# ---------- Edit flow (Rename / Edit Link) ----------

@router.callback_query(F.data.startswith("admin:edit_menu:"))
async def edit_menu(callback: CallbackQuery) -> None:
    category = callback.data.split(":")[2]
    items = await list_items(category)
    if not items:
        await callback.answer("Nothing to edit.", show_alert=True)
        return
    text = f"{bold('✏️ Select item to rename')}\n\n{quote_block('Tap an item below.')}"
    await callback.message.edit_text(
        text, reply_markup=manage_items_kb(category, items, "rename_pick"), parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("admin:rename_pick:"))
async def rename_pick(callback: CallbackQuery, state: FSMContext) -> None:
    _, _, category, item_id = callback.data.split(":")
    await state.update_data(category=category, item_id=int(item_id), edit_type="rename")
    await state.set_state(EditItem.waiting_new_value)
    text = f"{bold('✏️ Rename')}\n\n{quote_block('Send the new name.')}"
    await callback.message.edit_text(text, parse_mode="HTML")
    await callback.answer()


@router.message(EditItem.waiting_new_value)
async def apply_edit(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    category = data["category"]
    item_id = data["item_id"]
    edit_type = data.get("edit_type", "rename")

    if edit_type == "rename":
        ok = await rename_item(category, item_id, message.text.strip())
    else:
        ok = await edit_link(category, item_id, message.text.strip())

    await state.clear()
    msg = "✅ Updated." if ok else "Item not found."
    await message.answer(
        f"{bold(msg)}", reply_markup=manage_category_kb(category), parse_mode="HTML"
    )
