"""Value helpers for MemCard Pro."""

import re
from typing import Any

_SIZE_PATTERN = re.compile(
    r"^\s*(\d+(?:\.\d+)?)\s*(KB|KIB|MB|MIB|BLOCKS?)?\s*$",
    re.IGNORECASE,
)


def capacity_kilobytes(value: Any, mode: str) -> int | float | None:
    """Normalize GC blocks and PS card sizes to kilobytes."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        normalized_mode = mode.upper()
        capacity = float(value)
        if normalized_mode == "GC":
            capacity *= 8
        elif normalized_mode != "PS1":
            capacity *= 1024
        return int(capacity) if capacity.is_integer() else round(capacity, 1)

    match = _SIZE_PATTERN.match(str(value))
    if match is None:
        return None
    amount = float(match.group(1))
    unit = (match.group(2) or "MB").upper()
    multiplier = 8 if unit.startswith("BLOCK") else 1 if unit.startswith("K") else 1024
    capacity = amount * multiplier
    return int(capacity) if capacity.is_integer() else round(capacity, 1)


def release_channel(version: str, mode: str) -> str | None:
    """Choose a release channel from firmware generation and console mode."""
    if version.startswith("1."):
        return "memcard-pro2"
    if version.startswith("3."):
        return (
            "memcard-pro-gc"
            if mode.upper() in {"GC", "GAMECUBE", "WII"}
            else "memcard-pro"
        )
    return None
