from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Event:
    id: int
    name: str
    track: str
    layout: str
    car_class: str
    status: str
    created_at: str


@dataclass(frozen=True)
class Lap:
    id: int
    event_id: int
    driver_id: int
    car: str
    lap_ms: int
    valid: bool
    source: str
    recorded_at: str
    notes: str | None = None


@dataclass(frozen=True)
class LeaderboardEntry:
    driver_id: int
    driver_name: str
    steam_guid: str | None
    discord_id: str | None
    car: str
    lap_ms: int
    recorded_at: str

