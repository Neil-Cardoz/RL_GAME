"""
Grid world dynamics: fog-of-war discovery, rewards, hazards, and mission-shaped transitions.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Any

from game.config import GameConfig
from game.constants import (
    ACTION_DELTAS,
    MAX_ENERGY,
    NUM_ACTIONS,
    Action,
    TileKind,
)
from game.mission import MissionState
from game.player import Player
from game.tiles import TILE_SPECS, Tile
from utils.map_generator import MapBlueprint


@dataclass
class StepResult:
    """Outcome of a single transition for RL and HUD wiring."""

    reward: float
    done: bool
    success: bool
    info: dict[str, Any]


class Environment:
    """
    Core simulation: movement, tile effects, discovery overlay, and episode termination.
    """

    def __init__(self, config: GameConfig) -> None:
        self.config = config
        self.grid: list[list[Tile]] = []
        self.player = Player(0, 0)
        self.mission = MissionState(stealth_mode=config.stealth_mission)
        self.rows = 0
        self.cols = 0
        self._teleport_partner: dict[tuple[int, int], tuple[int, int]] = {}
        self._rng = random.Random(config.seed)
        self.last_action: Action | None = None
        self.last_reward: float = 0.0
        self.episode_reward: float = 0.0
        self._enemy_spawns: list[tuple[int, int]] = []

    # --- setup ---
    def load_blueprint(self, blueprint: MapBlueprint) -> None:
        """Hydrate grid state from procedural generation output."""
        self.grid = blueprint.grid
        self.rows = len(self.grid)
        self.cols = len(self.grid[0])
        self.player.reset_at(blueprint.start_row, blueprint.start_col)
        self._enemy_spawns = list(blueprint.enemy_spawn_cells)
        self._teleport_partner.clear()
        for a, b in blueprint.teleport_pairs:
            self._teleport_partner[a] = b
            self._teleport_partner[b] = a
        self._reset_discovery()
        self._reveal_around_player()
        self.episode_reward = 0.0
        self.last_reward = 0.0

    def _reset_discovery(self) -> None:
        for row in self.grid:
            for t in row:
                t.discovered = False
                t.visit_count = 0
                t.last_step_reward = 0.0
                t.cumulative_reward = 0.0
                t.pickup_consumed = False
                if t.kind == TileKind.LOCKED_DOOR:
                    t.door_unlocked = False

    def _reveal_around_player(self) -> None:
        r, c = self.player.row, self.player.col
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                nr, nc = r + dr, c + dc
                if 0 <= nr < self.rows and 0 <= nc < self.cols:
                    self.grid[nr][nc].discovered = True
        self.grid[r][c].discovered = True

    def walkable(self, row: int, col: int, for_enemy: bool = False) -> bool:
        """Movement mask for the player and patrolling enemies."""
        t = self.grid[row][col]
        if t.kind == TileKind.WALL:
            return False
        if t.kind == TileKind.LOCKED_DOOR:
            if t.door_unlocked:
                return True
            if for_enemy:
                return False
            return self.player.inventory_keycard
        return True

    def _attempt_move(self, action: Action) -> tuple[int, int, float]:
        """Returns new position (may equal old) and movement penalty."""
        dr, dc = ACTION_DELTAS[int(action)]
        nr, nc = self.player.row + dr, self.player.col + dc
        penalty = 0.0
        if not (0 <= nr < self.rows and 0 <= nc < self.cols):
            return self.player.row, self.player.col, -0.5
        target = self.grid[nr][nc]
        if target.kind == TileKind.WALL:
            return self.player.row, self.player.col, -0.25
        if target.kind == TileKind.LOCKED_DOOR and not (
            target.door_unlocked or self.player.inventory_keycard
        ):
            return self.player.row, self.player.col, -0.4
        step_cost = abs(TILE_SPECS[TileKind.EMPTY].base_reward) * 0.5
        self.player.drain_energy(step_cost * 4.0)
        return nr, nc, -step_cost

    def _apply_tile_effect(self, tile: Tile) -> float:
        """Resolve interactions after stepping onto a cell; returns reward delta."""
        k = tile.kind
        spec = TILE_SPECS[k]
        reward = spec.base_reward * self.config.reward_multiplier
        hm = self.config.hazard_multiplier

        if k == TileKind.TRAP:
            dmg = 14.0 * hm
            self.player.damage(dmg)
            self.player.add_alert(6.0 * hm)
            reward -= 1.0 * hm
        elif k == TileKind.ENEMY:
            dmg = 16.0 * hm
            self.player.damage(dmg)
            self.player.add_alert(8.0 * hm)
        elif k == TileKind.CAMERA:
            cam = 12.0 * hm / max(0.5, self.player.stealth_rating)
            self.player.add_alert(cam)
            if self.mission.stealth_mode:
                reward -= 2.0
        elif k == TileKind.PENALTY:
            if self.mission.stealth_mode:
                reward -= 1.5
        elif k == TileKind.HEALING:
            self.player.heal(18.0)
            self.player.energy = min(MAX_ENERGY, self.player.energy + 10.0)
        elif k == TileKind.KEYCARD and not tile.pickup_consumed:
            self.player.inventory_keycard = True
            tile.pickup_consumed = True
            reward += 3.0
        elif k == TileKind.INTEL and not tile.pickup_consumed:
            self.player.inventory_intel = True
            tile.pickup_consumed = True
            reward += 8.0
        elif k == TileKind.LOCKED_DOOR:
            if self.player.inventory_keycard:
                tile.door_unlocked = True
                reward += 1.0
        elif k == TileKind.EXTRACTION:
            reward += 5.0
        elif k == TileKind.TELEPORT:
            reward += 0.5

        return reward

    def _maybe_teleport(self, row: int, col: int) -> tuple[int, int]:
        if self.grid[row][col].kind != TileKind.TELEPORT:
            return row, col
        partner = self._teleport_partner.get((row, col))
        if partner:
            return partner
        return row, col

    def step(self, action: Action) -> StepResult:
        """Advance one tick: movement, tile effect, discovery, and terminal checks."""
        self.last_action = action
        nr, nc, move_r = self._attempt_move(action)
        self.player.row, self.player.col = nr, nc
        nr, nc = self._maybe_teleport(nr, nc)
        self.player.row, self.player.col = nr, nc

        tile = self.grid[nr][nc]
        tile.visit_count += 1
        self._reveal_around_player()

        reward = move_r + self._apply_tile_effect(tile)
        tile.last_step_reward = reward
        tile.cumulative_reward += reward

        self.player.score += reward
        self.episode_reward += reward
        self.last_reward = reward

        at_extraction = tile.kind == TileKind.EXTRACTION
        success = self.mission.is_success(self.player, at_extraction)
        done = False
        fail_reason = self.mission.failure_reason(self.player)
        if self.player.health <= 0:
            done = True
            success = False
        elif fail_reason:
            done = True
            success = False
        elif success and at_extraction:
            done = True

        info = {
            "row": nr,
            "col": nc,
            "terminal": done,
        }
        return StepResult(reward=reward, done=done, success=success, info=info)

    def apply_moving_enemy_contact(self, enemy_positions: set[tuple[int, int]]) -> float:
        """Extra penalty + damage if a patrolling enemy shares the player's cell."""
        pr, pc = self.player.row, self.player.col
        if (pr, pc) not in enemy_positions:
            return 0.0
        hm = self.config.hazard_multiplier
        dmg = 18.0 * hm
        self.player.damage(dmg)
        self.player.add_alert(10.0 * hm)
        extra = -4.0 * hm
        self.player.score += extra
        self.episode_reward += extra
        self.last_reward += extra
        tile = self.grid[pr][pc]
        tile.last_step_reward += extra
        tile.cumulative_reward += extra
        return extra

    def state_key(self) -> tuple:
        """
        Compact tabular state: position plus inventory and discretized vitals.
        Coarse enough for Q-learning on mid-size grids while staying interpretable.
        """
        p = self.player
        return (
            p.row,
            p.col,
            int(p.inventory_intel),
            int(p.inventory_keycard),
            int(min(3, p.health // 25)),
            int(min(3, p.energy // 25)),
            int(min(4, p.alert_level // 20)),
        )

    def n_actions(self) -> int:
        return NUM_ACTIONS
