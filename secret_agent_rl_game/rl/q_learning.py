"""
Tabular Q-learning with epsilon-greedy exploration.
"""

from __future__ import annotations

import random
from collections import defaultdict
from typing import Hashable

from rl.base_agent import BaseAgent
from rl.policy import epsilon_greedy


class QLearningAgent(BaseAgent):
    """Off-policy TD control: max backup over next state-action pairs."""

    def __init__(
        self,
        n_actions: int,
        learning_rate: float = 0.12,
        gamma: float = 0.95,
        epsilon: float = 0.25,
        epsilon_min: float = 0.05,
        epsilon_decay: float = 0.9995,
        seed: int | None = None,
    ) -> None:
        super().__init__(n_actions, learning_rate, gamma)
        self.epsilon = epsilon
        self.epsilon_min = epsilon_min
        self.epsilon_decay = epsilon_decay
        self._rng = random.Random(seed)
        self._q: dict[Hashable, list[float]] = defaultdict(
            lambda: [0.0 for _ in range(n_actions)]
        )
        self.updates = 0

    def _ensure(self, state: Hashable) -> list[float]:
        if state not in self._q:
            self._q[state] = [0.0 for _ in range(self.n_actions)]
        return self._q[state]

    def q_values(self, state: Hashable) -> list[float]:
        return list(self._ensure(state))

    def best_action(self, state: Hashable) -> int:
        q = self._ensure(state)
        best = max(q)
        ties = [i for i, v in enumerate(q) if v == best]
        return self._rng.choice(ties)

    def select_action(self, state: Hashable, training: bool = True) -> int:
        q = self._ensure(state)
        eps = self.epsilon if training else 0.0
        return epsilon_greedy(self._rng, q, eps)

    def observe_transition(
        self,
        state: Hashable,
        action: int,
        reward: float,
        next_state: Hashable,
        done: bool,
        next_action: int | None = None,
    ) -> None:
        _ = next_action
        q_s = self._ensure(state)
        q_sn = self._ensure(next_state)
        target = reward
        if not done:
            target += self.gamma * max(q_sn)
        td = target - q_s[action]
        q_s[action] += self.lr * td
        self.updates += 1
        self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)

    def reset_episode(self) -> None:
        return

    def snapshot_stats(self) -> dict:
        return {
            "epsilon": round(self.epsilon, 4),
            "updates": self.updates,
            "states": len(self._q),
        }
