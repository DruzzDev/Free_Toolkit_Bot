"""
User-related business logic: registration, points, bans, lookups.
"""
from datetime import datetime, timedelta

from sqlalchemy import func, select

from database.db import async_session
from models.models import Purchase, ReferralLog, User


async def get_or_create_user(
    telegram_id: int,
    username: str | None,
    full_name: str | None,
    referred_by: int | None = None,
) -> tuple[User, bool]:
    """Returns (user, created)."""
    async with async_session() as session:
        result = await session.execute(select(User).where(User.telegram_id == telegram_id))
        user = result.scalar_one_or_none()
        if user:
            # keep profile info fresh
            user.username = username
            user.full_name = full_name
            await session.commit()
            return user, False

        user = User(
            telegram_id=telegram_id,
            username=username,
            full_name=full_name,
            referred_by=referred_by if referred_by != telegram_id else None,
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
        return user, True


async def get_user(telegram_id: int) -> User | None:
    async with async_session() as session:
        result = await session.execute(select(User).where(User.telegram_id == telegram_id))
        return result.scalar_one_or_none()


async def is_banned(telegram_id: int) -> bool:
    user = await get_user(telegram_id)
    return bool(user and user.is_banned)


async def add_points(telegram_id: int, amount: int) -> int | None:
    """Adds (or subtracts, if amount negative) points. Returns new balance."""
    async with async_session() as session:
        result = await session.execute(select(User).where(User.telegram_id == telegram_id))
        user = result.scalar_one_or_none()
        if not user:
            return None
        user.points = max(0, user.points + amount)
        await session.commit()
        return user.points


async def set_points(telegram_id: int, amount: int) -> int | None:
    async with async_session() as session:
        result = await session.execute(select(User).where(User.telegram_id == telegram_id))
        user = result.scalar_one_or_none()
        if not user:
            return None
        user.points = max(0, amount)
        await session.commit()
        return user.points


async def set_ban(telegram_id: int, banned: bool) -> bool:
    async with async_session() as session:
        result = await session.execute(select(User).where(User.telegram_id == telegram_id))
        user = result.scalar_one_or_none()
        if not user:
            return False
        user.is_banned = banned
        await session.commit()
        return True


async def get_purchase_history(telegram_id: int) -> list[Purchase]:
    async with async_session() as session:
        result = await session.execute(
            select(Purchase).where(Purchase.user_id == telegram_id).order_by(Purchase.purchased_at.desc())
        )
        return list(result.scalars().all())


async def get_top_users(limit: int = 10) -> list[User]:
    async with async_session() as session:
        result = await session.execute(
            select(User).order_by(User.points.desc()).limit(limit)
        )
        return list(result.scalars().all())


async def get_user_stats() -> dict:
    async with async_session() as session:
        total_users = (await session.execute(select(func.count(User.id)))).scalar_one()

        today = datetime.utcnow().date()
        today_users = (
            await session.execute(
                select(func.count(User.id)).where(func.date(User.joined_at) == today)
            )
        ).scalar_one()

        week_ago = datetime.utcnow() - timedelta(days=7)
        weekly_users = (
            await session.execute(select(func.count(User.id)).where(User.joined_at >= week_ago))
        ).scalar_one()

        month_ago = datetime.utcnow() - timedelta(days=30)
        monthly_users = (
            await session.execute(select(func.count(User.id)).where(User.joined_at >= month_ago))
        ).scalar_one()

        total_referrals = (
            await session.execute(select(func.count(ReferralLog.id)).where(ReferralLog.rewarded == True))  # noqa: E712
        ).scalar_one()

        return {
            "total_users": total_users,
            "today_users": today_users,
            "weekly_users": weekly_users,
            "monthly_users": monthly_users,
            "total_referrals": total_referrals,
        }


async def get_all_user_ids(active_only: bool = True) -> list[int]:
    async with async_session() as session:
        query = select(User.telegram_id)
        if active_only:
            query = query.where(User.is_banned == False)  # noqa: E712
        result = await session.execute(query)
        return [row[0] for row in result.all()]
