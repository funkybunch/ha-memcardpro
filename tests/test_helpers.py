"""Test MemCard Pro value helpers."""

import pytest

from custom_components.memcardpro.helpers import (
    capacity_kilobytes,
    release_channel,
)


@pytest.mark.parametrize(
    ("value", "mode", "expected"),
    [
        ("1019 Blocks", "GC", 8152),
        ("128KB", "PS1", 128),
        (8, "PS2", 8192),
        (128, "PS1", 128),
        (251, "GC", 2008),
        ("invalid", "PS2", None),
        (None, "PS2", None),
    ],
)
def test_capacity_kilobytes(
    value: int | str | None, mode: str, expected: int | None
) -> None:
    """Normalize all supported card capacity formats to kB."""
    assert capacity_kilobytes(value, mode) == expected


@pytest.mark.parametrize(
    ("version", "mode", "expected"),
    [
        ("3.0.3", "GC", "memcard-pro-gc"),
        ("3.3.0", "PS2", "memcard-pro"),
        ("1.6.0", "PS1", "memcard-pro2"),
        ("2.0.0", "PS2", None),
    ],
)
def test_release_channel(version: str, mode: str, expected: str | None) -> None:
    """Select the matching firmware release feed."""
    assert release_channel(version, mode) == expected
