"""
Central configuration loaded from environment variables (.env).
"""
import os
from dataclasses import dataclass, field
from dotenv import load_dotenv

load_dotenv()


def _split_env_list(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


@dataclass(frozen=True)
class Settings:
    bot_token: str = os.getenv("BOT_TOKEN", "")
    owner_id: int = int(os.getenv("OWNER_ID", "0"))
    database_url: str = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./database/bot.db")

    force_join_chats: list[str] = field(
        default_factory=lambda: _split_env_list(os.getenv("FORCE_JOIN_CHATS", ""))
    )

    referral_bonus_points: int = int(os.getenv("REFERRAL_BONUS_POINTS", "2"))
    script_price: int = int(os.getenv("SCRIPT_PRICE", "30"))
    file_price: int = int(os.getenv("FILE_PRICE", "36"))
    api_price: int = int(os.getenv("API_PRICE", "20"))

    welcome_image_url: str = os.getenv("WELCOME_IMAGE_URL", "")
    bot_username: str = os.getenv("BOT_USERNAME", "")

    def validate(self) -> None:
        missing = []
        if not self.bot_token:
            missing.append("BOT_TOKEN")
        if not self.owner_id:
            missing.append("OWNER_ID")
        if missing:
            raise RuntimeError(
                f"Missing required environment variables: {', '.join(missing)}. "
                f"Copy .env.example to .env and fill in the values."
            )


settings = Settings()
