"""
Runtime configuration: map size, difficulty, seeds, and display options.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class Difficulty(str, Enum):
    """Tuning presets for hazards, rewards, and optional moving enemies."""

    RECRUIT = "recruit"
    AGENT = "agent"
    BLACK_OPS = "black_ops"


class GameMode(str, Enum):
    """High-level play mode selected from the menu or toggled in-game."""

    MENU = "menu"
    MANUAL = "manual"
    TRAIN = "train"
    PLAY_AI = "play_ai"
    AUTOPILOT = "autopilot"
    MANUAL_SUGGEST = "manual_suggest"


@dataclass
class GameConfig:
    """Single source of truth for a mission run."""

    rows: int = 14
    cols: int = 14
    seed: int | None = 42
    difficulty: Difficulty = Difficulty.AGENT
    stealth_mission: bool = False
    moving_enemies: bool = False
    cell_size: int = 44
    sidebar_width: int = 320
    fps: int = 60
    train_episodes_per_tick: int = 1
    rl_algorithm: str = "q_learning"  # or "sarsa"

    # Difficulty scaling (applied in environment / generator)
    hazard_multiplier: float = field(init=False)
    reward_multiplier: float = field(init=False)

    def __post_init__(self) -> None:
        self.apply_difficulty()

    def apply_difficulty(self) -> None:
        """Map Difficulty to numeric multipliers used by hazards and scoring."""
        if self.difficulty == Difficulty.RECRUIT:
            self.hazard_multiplier = 0.65
            self.reward_multiplier = 1.15
            self.moving_enemies = False
        elif self.difficulty == Difficulty.AGENT:
            self.hazard_multiplier = 1.0
            self.reward_multiplier = 1.0
        else:  # BLACK_OPS
            self.hazard_multiplier = 1.35
            self.reward_multiplier = 0.9
            self.moving_enemies = True
