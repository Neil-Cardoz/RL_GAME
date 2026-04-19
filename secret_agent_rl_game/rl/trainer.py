"""
Fast episodic rollouts for training mode without coupling to the render loop.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from game.config import GameConfig
from game.constants import Action
from game.enemies import EnemyManager
from game.environment import Environment, StepResult
from rl.base_agent import BaseAgent
from utils.map_generator import generate_map


@dataclass
class EpisodeReport:
    """Aggregated stats after a batch of environment-only training."""

    episodes: int
    total_reward: float
    successes: int


def run_training_episode(
    env: Environment,
    agent: BaseAgent,
    enemy_manager: EnemyManager | None,
    rng: random.Random,
) -> tuple[float, bool]:
    """Simulate until termination; returns cumulative reward and success flag."""
    blueprint = generate_map(env.config)
    env.load_blueprint(blueprint)
    em = enemy_manager
    if env.config.moving_enemies:
        if em is None:
            em = EnemyManager()
        dmg = 10.0 * env.config.hazard_multiplier
        em.reset(blueprint.enemy_spawn_cells, base_damage=dmg)
    else:
        em = None

    agent.reset_episode()
    state = env.state_key()
    done = False
    total = 0.0
    success = False
    steps = 0
    max_steps = env.rows * env.cols * 8

    def walkable(r: int, c: int) -> bool:
        return env.walkable(r, c)

    while not done and steps < max_steps:
        action = Action(agent.select_action(state, training=True))
        result = env.step(action)
        next_state = env.state_key()

        if em is not None:
            em.tick(rng, env.rows, env.cols, walkable)
            env.apply_moving_enemy_contact(em.positions())
            if env.player.health <= 0:
                result = StepResult(result.reward, True, False, result.info)

        na = (
            int(agent.select_action(next_state, training=True))
            if not result.done
            else None
        )
        agent.observe_transition(
            state,
            int(action),
            result.reward,
            next_state,
            result.done,
            na,
        )
        total += result.reward
        state = next_state
        done = result.done
        success = result.success
        steps += 1

    return total, success


def train_batch(
    env: Environment,
    agent: BaseAgent,
    enemy_manager: EnemyManager | None,
    episodes: int,
    seed: int | None,
) -> EpisodeReport:
    """Run several episodes back-to-back for the TRAIN game mode."""
    rng = random.Random(seed)
    total_r = 0.0
    wins = 0
    for _ in range(episodes):
        r, ok = run_training_episode(env, agent, enemy_manager, rng)
        total_r += r
        if ok:
            wins += 1
    return EpisodeReport(episodes=episodes, total_reward=total_r, successes=wins)
