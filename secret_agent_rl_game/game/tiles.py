"""
Tile definitions: visual identity, default rewards, and gameplay behavior notes.
Each cell on the grid owns a Tile instance; effects are applied by the environment.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from game.constants import TileKind


@dataclass
class TileSpec:
    """Static metadata for a tile kind (name, default reward, flavor text)."""

    kind: TileKind
    name: str
    base_reward: float
    description: str
    blocks_movement: bool = False
    is_pickup: bool = False


# Default reward / penalty magnitudes per kind (scaled by GameConfig in environment)
TILE_SPECS: dict[TileKind, TileSpec] = {
    TileKind.EMPTY: TileSpec(
        TileKind.EMPTY,
        "Corridor",
        -0.05,
        "Quiet passage. Small movement cost to encourage efficiency.",
    ),
    TileKind.WALL: TileSpec(
        TileKind.WALL,
        "Wall",
        -0.2,
        "Blocked. Attempting to walk into a wall wastes a turn.",
        blocks_movement=True,
    ),
    TileKind.REWARD: TileSpec(
        TileKind.REWARD,
        "Supply Cache",
        4.0,
        "Bonus intel or gear cached by a friendly contact.",
    ),
    TileKind.PENALTY: TileSpec(
        TileKind.PENALTY,
        "Noise / Exposure",
        -3.0,
        "You make noise or leave a trace; penalties stack in stealth mode.",
    ),
    TileKind.TRAP: TileSpec(
        TileKind.TRAP,
        "Trap",
        -2.0,
        "Spring trap: damages the agent and raises alert if cameras are nearby.",
    ),
    TileKind.ENEMY: TileSpec(
        TileKind.ENEMY,
        "Guard Post",
        -2.5,
        "Hostile presence: contact hurts and may increase alert.",
    ),
    TileKind.CAMERA: TileSpec(
        TileKind.CAMERA,
        "Surveillance",
        -1.0,
        "Camera sweep: raises global alert level when discovered or revisited.",
    ),
    TileKind.LOCKED_DOOR: TileSpec(
        TileKind.LOCKED_DOOR,
        "Locked Door",
        -0.1,
        "Requires a keycard in inventory to pass.",
    ),
    TileKind.KEYCARD: TileSpec(
        TileKind.KEYCARD,
        "Keycard",
        2.0,
        "Security keycard. Pick it up to open locked doors.",
        is_pickup=True,
    ),
    TileKind.HEALING: TileSpec(
        TileKind.HEALING,
        "Med Station",
        1.0,
        "Restores health and a bit of stamina.",
    ),
    TileKind.EXTRACTION: TileSpec(
        TileKind.EXTRACTION,
        "Extraction",
        10.0,
        "Helicopter roof / exfil point. Mission completes if objectives are met.",
    ),
    TileKind.INTEL: TileSpec(
        TileKind.INTEL,
        "Classified Intel",
        6.0,
        "Documents or drives required for mission success.",
        is_pickup=True,
    ),
    TileKind.TELEPORT: TileSpec(
        TileKind.TELEPORT,
        "Service Tunnel",
        0.5,
        "Maintenance tunnel: instantly moves you to its paired exit.",
    ),
}


@dataclass
class Tile:
    """Mutable per-cell state: discovery, visits, and displayed reward history."""

    kind: TileKind
    discovered: bool = False
    visit_count: int = 0
    # Reward shown on tile: last step reward received when entering this cell
    last_step_reward: float = 0.0
    # Running sum of rewards gained from interactions on this cell (educational)
    cumulative_reward: float = 0.0
    # Teleport partner id (assigned by map generator for TELEPORT tiles)
    teleport_id: int = 0
    # Door unlock state (LOCKED_DOOR becomes passable after key pickup)
    door_unlocked: bool = False
    # Pickups removed after collection
    pickup_consumed: bool = False

    @property
    def spec(self) -> TileSpec:
        return TILE_SPECS[self.kind]

    @property
    def display_name(self) -> str:
        return self.spec.name

    def base_reward_value(self) -> float:
        """Intrinsic tile value used for labeling and RL shaping."""
        return float(TILE_SPECS[self.kind].base_reward)
