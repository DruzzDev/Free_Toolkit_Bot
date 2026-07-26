"""
Inline keyboards for the admin panel.
"""
from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder


def admin_main_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="📵 Manage Script Ban", callback_data="admin:manage:script")
    kb.button(text="🗂 Manage Bot Files", callback_data="admin:manage:file")
    kb.button(text="🔌 Manage APIs", callback_data="admin:manage:api")
    kb.button(text="📢 Broadcast", callback_data="admin:broadcast")
    kb.button(text="📈 Statistics", callback_data="admin:stats")
    kb.button(text="👥 Users", callback_data="admin:users")
    kb.button(text="💰 Points", callback_data="admin:points")
    kb.button(text="🗑 Delete Tool", callback_data="admin:delete_tool")
    kb.button(text="⚙️ Settings", callback_data="admin:settings")
    kb.button(text="🔙 Back", callback_data="menu:main")
    kb.adjust(2, 2, 2, 2, 1, 1)
    return kb.as_markup()


def manage_category_kb(category: str) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="➕ Add", callback_data=f"admin:add:{category}")
    kb.button(text="📋 List", callback_data=f"admin:list:{category}")
    kb.button(text="✏️ Edit", callback_data=f"admin:edit_menu:{category}")
    kb.button(text="🗑 Delete", callback_data=f"admin:delete_menu:{category}")
    kb.button(text="🔙 Back", callback_data="admin:main")
    kb.adjust(2, 2, 1)
    return kb.as_markup()


def manage_items_kb(category: str, items: list, action: str) -> InlineKeyboardMarkup:
    """action = 'edit' or 'delete' -- used to build the callback prefix."""
    kb = InlineKeyboardBuilder()
    for item in items:
        kb.button(text=item.name, callback_data=f"admin:{action}:{category}:{item.id}")
    kb.button(text="🔙 Back", callback_data=f"admin:manage:{category}")
    kb.adjust(1)
    return kb.as_markup()


def confirm_delete_kb(category: str, item_id: int) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="✅ Confirm Delete", callback_data=f"admin:confirm_delete:{category}:{item_id}")
    kb.button(text="❌ Cancel", callback_data=f"admin:manage:{category}")
    kb.adjust(1)
    return kb.as_markup()


def broadcast_confirm_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="✅ Send", callback_data="admin:broadcast_send")
    kb.button(text="❌ Cancel", callback_data="admin:broadcast_cancel")
    kb.adjust(2)
    return kb.as_markup()


def back_to_admin_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="🔙 Back", callback_data="admin:main")
    return kb.as_markup()
