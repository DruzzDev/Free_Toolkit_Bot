"""
Referral system: rewards a referrer once their invitee passes Force Join
and is confirmed as a genuine new user (no duplicate rewards).
"""
from sqlalchemy import select

from config.settings import settings
from database.db import async_session
from models.models import ReferralLog, User


async def register_pending_referral(referrer_id: int, referred_id: int) -> None:
    """Called at /start time, before the reward is granted."""
    if referrer_id == referred_id:
        return
    async with async_session() as session:
        existing = await session.execute(
            select(ReferralLog).where(ReferralLog.referred_id == referred_id)
        )
        if existing.scalar_one_or_none():
            return  # already tracked, never overwrite
        session.add(ReferralLog(referrer_id=referrer_id, referred_id=referred_id, rewarded=False))
        await session.commit()


async def try_reward_referral(referred_id: int) -> int | None:
    """
    Called after the referred user passes Force Join.
    Grants points to the referrer exactly once. Returns referrer_id if rewarded.
    """
    async with async_session() as session:
        result = await session.execute(
            select(ReferralLog).where(ReferralLog.referred_id == referred_id)
        )
        log = result.scalar_one_or_none()
        if not log or log.rewarded:
            return None

        referrer_result = await session.execute(
            select(User).where(User.telegram_id == log.referrer_id)
        )
        referrer = referrer_result.scalar_one_or_none()
        if not referrer or referrer.is_banned:
            return None

        referrer.points += settings.referral_bonus_points
        referrer.referral_count += 1
        log.rewarded = True
        await session.commit()
        return log.referrer_id


async def get_referral_link(telegram_id: int) -> str:
    return f"https://t.me/{settings.bot_username}?start={telegram_id}"
