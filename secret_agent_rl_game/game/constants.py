"""
Shared constants: tile kinds, actions, colors, and UI sizing.
Centralizing magic numbers keeps tuning and RL state hashing predictable.
"""

from __future__ import annotations

from enum import IntEnum, auto


class TileKind(IntEnum):
    """All supported terrain / hazard / objective tile categories."""

    EMPTY = 0
    WALL = auto()
    REWARD = auto()
    PENALTY = auto()
    TRAP = auto()
    ENEMY = auto()
    CAMERA = auto()
    LOCKED_DOOR = auto()
    KEYCARD = auto()
    HEALING = auto()
    EXTRACTION = auto()
    INTEL = auto()
    TELEPORT = auto()


class Action(IntEnum):
    """Discrete movement actions used by the player and RL agents."""

    UP = 0
    RIGHT = 1
    DOWN = 2
    LEFT = 3


# Direction deltas (row, col) matching Action order
ACTION_DELTAS: tuple[tuple[int, int], ...] = (
    (-1, 0),
    (0, 1),
    (1, 0),
    (0, -1),
)

NUM_ACTIONS = len(ACTION_DELTAS)

# Secret-agent dark theme (R, G, B)
COLOR_BG = (18, 22, 28)
COLOR_PANEL = (28, 34, 44)
COLOR_GRID_LINE = (45, 55, 70)
COLOR_TEXT = (220, 228, 240)
COLOR_MUTED = (140, 150, 170)
COLOR_PLAYER = (80, 200, 255)
COLOR_FOG = (12, 14, 18)

# Tile category colors (discovered cells)
TILE_COLORS: dict[TileKind, tuple[int, int, int]] = {
    TileKind.EMPTY: (40, 48, 58),
    TileKind.WALL: (25, 28, 35),
    TileKind.REWARD: (50, 180, 120),
    TileKind.PENALTY: (200, 90, 90),
    TileKind.TRAP: (200, 60, 60),
    TileKind.ENEMY: (220, 120, 60),
    TileKind.CAMERA: (180, 180, 80),
    TileKind.LOCKED_DOOR: (120, 90, 200),
    TileKind.KEYCARD: (220, 200, 80),
    TileKind.HEALING: (80, 200, 140),
    TileKind.EXTRACTION: (100, 160, 255),
    TileKind.INTEL: (255, 200, 120),
    TileKind.TELEPORT: (160, 100, 255),
}

# Window defaults (overridden by GameConfig)
DEFAULT_CELL_SIZE = 44
DEFAULT_GRID_MARGIN = 8
DEFAULT_SIDEBAR_WIDTH = 320
DEFAULT_FPS_CAP = 60

# Player / mission caps
MAX_HEALTH = 100
MAX_ENERGY = 100
MAX_ALERT = 100

# RL bookkeeping
UNKNOWN_TILE_TOKEN = -1
