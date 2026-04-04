"""
helpers.py
----------
General utility helpers shared across the project.

This module intentionally keeps lightweight, reusable functions that do not
belong to one specific subsystem (AI, core logic, or UI).
"""

from __future__ import annotations

from typing import Iterable

from core.constants import PLAYER_ONE, PLAYER_TWO


def opponent_of(player: int) -> int:
    """Return the opposite player token."""
    if player not in (PLAYER_ONE, PLAYER_TWO):
        raise ValueError("player must be PLAYER_ONE or PLAYER_TWO")
    return PLAYER_TWO if player == PLAYER_ONE else PLAYER_ONE


def clamp_int(value: int, min_value: int, max_value: int) -> int:
    """Clamp integer value to inclusive [min_value, max_value] range."""
    if min_value > max_value:
        raise ValueError("min_value must be <= max_value")
    return max(min_value, min(value, max_value))


def clamp_float(value: float, min_value: float, max_value: float) -> float:
    """Clamp float value to inclusive [min_value, max_value] range."""
    if min_value > max_value:
        raise ValueError("min_value must be <= max_value")
    return max(min_value, min(value, max_value))


def format_move(player: int, col: int, row: int) -> str:
    """Format move tuple into a readable text snippet."""
    name = "P1" if player == PLAYER_ONE else "P2"
    return f"{name} -> col={col}, row={row}"


def average(values: Iterable[float]) -> float:
    """Return arithmetic mean. Returns 0.0 for an empty iterable."""
    data = list(values)
    if not data:
        return 0.0
    return sum(data) / len(data)
