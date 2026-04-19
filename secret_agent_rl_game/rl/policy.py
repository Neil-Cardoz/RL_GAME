"""
Action selection: epsilon-greedy exploration with optional decay.
"""

from __future__ import annotations

import random
from typing import Hashable, Protocol, Sequence


class SupportsGreedy(Protocol):
    def best_action(self, state: Hashable) -> int:
        ...


def epsilon_greedy(
    rng: random.Random,
    q_values: Sequence[float],
    epsilon: float,
) -> int:
    """Pick a random action with probability epsilon; else argmax Q."""
    if rng.random() < epsilon:
        return rng.randrange(len(q_values))
    best = max(q_values)
    # Tie-break randomly among maxima for stability
    candidates = [i for i, v in enumerate(q_values) if v == best]
    return rng.choice(candidates)
