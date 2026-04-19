"""
Pygame drawing: grid, fog-of-war, numeric rewards on tiles, and HUD chrome.
"""

from __future__ import annotations

import pygame

from game.config import GameMode
from game.constants import (
    ACTION_DELTAS,
    COLOR_BG,
    COLOR_FOG,
    COLOR_GRID_LINE,
    COLOR_MUTED,
    COLOR_PLAYER,
    COLOR_TEXT,
    TILE_COLORS,
    TileKind,
)
from game.environment import Environment
from game.game_state import GameSession


def _tile_label(kind: TileKind) -> str:
    short = {
        TileKind.EMPTY: "·",
        TileKind.WALL: "#",
        TileKind.REWARD: "+",
        TileKind.PENALTY: "!",
        TileKind.TRAP: "X",
        TileKind.ENEMY: "E",
        TileKind.CAMERA: "C",
        TileKind.LOCKED_DOOR: "D",
        TileKind.KEYCARD: "K",
        TileKind.HEALING: "H",
        TileKind.EXTRACTION: "EX",
        TileKind.INTEL: "I",
        TileKind.TELEPORT: "T",
    }
    return short.get(kind, "?")


class GameRenderer:
    """Renders the grid and ties into the session for overlay data."""

    def __init__(self, screen: pygame.Surface, cell_size: int, grid_margin: int) -> None:
        self.screen = screen
        self.cell_size = cell_size
        self.margin = grid_margin
        self.font = pygame.font.SysFont("consolas", max(12, cell_size // 4))
        self.small = pygame.font.SysFont("consolas", max(10, cell_size // 5))

    def draw_grid(self, session: GameSession) -> pygame.Rect:
        """Draw the fogged map; returns the rectangle covering the grid area."""
        env = session.env
        top_left = (self.margin, self.margin)
        width = env.cols * self.cell_size
        height = env.rows * self.cell_size
        grid_rect = pygame.Rect(top_left[0], top_left[1], width, height)
        pygame.draw.rect(self.screen, COLOR_BG, grid_rect)

        for r in range(env.rows):
            for c in range(env.cols):
                x = self.margin + c * self.cell_size
                y = self.margin + r * self.cell_size
                rect = pygame.Rect(x, y, self.cell_size, self.cell_size)
                tile = env.grid[r][c]
                if not tile.discovered:
                    pygame.draw.rect(self.screen, COLOR_FOG, rect)
                else:
                    color = TILE_COLORS.get(tile.kind, (50, 50, 60))
                    pygame.draw.rect(self.screen, color, rect)
                    # Reward number (last step reward on this tile)
                    rw = tile.last_step_reward
                    t1 = self.font.render(f"{rw:+.1f}", True, COLOR_TEXT)
                    self.screen.blit(t1, (x + 2, y + 2))
                    sym = _tile_label(tile.kind)
                    t2 = self.small.render(sym, True, COLOR_MUTED)
                    self.screen.blit(t2, (x + 2, y + self.cell_size // 2))
                    vc = tile.visit_count
                    t3 = self.small.render(f"v{vc}", True, COLOR_MUTED)
                    self.screen.blit(t3, (x + self.cell_size - 22, y + self.cell_size - 14))

                pygame.draw.rect(self.screen, COLOR_GRID_LINE, rect, 1)

        pr, pc = env.player.row, env.player.col
        px = self.margin + pc * self.cell_size + self.cell_size // 4
        py = self.margin + pr * self.cell_size + self.cell_size // 4
        pygame.draw.circle(
            self.screen,
            COLOR_PLAYER,
            (px + self.cell_size // 4, py + self.cell_size // 4),
            self.cell_size // 5,
        )
        return grid_rect

    def draw_suggestion_arrow(self, session: GameSession, grid_rect: pygame.Rect) -> None:
        """Optional arrow hint for suggested action."""
        if session.suggestion_action is None or session.mode != GameMode.MANUAL_SUGGEST:
            return
        dr, dc = ACTION_DELTAS[session.suggestion_action]
        pr, pc = session.env.player.row, session.env.player.col
        cx = grid_rect.x + pc * self.cell_size + self.cell_size // 2
        cy = grid_rect.y + pr * self.cell_size + self.cell_size // 2
        tip = (cx + dc * (self.cell_size // 2 - 4), cy + dr * (self.cell_size // 2 - 4))
        pygame.draw.line(self.screen, (255, 220, 80), (cx, cy), tip, 3)
