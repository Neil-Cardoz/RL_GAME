"""
Player stats: position, vitals, inventory, and stealth-related alert response.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from game.constants import MAX_ALERT, MAX_ENERGY, MAX_HEALTH


@dataclass
class Player:
    """Secret agent controlled by human or RL policy."""

    row: int
    col: int
    health: float = MAX_HEALTH
    energy: float = MAX_ENERGY
    score: float = 0.0
    inventory_keycard: bool = False
    inventory_intel: bool = False
    alert_level: float = 0.0
    stealth_rating: float = 1.0  # upgrade: reduces camera impact
    noise_radius: int = 1

    def reset_at(self, row: int, col: int) -> None:
        """Spawn position and default vitals for a new episode."""
        self.row = row
        self.col = col
        self.health = MAX_HEALTH
        self.energy = MAX_ENERGY
        self.score = 0.0
        self.inventory_keycard = False
        self.inventory_intel = False
        self.alert_level = 0.0

    def drain_energy(self, amount: float) -> None:
        self.energy = max(0.0, self.energy - amount)

    def heal(self, amount: float) -> None:
        self.health = min(MAX_HEALTH, self.health + amount)

    def damage(self, amount: float) -> None:
        self.health = max(0.0, self.health - amount)

    def add_alert(self, amount: float) -> None:
        self.alert_level = min(MAX_ALERT, self.alert_level + amount)

    def reduce_alert(self, amount: float) -> None:
        self.alert_level = max(0.0, self.alert_level - amount)
