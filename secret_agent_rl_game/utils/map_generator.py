"""
Procedural maps: seeded layout, mission-critical placements, and hazard scatter.
The generator builds two regions split by a locked door to force key progression.
"""

from __future__ import annotations

from dataclasses import dataclass

from game.config import Difficulty, GameConfig
from game.constants import TileKind
from game.tiles import Tile
from utils.helpers import seeded_rng


@dataclass
class MapBlueprint:
    """Everything needed to construct an Environment."""

    grid: list[list[Tile]]
    start_row: int
    start_col: int
    teleport_pairs: list[tuple[tuple[int, int], tuple[int, int]]]
    enemy_spawn_cells: list[tuple[int, int]]


def _blank_grid(rows: int, cols: int) -> list[list[Tile]]:
    return [[Tile(TileKind.EMPTY) for _ in range(cols)] for _ in range(rows)]


def _carve_border_walls(grid: list[list[Tile]]) -> None:
    rows, cols = len(grid), len(grid[0])
    for r in range(rows):
        for c in range(cols):
            if r == 0 or c == 0 or r == rows - 1 or c == cols - 1:
                grid[r][c] = Tile(TileKind.WALL)


def _scatter_hazards(
    grid: list[list[Tile]],
    rng,
    difficulty: Difficulty,
    hazard_multiplier: float,
) -> None:
    rows, cols = len(grid), len(grid[0])
    extra = 2 if difficulty == Difficulty.RECRUIT else 4 if difficulty == Difficulty.AGENT else 7
    budget = int(extra * hazard_multiplier)
    for _ in range(budget):
        r, c = rng.randrange(1, rows - 1), rng.randrange(1, cols - 1)
        t = grid[r][c]
        if t.kind != TileKind.EMPTY:
            continue
        roll = rng.random()
        if roll < 0.22:
            t.kind = TileKind.TRAP
        elif roll < 0.38:
            t.kind = TileKind.PENALTY
        elif roll < 0.52:
            t.kind = TileKind.CAMERA
        elif roll < 0.64:
            t.kind = TileKind.REWARD
        elif roll < 0.74:
            t.kind = TileKind.ENEMY
        elif roll < 0.82:
            t.kind = TileKind.HEALING
        else:
            t.kind = TileKind.EMPTY


def _add_random_walls(grid: list[list[Tile]], rng, density: float = 0.08) -> None:
    """Light clutter; keeps corridors readable while adding cover."""
    rows, cols = len(grid), len(grid[0])
    for r in range(1, rows - 1):
        for c in range(1, cols - 1):
            if grid[r][c].kind != TileKind.EMPTY:
                continue
            if rng.random() < density:
                grid[r][c] = Tile(TileKind.WALL)


def generate_map(config: GameConfig) -> MapBlueprint:
    """
    Build a split facility: intel + key in west wing, extraction in east wing.
    A locked door sits on the dividing column (single choke point).
    """
    rng = seeded_rng(config.seed)
    rows, cols = config.rows, config.cols
    grid = _blank_grid(rows, cols)
    _carve_border_walls(grid)

    door_col = max(2, cols // 2)
    for r in range(rows):
        if r in (0, rows - 1):
            continue
        if r == rows // 2:
            grid[r][door_col] = Tile(TileKind.LOCKED_DOOR)
        else:
            grid[r][door_col] = Tile(TileKind.WALL)

    grid[rows // 2][door_col - 1] = Tile(TileKind.EMPTY)
    grid[rows // 2][door_col + 1] = Tile(TileKind.EMPTY)

    start_row, start_col = rows // 2, max(1, door_col - 4)
    grid[start_row][start_col] = Tile(TileKind.EMPTY)

    ext_row, ext_col = rows // 2, min(cols - 2, door_col + 4)
    grid[ext_row][ext_col] = Tile(TileKind.EXTRACTION)

    intel_r, intel_c = rows // 2 - 2, door_col - 3
    key_r, key_c = rows // 2 + 2, door_col - 3
    intel_r = max(1, min(rows - 2, intel_r))
    key_r = max(1, min(rows - 2, key_r))
    grid[intel_r][intel_c] = Tile(TileKind.INTEL)
    grid[key_r][key_c] = Tile(TileKind.KEYCARD)

    _add_random_walls(grid, rng, density=0.06 if config.difficulty == Difficulty.RECRUIT else 0.09)
    _scatter_hazards(grid, rng, config.difficulty, config.hazard_multiplier)

    grid[start_row][start_col] = Tile(TileKind.EMPTY)
    grid[ext_row][ext_col] = Tile(TileKind.EXTRACTION)
    grid[intel_r][intel_c].kind = TileKind.INTEL
    grid[key_r][key_c].kind = TileKind.KEYCARD
    grid[rows // 2][door_col].kind = TileKind.LOCKED_DOOR

    teleport_pairs: list[tuple[tuple[int, int], tuple[int, int]]] = []
    west_tp = (max(2, rows // 4), max(1, door_col - 5))
    east_tp = (min(rows - 3, rows - rows // 4), min(cols - 2, door_col + 5))
    tid = 1
    a = grid[west_tp[0]][west_tp[1]]
    b = grid[east_tp[0]][east_tp[1]]
    if a.kind == TileKind.EMPTY and b.kind == TileKind.EMPTY:
        a.kind = TileKind.TELEPORT
        b.kind = TileKind.TELEPORT
        a.teleport_id = tid
        b.teleport_id = tid
        teleport_pairs.append((west_tp, east_tp))

    enemy_spawn_cells: list[tuple[int, int]] = []
    if config.moving_enemies:
        for _ in range(3):
            er = rng.randrange(1, rows - 1)
            ec = rng.randrange(door_col + 1, cols - 1)
            if grid[er][ec].kind == TileKind.EMPTY:
                enemy_spawn_cells.append((er, ec))

    return MapBlueprint(
        grid=grid,
        start_row=start_row,
        start_col=start_col,
        teleport_pairs=teleport_pairs,
        enemy_spawn_cells=enemy_spawn_cells,
    )
