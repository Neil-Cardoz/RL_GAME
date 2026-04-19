"""
Patrolling hostiles for advanced difficulty: simple random mobility with contact damage.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from game.constants import ACTION_DELTAS


@dataclass
class Enemy:
    """Lightweight moving hazard occupying a grid cell."""

    row: int
    col: int
    damage: float = 12.0

    def step(self, rng, rows: int, cols: int, walkable) -> None:
        """Random cardinal move; respects walls and locked doors."""
        for _ in range(4):
            dr, dc = ACTION_DELTAS[rng.randrange(4)]
            nr, nc = self.row + dr, self.col + dc
            if nr < 0 or nc < 0 or nr >= rows or nc >= cols:
                continue
            if not walkable(nr, nc):
                continue
            self.row, self.col = nr, nc
            return


@dataclass
class EnemyManager:
    """Keeps moving enemies in sync with the static grid."""

    enemies: list[Enemy] = field(default_factory=list)

    def reset(self, spawns: list[tuple[int, int]], base_damage: float) -> None:
        self.enemies = [Enemy(r, c, damage=base_damage) for r, c in spawns]

    def positions(self) -> set[tuple[int, int]]:
        return {(e.row, e.col) for e in self.enemies}

    def tick(self, rng, rows: int, cols: int, walkable) -> None:
        for e in self.enemies:
            e.step(rng, rows, cols, walkable)
