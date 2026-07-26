"""
Inline keyboards for the user-facing side of the bot.
"""
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from models.models import BotFile, FreeAPI, ScriptBin
from services.toolkit_service import CATEGORY_LABELS


def main_menu_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="📊 ᴅᴀsʜʙᴏᴀʀᴅ", callback_data="menu:dashboard")
    kb.button(text="❓ ʜᴇʟᴘ", callback_data="menu:help")
    kb.button(text="🎁 ʀᴇғᴇʀʀᴀʟ", callback_data="menu:referral")
    kb.button(text="🧰 ᴛᴏᴏʟᴋɪᴛ", callback_data="menu:toolkit")
    kb.button(text="💬 sᴜᴘᴘᴏʀᴛ", callback_data="menu:support")
    kb.adjust(2, 2, 1)
    return kb.as_markup()


def force_join_kb(missing_chats: list[str]) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for chat in missing_chats:
        handle = chat.lstrip("@")
        kb.button(text=f"➡️ ᴊᴏɪɴ {handle}", url=f"https://t.me/{handle}")
    kb.button(text="✅ ᴠᴇʀɪғʏ", callback_data="force_join:verify")
    kb.adjust(1)
    return kb.as_markup()


def dashboard_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="📦 My Resources", callback_data="dashboard:my_resources")
    kb.button(text="🎯 Earn Points", callback_data="dashboard:earn_points")
    kb.button(text="🔙 ʙᴀᴄᴋ", callback_data="menu:main")
    kb.adjust(2, 1)
    return kb.as_markup()


def toolkit_menu_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="📵 sᴄʀɪᴘᴛ ʙᴀɴ", callback_data="toolkit:script")
    kb.button(text="🗂 ʙᴏᴛ ғɪʟᴇ", callback_data="toolkit:file")
    kb.button(text="🔌 ғʀᴇᴇ Aᴘɪ's", callback_data="toolkit:api")
    kb.button(text="🔙 ʙᴀᴄᴋ", callback_data="menu:main")
    kb.adjust(1, 1, 1, 1)
    return kb.as_markup()


def category_list_kb(category: str, items: list) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for item in items:
        kb.button(text=f"{item.name} • {item.price} ᴘᴛs", callback_data=f"item:{category}:{item.id}")
    kb.button(text="🔙 ʙᴀᴄᴋ", callback_data="menu:toolkit")
    kb.adjust(1)
    return kb.as_markup()


def item_detail_kb(category: str, item_id: int) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="🔓 ᴜɴʟᴏᴄᴋ", callback_data=f"unlock:{category}:{item_id}")
    kb.button(text="🔙 ʙᴀᴄᴋ", callback_data=f"toolkit:{category}")
    kb.adjust(1)
    return kb.as_markup()


def back_kb(target: str = "menu:main", label: str = "🔙 ʙᴀᴄᴋ") -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text=label, callback_data=target)
    return kb.as_markup()
