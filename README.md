# Telegram Toolkit Bot

Premium Telegram Toolkit Bot built with **Python 3.12+** and **Aiogram 3.x**.
Users unlock premium resources (Script Bin, Bot Files, Free APIs) using Points,
earned through a referral system and admin grants.

**Owner:** @druzzdev2

## Features

- **Script Bin** — admin adds a name + MediaFire link; users unlock for points and get an auto-generated download button.
- **Bot Files** — admin uploads any file type (zip, rar, py, js, json, txt, apk, ...); Telegram stores it, users receive the original file on unlock.
- **Free APIs** — admin adds a name + link; users unlock for points.
- **Referral system** — every user gets a personal link; a successful, verified, non-duplicate referral grants bonus points.
- **Force Join** — users must join every configured channel/group before using the bot, with a ✅ Verify button.
- **User dashboard** — profile, points, referral stats, purchase history.
- **Full admin panel** — manage all three categories (add/edit/delete/list), broadcast system (text/photo/video/animation/document, forward or copy), user & points management commands, statistics, top users leaderboard, delete tool, settings view.
- **HTML formatting** — every bot message uses bold text inside a Telegram `<blockquote>`.
- **Security** — owner-only admin panel, per-user rate limiting, ban system, input validation, duplicate-referral protection, SQLAlchemy ORM (parameterized — no raw SQL/SQL-injection surface).

## Project Structure

```
config/           # settings.py — env-driven configuration
database/         # async SQLAlchemy engine/session
models/           # ORM models (User, ScriptBin, BotFile, FreeAPI, Purchase, ReferralLog, BroadcastLog, BotSetting)
handlers/
  user/           # start, dashboard, help/referral/support, toolkit
  admin/          # panel/stats, manage_items (CRUD), users_points, broadcast, settings
  error_handler.py
middlewares/      # throttling, ban check, force join gate
filters/          # is_owner
services/         # business logic: user, referral, toolkit (CRUD+purchase), broadcast, force_join
keyboards/        # inline keyboard builders (user + admin)
states/           # FSM states for multi-step admin flows
utils/            # logger, HTML formatting helpers
main.py           # entry point
requirements.txt
.env.example
```

## Setup

1. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment**

   ```bash
   cp .env.example .env
   ```

   Edit `.env`:

   | Variable | Description |
   |---|---|
   | `BOT_TOKEN` | Token from @BotFather |
   | `OWNER_ID` | Your numeric Telegram ID (admin panel access) |
   | `DATABASE_URL` | SQLite (default) or PostgreSQL connection string |
   | `FORCE_JOIN_CHATS` | Comma-separated `@username` list of required channels/groups. **The bot must be an admin in each one** to check membership. |
   | `REFERRAL_BONUS_POINTS` | Points awarded per successful referral (default 2) |
   | `SCRIPT_PRICE` / `FILE_PRICE` / `API_PRICE` | Default prices per category (30 / 36 / 20) |
   | `WELCOME_IMAGE_URL` | Image shown on `/start` |
   | `BOT_USERNAME` | Your bot's @username, used to build referral links |

   For PostgreSQL, uncomment the `DATABASE_URL` example line and comment out the SQLite one.

3. **Run**

   ```bash
   python main.py
   ```

   Tables are created automatically on first run.

## Admin Commands

- `/admin` — open the admin dashboard
- `/free_point USER_ID AMOUNT` — grant points
- `/remove_point USER_ID AMOUNT` — deduct points
- `/reset_point USER_ID` — reset points to 0
- `/ban USER_ID` / `/unban USER_ID`
- `/userinfo USER_ID`

All admin commands and the admin panel are restricted to `OWNER_ID` via the `IsOwner` filter.

## Deployment

Works on any environment that can run a long-lived Python process (Railway, a VPS, Docker, systemd, etc.). Point `DATABASE_URL` at PostgreSQL for production/multi-instance use — SQLite is fine for smaller single-instance deployments.

## Notes

- Every user-facing message is HTML-formatted with bold text inside `<blockquote>` per spec.
- All keyboards are `InlineKeyboardMarkup` only; there is no `ReplyKeyboard` anywhere.
- Duplicate referral rewards are prevented via a unique `referred_id` constraint in `ReferralLog`.
- Duplicate purchases of the same item by the same user do not double-charge; the resource is simply re-delivered.
