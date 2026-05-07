from __future__ import annotations

import os

from dotenv import load_dotenv

from ac_time_attack_bot.bot import build_bot
from ac_time_attack_bot.storage import LeaderboardStore


def main() -> None:
    load_dotenv()

    token = os.getenv("DISCORD_BOT_TOKEN")
    if not token:
        raise SystemExit("DISCORD_BOT_TOKEN is missing. Add it to .env first.")

    database_path = os.getenv("DATABASE_PATH", "data/time_attack.sqlite3")
    guild_id_value = os.getenv("DISCORD_GUILD_ID") or None
    guild_id = int(guild_id_value) if guild_id_value else None

    store = LeaderboardStore(database_path)
    bot = build_bot(store, guild_id=guild_id)
    bot.run(token)


if __name__ == "__main__":
    main()

