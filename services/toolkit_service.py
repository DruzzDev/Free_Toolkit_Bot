"""
CRUD + purchase logic for Script Bin, Bot Files, and Free APIs.
"""
from sqlalchemy import func, select

from config.settings import settings
from database.db import async_session
from models.models import BotFile, FreeAPI, Purchase, ScriptBin, User

CATEGORY_MODELS = {
    "script": ScriptBin,
    "file": BotFile,
    "api": FreeAPI,
}

CATEGORY_LABELS = {
    "script": "Script Bin",
    "file": "Bot Files",
    "api": "Free APIs",
}


def default_price(category: str) -> int:
    return {
        "script": settings.script_price,
        "file": settings.file_price,
        "api": settings.api_price,
    }[category]


# ---------- Admin CRUD ----------

async def add_script(name: str, link: str, admin_id: int, price: int | None = None) -> ScriptBin:
    async with async_session() as session:
        item = ScriptBin(name=name, mediafire_link=link, added_by=admin_id, price=price or settings.script_price)
        session.add(item)
        await session.commit()
        await session.refresh(item)
        return item


async def add_bot_file(name: str, file_id: str, file_type: str, admin_id: int, price: int | None = None) -> BotFile:
    async with async_session() as session:
        item = BotFile(name=name, telegram_file_id=file_id, file_type=file_type,
                        added_by=admin_id, price=price or settings.file_price)
        session.add(item)
        await session.commit()
        await session.refresh(item)
        return item


async def add_api(name: str, link: str, admin_id: int, price: int | None = None) -> FreeAPI:
    async with async_session() as session:
        item = FreeAPI(name=name, api_link=link, added_by=admin_id, price=price or settings.api_price)
        session.add(item)
        await session.commit()
        await session.refresh(item)
        return item


async def list_items(category: str) -> list:
    model = CATEGORY_MODELS[category]
    async with async_session() as session:
        result = await session.execute(select(model).order_by(model.id.desc()))
        return list(result.scalars().all())


async def get_item(category: str, item_id: int):
    model = CATEGORY_MODELS[category]
    async with async_session() as session:
        result = await session.execute(select(model).where(model.id == item_id))
        return result.scalar_one_or_none()


async def delete_item(category: str, item_id: int) -> bool:
    model = CATEGORY_MODELS[category]
    async with async_session() as session:
        result = await session.execute(select(model).where(model.id == item_id))
        item = result.scalar_one_or_none()
        if not item:
            return False
        await session.delete(item)
        await session.commit()
        return True


async def rename_item(category: str, item_id: int, new_name: str) -> bool:
    model = CATEGORY_MODELS[category]
    async with async_session() as session:
        result = await session.execute(select(model).where(model.id == item_id))
        item = result.scalar_one_or_none()
        if not item:
            return False
        item.name = new_name
        await session.commit()
        return True


async def edit_link(category: str, item_id: int, new_link: str) -> bool:
    """Only valid for script (mediafire_link) and api (api_link)."""
    model = CATEGORY_MODELS[category]
    field_name = "mediafire_link" if category == "script" else "api_link"
    async with async_session() as session:
        result = await session.execute(select(model).where(model.id == item_id))
        item = result.scalar_one_or_none()
        if not item:
            return False
        setattr(item, field_name, new_link)
        await session.commit()
        return True


async def count_items(category: str) -> int:
    model = CATEGORY_MODELS[category]
    async with async_session() as session:
        result = await session.execute(select(func.count(model.id)))
        return result.scalar_one()


# ---------- Purchase flow ----------

class InsufficientPoints(Exception):
    pass


class AlreadyPurchased(Exception):
    pass


async def purchase_item(telegram_id: int, category: str, item_id: int) -> Purchase:
    model = CATEGORY_MODELS[category]
    async with async_session() as session:
        user_result = await session.execute(select(User).where(User.telegram_id == telegram_id))
        user = user_result.scalar_one_or_none()
        if not user:
            raise ValueError("User not found")

        item_result = await session.execute(select(model).where(model.id == item_id))
        item = item_result.scalar_one_or_none()
        if not item:
            raise ValueError("Item not found")

        existing = await session.execute(
            select(Purchase).where(
                Purchase.user_id == telegram_id,
                Purchase.category == category,
                Purchase.item_id == item_id,
            )
        )
        if existing.scalar_one_or_none():
            raise AlreadyPurchased()

        if user.points < item.price:
            raise InsufficientPoints()

        user.points -= item.price
        item.total_downloads += 1

        purchase = Purchase(
            user_id=telegram_id,
            category=category,
            item_id=item_id,
            item_name=item.name,
            points_spent=item.price,
        )
        session.add(purchase)
        await session.commit()
        await session.refresh(purchase)
        return purchase
