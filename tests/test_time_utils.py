from __future__ import annotations

import pytest

from ac_time_attack_bot.time_utils import LapTimeParseError, format_lap_time, parse_lap_time


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("1:23.456", 83_456),
        ("83.456", 83_456),
        ("0:59.9", 59_900),
        ("2:03", 123_000),
    ],
)
def test_parse_lap_time(value, expected):
    assert parse_lap_time(value) == expected


def test_parse_lap_time_rejects_bad_values():
    with pytest.raises(LapTimeParseError):
        parse_lap_time("1:75.000")


def test_format_lap_time():
    assert format_lap_time(83_456) == "1:23.456"

