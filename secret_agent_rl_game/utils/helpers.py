"""
Small pure helpers: clamping, formatting, and lightweight RNG utilities.
"""

from __future__ import annotations

import random
from typing import TypeVar

T = TypeVar("T")


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def fmt_reward(value: float) -> str:
    """One decimal place for HUD labels; keeps the panel readable."""
    return f"{value:+.1f}"


def seeded_rng(seed: int | None) -> random.Random:
    return random.Random(seed)


def pick_empty(
    grid: list[list[object]],
    rng: random.Random,
    predicate,
    max_tries: int = 400,
) -> tuple[int, int] | None:
    """Sample a cell satisfying predicate(row, col)."""
    rows, cols = len(grid), len(grid[0])
    for _ in range(max_tries):
        r, c = rng.randrange(rows), rng.randrange(cols)
        if predicate(r, c):
            return r, c
    return None
