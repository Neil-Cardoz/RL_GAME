"""
High-level orchestration: modes, episode flow, enemies, and RL bookkeeping.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from game.config import GameConfig, GameMode
from game.constants import Action
from game.enemies import EnemyManager
from game.environment import Environment, StepResult
from game.mission import MissionState
from rl.base_agent import BaseAgent
from rl.trainer import train_batch
from utils.map_generator import generate_map


@dataclass
class GameSession:
    """Single runnable session with mutable mode and rolling statistics."""

    config: GameConfig
    mode: GameMode = GameMode.MENU
    agent: BaseAgent | None = None
    enemy_manager: EnemyManager = field(default_factory=EnemyManager)
    rng: random.Random = field(default_factory=random.Random)

    env: Environment = field(init=False)
    total_episodes: int = 0
    wins: int = 0
    last_episode_reward: float = 0.0
    suggestion_action: int | None = None

    def __post_init__(self) -> None:
        self.env = Environment(self.config)
        self.env.mission = MissionState(stealth_mode=self.config.stealth_mission)
        self.rng = random.Random(self.config.seed)

    def new_mission(self) -> None:
        """Regenerate map and reset entities for a fresh attempt."""
        bp = generate_map(self.config)
        self.env.load_blueprint(bp)
        self.env.mission = MissionState(stealth_mode=self.config.stealth_mission)
        if self.config.moving_enemies:
            dmg = 12.0 * self.config.hazard_multiplier
            self.enemy_manager.reset(bp.enemy_spawn_cells, base_damage=dmg)

    def _walkable_for_enemy(self, r: int, c: int) -> bool:
        return self.env.walkable(r, c, for_enemy=True)

    def step_with_agent(self, action: Action) -> StepResult:
        """Shared path for manual or AI control with learning hooks."""
        state = self.env.state_key()
        result = self.env.step(action)
        next_state = self.env.state_key()

        if self.config.moving_enemies:
            self.enemy_manager.tick(self.rng, self.env.rows, self.env.cols, self._walkable_for_enemy)
            self.env.apply_moving_enemy_contact(self.enemy_manager.positions())
            if self.env.player.health <= 0:
                result = StepResult(result.reward, True, False, result.info)

        # Learn from transitions in every interactive mode except pure manual play.
        if self.agent is not None and self.mode in (
            GameMode.PLAY_AI,
            GameMode.AUTOPILOT,
            GameMode.MANUAL_SUGGEST,
        ):
            greedy = self.mode == GameMode.PLAY_AI
            na = (
                int(self.agent.select_action(next_state, training=not greedy))
                if not result.done
                else None
            )
            self.agent.observe_transition(
                state,
                int(action),
                result.reward,
                next_state,
                result.done,
                na,
            )

        self.last_episode_reward = self.env.episode_reward

        if self.agent is not None and self.mode == GameMode.MANUAL_SUGGEST:
            self.suggestion_action = self.agent.best_action(self.env.state_key())
        else:
            self.suggestion_action = None

        if result.done and result.success:
            self.wins += 1

        return result

    def training_tick(self) -> None:
        """Headless batch updates used when the sim runs in TRAIN mode."""
        if self.agent is None:
            return
        report = train_batch(
            self.env,
            self.agent,
            self.enemy_manager,
            self.config.train_episodes_per_tick,
            self.config.seed,
        )
        self.last_episode_reward = report.total_reward / max(1, report.episodes)
        self.wins += report.successes
        self.total_episodes += report.episodes

    def reset_scoreboard(self) -> None:
        self.total_episodes = 0
        self.wins = 0
        self.last_episode_reward = 0.0
