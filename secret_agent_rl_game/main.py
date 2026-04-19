"""
Entry point: pygame window, menu, mode switching, and the main simulation loop.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pygame

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from game.config import Difficulty, GameConfig, GameMode
from game.constants import DEFAULT_FPS_CAP, DEFAULT_GRID_MARGIN, DEFAULT_SIDEBAR_WIDTH, Action
from game.game_state import GameSession
from game.renderer import GameRenderer
from game.ui import EndScreen, MenuScreen, UIPanel
from rl.q_learning import QLearningAgent
from rl.sarsa import SarsaAgent


def build_agent(cfg: GameConfig):
    """Factory wiring algorithm name to concrete tabular agents."""
    n_actions = 4
    seed = cfg.seed if cfg.seed is not None else 0
    if cfg.rl_algorithm == "sarsa":
        return SarsaAgent(n_actions, seed=seed + 11)
    return QLearningAgent(n_actions, seed=seed + 7)


def main() -> None:
    pygame.init()
    pygame.display.set_caption("Secret Agent RL — Grid Infiltration")

    cfg = GameConfig()
    menu = True
    clock = pygame.time.Clock()

    cell = cfg.cell_size
    margin = DEFAULT_GRID_MARGIN
    grid_w = cfg.cols * cell + 2 * margin
    grid_h = cfg.rows * cell + 2 * margin
    screen_w = grid_w + DEFAULT_SIDEBAR_WIDTH
    screen_h = max(grid_h, 620)

    screen = pygame.display.set_mode((screen_w, screen_h))
    menu_ui = MenuScreen(screen)
    end_ui = EndScreen(screen)
    panel_rect = pygame.Rect(grid_w, 0, DEFAULT_SIDEBAR_WIDTH, screen_h)
    panel = UIPanel(panel_rect)
    renderer = GameRenderer(screen, cell, margin)

    session: GameSession | None = None
    agent = None
    end_message: str | None = None
    train_timer = 0
    ai_move_timer = 0

    running = True
    while running:
        dt = clock.tick(DEFAULT_FPS_CAP)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if menu:
                    _handle_menu_keys(event.key, cfg)
                    if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        menu = False
                        session = GameSession(config=cfg)
                        agent = build_agent(cfg)
                        session.agent = agent
                        session.mode = GameMode.MANUAL
                        session.new_mission()
                    continue

                assert session is not None
                if end_message:
                    if event.key == pygame.K_r:
                        end_message = None
                        session.new_mission()
                    elif event.key == pygame.K_ESCAPE:
                        menu = True
                        end_message = None
                    continue

                _handle_mode_keys(event.key, session, cfg)
                if event.key == pygame.K_r:
                    session.new_mission()
                    end_message = None
                elif event.key == pygame.K_ESCAPE:
                    menu = True

                if session.mode in (GameMode.MANUAL, GameMode.MANUAL_SUGGEST) and not end_message:
                    act = _key_to_action(event.key)
                    if act is not None:
                        end_message = _run_step(session, act)

        if not menu and session is not None and agent is not None and not end_message:
            if session.mode in (GameMode.AUTOPILOT, GameMode.PLAY_AI):
                ai_move_timer += dt
                if ai_move_timer >= 180:
                    ai_move_timer = 0
                    explore = session.mode == GameMode.AUTOPILOT
                    a = Action(
                        agent.select_action(session.env.state_key(), training=explore)
                    )
                    end_message = _run_step(session, a)

            if session.mode == GameMode.TRAIN:
                train_timer += dt
                if train_timer > 400:
                    train_timer = 0
                    session.training_tick()

        screen.fill((12, 14, 18))
        if menu:
            menu_ui.draw(cfg)
        elif session is not None:
            grid_r = renderer.draw_grid(session)
            panel.draw(screen, session, agent)
            renderer.draw_suggestion_arrow(session, grid_r)
            if end_message:
                sub = "R — new mission   ESC — menu"
                end_ui.draw(end_message, sub)

        pygame.display.flip()

    pygame.quit()


def _run_step(session: GameSession, action: Action) -> str | None:
    """Advance one turn and translate terminal outcomes into overlay text."""
    result = session.step_with_agent(action)
    if not result.done:
        return None
    if result.success:
        return "Extraction confirmed — mission success"
    p = session.env.player
    if p.health <= 0:
        return "Mission failed — vitals critical"
    fr = session.env.mission.failure_reason(p)
    if fr:
        return fr
    return "Mission failed — objectives incomplete"


def _handle_menu_keys(key: int, cfg: GameConfig) -> None:
    if key == pygame.K_1:
        cfg.difficulty = Difficulty.RECRUIT
        cfg.apply_difficulty()
    elif key == pygame.K_2:
        cfg.difficulty = Difficulty.AGENT
        cfg.apply_difficulty()
    elif key == pygame.K_3:
        cfg.difficulty = Difficulty.BLACK_OPS
        cfg.apply_difficulty()
    elif key == pygame.K_F1:
        cfg.rows, cfg.cols = 12, 12
    elif key == pygame.K_F2:
        cfg.rows, cfg.cols = 14, 14
    elif key == pygame.K_F3:
        cfg.rows, cfg.cols = 18, 18
    elif key == pygame.K_LEFTBRACKET:
        cfg.seed = (cfg.seed or 0) - 1
    elif key == pygame.K_RIGHTBRACKET:
        cfg.seed = (cfg.seed or 0) + 1
    elif key == pygame.K_q:
        cfg.rl_algorithm = "q_learning"
    elif key == pygame.K_w:
        cfg.rl_algorithm = "sarsa"
    elif key == pygame.K_s:
        cfg.stealth_mission = not cfg.stealth_mission


def _handle_mode_keys(key: int, session: GameSession, cfg: GameConfig) -> None:
    if key == pygame.K_t:
        session.mode = GameMode.TRAIN
    elif key == pygame.K_a:
        session.mode = GameMode.AUTOPILOT
    elif key == pygame.K_p:
        session.mode = GameMode.PLAY_AI
    elif key == pygame.K_m:
        session.mode = GameMode.MANUAL_SUGGEST
    elif key == pygame.K_n:
        session.mode = GameMode.MANUAL


def _key_to_action(key: int) -> Action | None:
    if key in (pygame.K_UP, pygame.K_w):
        return Action.UP
    if key in (pygame.K_RIGHT, pygame.K_d):
        return Action.RIGHT
    if key in (pygame.K_DOWN, pygame.K_s):
        return Action.DOWN
    if key in (pygame.K_LEFT, pygame.K_a):
        return Action.LEFT
    return None


if __name__ == "__main__":
    main()
