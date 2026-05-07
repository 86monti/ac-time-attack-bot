from __future__ import annotations

import re


class LapTimeParseError(ValueError):
    pass


_TIME_PATTERN = re.compile(
    r"^(?:(?P<minutes>\d+):)?(?P<seconds>\d{1,2})(?:[.](?P<milliseconds>\d{1,3}))?$"
)


def parse_lap_time(value: str) -> int:
    match = _TIME_PATTERN.match(value.strip())
    if not match:
        raise LapTimeParseError("Lap time must look like `1:23.456` or `83.456`.")

    minutes = int(match.group("minutes") or 0)
    seconds = int(match.group("seconds"))
    milliseconds_text = match.group("milliseconds") or "0"
    milliseconds = int(milliseconds_text.ljust(3, "0"))

    if seconds >= 60 and match.group("minutes"):
        raise LapTimeParseError("Seconds must be below 60 when minutes are provided.")

    total_ms = ((minutes * 60) + seconds) * 1000 + milliseconds
    if total_ms <= 0:
        raise LapTimeParseError("Lap time must be greater than zero.")
    return total_ms


def format_lap_time(milliseconds: int) -> str:
    if milliseconds <= 0:
        raise ValueError("milliseconds must be greater than zero")

    minutes, remainder = divmod(milliseconds, 60_000)
    seconds, ms = divmod(remainder, 1000)
    return f"{minutes}:{seconds:02}.{ms:03}"

