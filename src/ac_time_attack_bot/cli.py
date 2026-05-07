from __future__ import annotations

import argparse
import os

from dotenv import load_dotenv

from ac_time_attack_bot.storage import LeaderboardStore
from ac_time_attack_bot.time_utils import format_lap_time, parse_lap_time


def main() -> None:
    load_dotenv()
    parser = build_parser()
    args = parser.parse_args()

    store = LeaderboardStore(args.database)
    store.initialize()

    match args.command:
        case "init-db":
            print(f"Database ready at {args.database}")
        case "create-event":
            event = store.create_event(
                name=args.name,
                track=args.track,
                layout=args.layout,
                car_class=args.car_class,
                activate=args.activate,
            )
            status = "active" if event.status == "active" else "draft"
            print(f"Created {status} event #{event.id}: {event.name}")
        case "record-lap":
            event_id = args.event_id
            if event_id is None:
                active = store.get_active_event()
                if active is None:
                    raise SystemExit("No active event. Create one or pass --event-id.")
                event_id = active.id

            lap = store.record_lap(
                event_id=event_id,
                driver_name=args.driver,
                car=args.car,
                lap_ms=parse_lap_time(args.time),
                steam_guid=args.steam_guid,
                discord_id=args.discord_id,
                source="manual_cli",
                notes=args.notes,
            )
            print(
                f"Recorded lap #{lap.id}: {args.driver} "
                f"{format_lap_time(lap.lap_ms)} in {args.car}"
            )
        case "leaderboard":
            event_id = args.event_id
            if event_id is None:
                active = store.get_active_event()
                if active is None:
                    raise SystemExit("No active event. Create one or pass --event-id.")
                event_id = active.id

            entries = store.leaderboard(event_id, limit=args.limit)
            if not entries:
                print("No laps recorded yet.")
                return
            for position, entry in enumerate(entries, start=1):
                print(
                    f"{position:>2}. {entry.driver_name:<24} "
                    f"{format_lap_time(entry.lap_ms):>10}  {entry.car}"
                )
        case _:
            parser.print_help()


def build_parser() -> argparse.ArgumentParser:
    default_database = os.getenv("DATABASE_PATH", "data/time_attack.sqlite3")
    parser = argparse.ArgumentParser(description="AC practice time attack leaderboard tools")
    parser.add_argument("--database", default=default_database, help="SQLite database path")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("init-db", help="Create the database schema")

    create_event = subparsers.add_parser("create-event", help="Create a time attack event")
    create_event.add_argument("--name", required=True)
    create_event.add_argument("--track", required=True)
    create_event.add_argument("--layout", default="default")
    create_event.add_argument("--car-class", default="Open")
    create_event.add_argument("--activate", action="store_true")

    record_lap = subparsers.add_parser("record-lap", help="Record a manual lap")
    record_lap.add_argument("--event-id", type=int)
    record_lap.add_argument("--driver", required=True)
    record_lap.add_argument("--car", required=True)
    record_lap.add_argument("--time", required=True)
    record_lap.add_argument("--steam-guid")
    record_lap.add_argument("--discord-id")
    record_lap.add_argument("--notes")

    leaderboard = subparsers.add_parser("leaderboard", help="Show the leaderboard")
    leaderboard.add_argument("--event-id", type=int)
    leaderboard.add_argument("--limit", type=int, default=10)
    return parser


if __name__ == "__main__":
    main()
