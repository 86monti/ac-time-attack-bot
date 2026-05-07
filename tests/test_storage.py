from __future__ import annotations

from ac_time_attack_bot.storage import LeaderboardStore


def test_leaderboard_keeps_each_drivers_best_lap(tmp_path):
    store = LeaderboardStore(tmp_path / "test.sqlite3")
    store.initialize()
    event = store.create_event("GT3 at Spa", "spa", "default", "GT3", activate=True)

    store.record_lap(event.id, "Danny", "bmw_z4_gt3", 140_000, discord_id="1")
    store.record_lap(event.id, "Danny", "bmw_z4_gt3", 138_500, discord_id="1")
    store.record_lap(event.id, "Casey", "ks_audi_r8_lms", 139_000, discord_id="2")

    entries = store.leaderboard(event.id)

    assert [entry.driver_name for entry in entries] == ["Danny", "Casey"]
    assert [entry.lap_ms for entry in entries] == [138_500, 139_000]


def test_invalid_laps_do_not_count(tmp_path):
    store = LeaderboardStore(tmp_path / "test.sqlite3")
    store.initialize()
    event = store.create_event("MX5 at Brands", "brands_hatch", "indy", "MX5", activate=True)

    store.record_lap(event.id, "Danny", "mx5_cup", 60_000, discord_id="1", valid=False)
    store.record_lap(event.id, "Danny", "mx5_cup", 61_000, discord_id="1", valid=True)

    entries = store.leaderboard(event.id)

    assert len(entries) == 1
    assert entries[0].lap_ms == 61_000


def test_driver_best_lap_can_use_display_name(tmp_path):
    store = LeaderboardStore(tmp_path / "test.sqlite3")
    store.initialize()
    event = store.create_event("Practice Night", "vallelunga", activate=True)

    store.record_lap(event.id, "Steam Danny", "mx5_cup", 61_000)
    store.record_lap(event.id, "Steam Danny", "mx5_cup", 60_500)

    best = store.driver_best_lap(event.id, driver_name="steam danny")

    assert best is not None
    assert best.driver_name == "Steam Danny"
    assert best.lap_ms == 60_500


def test_active_event_replaces_previous_active_event(tmp_path):
    store = LeaderboardStore(tmp_path / "test.sqlite3")
    store.initialize()
    first = store.create_event("First", "spa", activate=True)
    second = store.create_event("Second", "monza", activate=True)

    active = store.get_active_event()

    assert active is not None
    assert active.id == second.id
    assert first.id != second.id
