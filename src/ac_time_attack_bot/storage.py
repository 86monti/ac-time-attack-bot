from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from ac_time_attack_bot.models import Event, Lap, LeaderboardEntry


class LeaderboardStore:
    def __init__(self, database_path: str | Path) -> None:
        self.database_path = Path(database_path)

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            yield connection
            connection.commit()
        finally:
            connection.close()

    def initialize(self) -> None:
        with self.connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    track TEXT NOT NULL,
                    layout TEXT NOT NULL DEFAULT 'default',
                    car_class TEXT NOT NULL DEFAULT 'Open',
                    status TEXT NOT NULL DEFAULT 'draft'
                        CHECK (status IN ('draft', 'active', 'archived')),
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS drivers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    driver_name TEXT NOT NULL,
                    steam_guid TEXT UNIQUE,
                    discord_id TEXT UNIQUE,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS laps (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_id INTEGER NOT NULL REFERENCES events(id) ON DELETE CASCADE,
                    driver_id INTEGER NOT NULL REFERENCES drivers(id) ON DELETE CASCADE,
                    car TEXT NOT NULL,
                    lap_ms INTEGER NOT NULL CHECK (lap_ms > 0),
                    valid INTEGER NOT NULL DEFAULT 1 CHECK (valid IN (0, 1)),
                    source TEXT NOT NULL,
                    recorded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    notes TEXT,
                    raw_payload TEXT
                );

                CREATE INDEX IF NOT EXISTS idx_laps_event_valid_time
                    ON laps(event_id, valid, lap_ms);

                CREATE INDEX IF NOT EXISTS idx_laps_driver_event
                    ON laps(driver_id, event_id);
                """
            )

    def create_event(
        self,
        name: str,
        track: str,
        layout: str = "default",
        car_class: str = "Open",
        activate: bool = False,
    ) -> Event:
        status = "active" if activate else "draft"
        with self.connect() as connection:
            if activate:
                connection.execute("UPDATE events SET status = 'draft' WHERE status = 'active'")
            cursor = connection.execute(
                """
                INSERT INTO events (name, track, layout, car_class, status)
                VALUES (?, ?, ?, ?, ?)
                """,
                (name, track, layout, car_class, status),
            )
            event_id = int(cursor.lastrowid)
            row = connection.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone()
        return _event_from_row(row)

    def get_active_event(self) -> Event | None:
        with self.connect() as connection:
            row = connection.execute(
                "SELECT * FROM events WHERE status = 'active' ORDER BY id DESC LIMIT 1"
            ).fetchone()
        return _event_from_row(row) if row else None

    def record_lap(
        self,
        event_id: int,
        driver_name: str,
        car: str,
        lap_ms: int,
        steam_guid: str | None = None,
        discord_id: str | None = None,
        valid: bool = True,
        source: str = "manual",
        notes: str | None = None,
        raw_payload: str | None = None,
    ) -> Lap:
        with self.connect() as connection:
            self._require_event(connection, event_id)
            driver_id = self._upsert_driver(connection, driver_name, steam_guid, discord_id)
            cursor = connection.execute(
                """
                INSERT INTO laps (
                    event_id, driver_id, car, lap_ms, valid, source, notes, raw_payload
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event_id,
                    driver_id,
                    car,
                    lap_ms,
                    1 if valid else 0,
                    source,
                    notes,
                    raw_payload,
                ),
            )
            lap_id = int(cursor.lastrowid)
            row = connection.execute("SELECT * FROM laps WHERE id = ?", (lap_id,)).fetchone()
        return _lap_from_row(row)

    def leaderboard(self, event_id: int, limit: int = 10) -> list[LeaderboardEntry]:
        with self.connect() as connection:
            self._require_event(connection, event_id)
            rows = connection.execute(
                """
                WITH ranked AS (
                    SELECT
                        l.driver_id,
                        d.driver_name,
                        d.steam_guid,
                        d.discord_id,
                        l.car,
                        l.lap_ms,
                        l.recorded_at,
                        ROW_NUMBER() OVER (
                            PARTITION BY l.driver_id
                            ORDER BY l.lap_ms ASC, l.recorded_at ASC
                        ) AS row_number
                    FROM laps l
                    JOIN drivers d ON d.id = l.driver_id
                    WHERE l.event_id = ? AND l.valid = 1
                )
                SELECT *
                FROM ranked
                WHERE row_number = 1
                ORDER BY lap_ms ASC, recorded_at ASC
                LIMIT ?
                """,
                (event_id, limit),
            ).fetchall()
        return [_leaderboard_entry_from_row(row) for row in rows]

    def driver_best_lap(
        self,
        event_id: int,
        *,
        discord_id: str | None = None,
        steam_guid: str | None = None,
        driver_name: str | None = None,
    ) -> LeaderboardEntry | None:
        if not discord_id and not steam_guid and not driver_name:
            raise ValueError("discord_id, steam_guid, or driver_name is required")

        filters: list[str] = ["l.event_id = ?", "l.valid = 1"]
        values: list[object] = [event_id]
        if discord_id:
            filters.append("d.discord_id = ?")
            values.append(discord_id)
        if steam_guid:
            filters.append("d.steam_guid = ?")
            values.append(steam_guid)
        if driver_name:
            filters.append("LOWER(d.driver_name) = LOWER(?)")
            values.append(driver_name)

        with self.connect() as connection:
            self._require_event(connection, event_id)
            row = connection.execute(
                f"""
                SELECT
                    l.driver_id,
                    d.driver_name,
                    d.steam_guid,
                    d.discord_id,
                    l.car,
                    l.lap_ms,
                    l.recorded_at
                FROM laps l
                JOIN drivers d ON d.id = l.driver_id
                WHERE {' AND '.join(filters)}
                ORDER BY l.lap_ms ASC, l.recorded_at ASC
                LIMIT 1
                """,
                values,
            ).fetchone()
        return _leaderboard_entry_from_row(row) if row else None

    def _require_event(self, connection: sqlite3.Connection, event_id: int) -> None:
        row = connection.execute("SELECT id FROM events WHERE id = ?", (event_id,)).fetchone()
        if row is None:
            raise ValueError(f"Event #{event_id} does not exist")

    def _upsert_driver(
        self,
        connection: sqlite3.Connection,
        driver_name: str,
        steam_guid: str | None,
        discord_id: str | None,
    ) -> int:
        driver = self._find_driver(
            connection,
            driver_name=driver_name,
            steam_guid=steam_guid,
            discord_id=discord_id,
        )
        if driver:
            connection.execute(
                """
                UPDATE drivers
                SET driver_name = ?,
                    steam_guid = COALESCE(?, steam_guid),
                    discord_id = COALESCE(?, discord_id),
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (driver_name, steam_guid, discord_id, driver["id"]),
            )
            return int(driver["id"])

        cursor = connection.execute(
            """
            INSERT INTO drivers (driver_name, steam_guid, discord_id)
            VALUES (?, ?, ?)
            """,
            (driver_name, steam_guid, discord_id),
        )
        return int(cursor.lastrowid)

    def _find_driver(
        self,
        connection: sqlite3.Connection,
        *,
        driver_name: str,
        steam_guid: str | None,
        discord_id: str | None,
    ) -> sqlite3.Row | None:
        if steam_guid:
            row = connection.execute(
                "SELECT * FROM drivers WHERE steam_guid = ?",
                (steam_guid,),
            ).fetchone()
            if row:
                return row
        if discord_id:
            row = connection.execute(
                "SELECT * FROM drivers WHERE discord_id = ?",
                (discord_id,),
            ).fetchone()
            if row:
                return row
        return connection.execute(
            "SELECT * FROM drivers WHERE LOWER(driver_name) = LOWER(?) ORDER BY id ASC LIMIT 1",
            (driver_name,),
        ).fetchone()


def _event_from_row(row: sqlite3.Row) -> Event:
    return Event(
        id=int(row["id"]),
        name=str(row["name"]),
        track=str(row["track"]),
        layout=str(row["layout"]),
        car_class=str(row["car_class"]),
        status=str(row["status"]),
        created_at=str(row["created_at"]),
    )


def _lap_from_row(row: sqlite3.Row) -> Lap:
    return Lap(
        id=int(row["id"]),
        event_id=int(row["event_id"]),
        driver_id=int(row["driver_id"]),
        car=str(row["car"]),
        lap_ms=int(row["lap_ms"]),
        valid=bool(row["valid"]),
        source=str(row["source"]),
        recorded_at=str(row["recorded_at"]),
        notes=row["notes"],
    )


def _leaderboard_entry_from_row(row: sqlite3.Row) -> LeaderboardEntry:
    return LeaderboardEntry(
        driver_id=int(row["driver_id"]),
        driver_name=str(row["driver_name"]),
        steam_guid=row["steam_guid"],
        discord_id=row["discord_id"],
        car=str(row["car"]),
        lap_ms=int(row["lap_ms"]),
        recorded_at=str(row["recorded_at"]),
    )
