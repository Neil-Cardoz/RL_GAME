"""
Menus, side panels, and end-game overlays for mode selection and RL diagnostics.
"""

from __future__ import annotations

import pygame

from game.config import Difficulty, GameConfig, GameMode
from game.constants import Action, COLOR_PANEL, COLOR_TEXT, NUM_ACTIONS
from game.game_state import GameSession
from rl.base_agent import BaseAgent


class UIPanel:
    """Right-hand column with stats, mission progress, and Q readouts."""

    def __init__(self, rect: pygame.Rect) -> None:
        self.rect = rect
        self.font = pygame.font.SysFont("segoeui", 16)
        self.title = pygame.font.SysFont("segoeui", 18, bold=True)

    def draw(self, surface: pygame.Surface, session: GameSession, agent: BaseAgent | None) -> None:
        pygame.draw.rect(surface, COLOR_PANEL, self.rect)
        pygame.draw.line(surface, (60, 70, 90), self.rect.topleft, self.rect.bottomleft, 2)

        env = session.env
        p = env.player
        x = self.rect.x + 12
        y = self.rect.y + 12
        lines = [
            "SECRET AGENT RL",
            f"Mode: {session.mode.value}",
            f"Difficulty: {session.config.difficulty.value}",
            f"Algorithm: {session.config.rl_algorithm}",
            "",
            f"Health: {p.health:.0f}",
            f"Energy: {p.energy:.0f}",
            f"Score: {p.score:.1f}",
            f"Alert: {p.alert_level:.0f}",
            f"Intel: {'yes' if p.inventory_intel else 'no'}",
            f"Keycard: {'yes' if p.inventory_keycard else 'no'}",
            "",
            f"Last reward: {env.last_reward:+.2f}",
            f"Episode return: {env.episode_reward:+.2f}",
            f"Episodes / wins: {session.total_episodes} / {session.wins}",
        ]
        for line in lines:
            surf = self.font.render(line, True, COLOR_TEXT)
            surface.blit(surf, (x, y))
            y += 22

        y += 6
        st = env.state_key()
        t = self.title.render("State key", True, COLOR_TEXT)
        surface.blit(t, (x, y))
        y += 24
        sk = self.font.render(str(st), True, COLOR_TEXT)
        surface.blit(sk, (x, y))
        y += 26

        if env.last_action is not None:
            surface.blit(
                self.font.render(f"Last action: {Action(env.last_action).name}", True, COLOR_TEXT),
                (x, y),
            )
            y += 22

        if agent is not None:
            qv = agent.q_values(st)
            surface.blit(self.title.render("Q(s,·)", True, COLOR_TEXT), (x, y))
            y += 24
            for a in range(NUM_ACTIONS):
                label = f"  {Action(a).name}: {qv[a]:+.2f}"
                surface.blit(self.font.render(label, True, COLOR_TEXT), (x, y))
                y += 20
            best = agent.best_action(st)
            y += 6
            surface.blit(
                self.font.render(f"Greedy: {Action(best).name}", True, (120, 255, 180)),
                (x, y),
            )
            y += 22
            stats = agent.snapshot_stats()
            for k, v in stats.items():
                surface.blit(self.font.render(f"{k}: {v}", True, COLOR_TEXT), (x, y))
                y += 18


class MenuScreen:
    """Boot flow: pick difficulty, map size, seed, algorithm, and starting mode."""

    def __init__(self, surface: pygame.Surface) -> None:
        self.surface = surface
        self.font = pygame.font.SysFont("segoeui", 20)
        self.small = pygame.font.SysFont("segoeui", 16)
        self.options = [
            "difficulty: recruit / agent / black_ops",
            "map: small (12) / medium (14) / large (18)",
            "seed: +/- to change",
            "algorithm: Q-learning / SARSA",
            "stealth mission: toggle (S)",
            "start: ENTER — manual | T train | A autoplay | P play AI | M suggest",
        ]

    def draw(self, cfg: GameConfig) -> None:
        self.surface.fill((14, 18, 24))
        title = self.font.render("Secret Agent RL — Main Menu", True, COLOR_TEXT)
        self.surface.blit(title, (40, 40))
        y = 90
        for line in self.options:
            self.surface.blit(self.small.render(line, True, COLOR_TEXT), (40, y))
            y += 26
        summary = (
            f"Current: {cfg.difficulty.value} | {cfg.rows}x{cfg.cols} | seed={cfg.seed} | "
            f"{cfg.rl_algorithm} | stealth={cfg.stealth_mission}"
        )
        self.surface.blit(self.small.render(summary, True, (180, 200, 220)), (40, y + 10))


class EndScreen:
    """Win / loss overlay with quick restart instructions."""

    def __init__(self, surface: pygame.Surface) -> None:
        self.surface = surface
        self.font = pygame.font.SysFont("segoeui", 28, bold=True)
        self.sub = pygame.font.SysFont("segoeui", 18)

    def draw(self, message: str, sub: str) -> None:
        overlay = pygame.Surface(self.surface.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        self.surface.blit(overlay, (0, 0))
        t = self.font.render(message, True, (240, 240, 250))
        r = t.get_rect(center=(self.surface.get_width() // 2, self.surface.get_height() // 2 - 20))
        self.surface.blit(t, r)
        s = self.sub.render(sub, True, (200, 210, 230))
        sr = s.get_rect(center=(self.surface.get_width() // 2, self.surface.get_height() // 2 + 20))
        self.surface.blit(s, sr)
