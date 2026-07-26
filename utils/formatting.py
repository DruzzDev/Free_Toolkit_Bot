"""
HTML formatting helpers to keep every bot message consistent
(bold text inside a Telegram quote block, as required by the spec).
"""
from html import escape


def quote_block(text: str) -> str:
    """Wraps text in a Telegram HTML blockquote."""
    return f"<blockquote>{text}</blockquote>"


def bold(text: str) -> str:
    return f"<b>{escape(str(text))}</b>"


def esc(text) -> str:
    return escape(str(text))
