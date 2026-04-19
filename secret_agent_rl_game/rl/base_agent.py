"""
Abstract RL agent contract: select actions and learn from transitions.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Hashable


class BaseAgent(ABC):
    """Pluggable tabular agent used by training, autopilot, and suggestion HUD."""

    def __init__(self, n_actions: int, learning_rate: float = 0.12, gamma: float = 0.95) -> None:
        self.n_actions = n_actions
        self.lr = learning_rate
        self.gamma = gamma

    @abstractmethod
    def select_action(self, state: Hashable, training: bool = True) -> int:
        """Return an action index."""

    @abstractmethod
    def observe_transition(
        self,
        state: Hashable,
        action: int,
        reward: float,
        next_state: Hashable,
        done: bool,
        next_action: int | None = None,
    ) -> None:
        """Consume one TD tuple; SARSA uses ``next_action`` when ``done`` is False."""

    @abstractmethod
    def q_values(self, state: Hashable) -> list[float]:
        """Expose per-action values for debugging and UI overlays."""

    @abstractmethod
    def best_action(self, state: Hashable) -> int:
        """Greedy policy for evaluation overlays."""

    def reset_episode(self) -> None:
        """Optional hook between episodes (noop by default)."""
        return

    def snapshot_stats(self) -> dict[str, Any]:
        """Lightweight diagnostics for the side panel."""
        return {}
