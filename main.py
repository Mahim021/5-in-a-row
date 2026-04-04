"""
main.py
-------
Executable entry point for Five in a Row (AI vs AI).

Features
--------
- Minimax AI (Player 1) vs MCTS AI (Player 2)
- Smooth gravity-like drop animation
- Adjustable runtime parameters (depth, simulations, speed)
- Winner highlighting and console result output
- Reset option
"""

from __future__ import annotations

import argparse
import sys

import pygame

from ai.mcts_agent import MCTSAgent
from ai.minimax_agent import MinimaxAgent
from core.constants import (
    AI_MOVE_DELAY_MS,
    ANIMATION_SPEED,
    EMPTY,
    FPS,
    MCTS_SIMULATIONS,
    MINIMAX_DEPTH,
    PLAYER_ONE,
    PLAYER_TWO,
)
from core.game import Game, GameState
from ui.animations import animate_drop
from ui.renderer import Renderer, create_screen


def build_parser() -> argparse.ArgumentParser:
    """Create CLI parser so experiment parameters are easy to tweak."""
    parser = argparse.ArgumentParser(description="Five in a Row: Minimax vs MCTS")
    parser.add_argument("--minimax-depth", type=int, default=MINIMAX_DEPTH)
    parser.add_argument("--mcts-simulations", type=int, default=MCTS_SIMULATIONS)
    parser.add_argument("--animation-speed", type=int, default=ANIMATION_SPEED)
    parser.add_argument("--game-speed", type=float, default=1.0)
    return parser


def clamp_int(value: int, low: int, high: int) -> int:
    return max(low, min(value, high))


def clamp_float(value: float, low: float, high: float) -> float:
    return max(low, min(value, high))


def effective_speed_scale(ui_speed: float) -> float:
    """
    Convert UI speed to internal timing scale.

    The previous pacing felt ~2x too fast at 1x, so we calibrate by 0.5
    while preserving relative ratios between 0.25x / 0.5x / 0.75x / 1x.
    """
    return clamp_float(ui_speed * 0.5, 0.1, 5.0)


def get_status_text(game: Game, minimax: MinimaxAgent, mcts: MCTSAgent, game_speed: float) -> str:
    """Compose concise status text for the right side of the header."""
    if game.state == GameState.WIN:
        return game.result_summary()
    if game.state == GameState.DRAW:
        return game.result_summary()
    return f"{game.current_agent_name} is thinking..."


def print_controls() -> None:
    """Print keyboard controls for runtime parameter tuning."""
    print("Controls:")
    print("  R            Reset game")
    print("  ESC          Quit")
    print("  UP / DOWN    Minimax depth +/- 1")
    print("  RIGHT / LEFT MCTS simulations +/- 100")
    print("  PGUP / PGDN  Game speed +/- 0.25x")
    print("  + / -        Animation speed +/- 2")


def main() -> None:
    args = build_parser().parse_args()

    minimax_depth = max(1, args.minimax_depth)
    mcts_simulations = max(1, args.mcts_simulations)
    animation_speed = max(2, args.animation_speed)
    game_speed = clamp_float(args.game_speed, 0.25, 5.0)

    pygame.init()
    pygame.display.set_caption("Five in a Row - Minimax vs MCTS")

    screen = create_screen()
    clock = pygame.time.Clock()

    renderer = Renderer(screen)

    minimax_agent = MinimaxAgent(player_token=PLAYER_ONE, depth=minimax_depth, name="Minimax AI")
    mcts_agent = MCTSAgent(
        player_token=PLAYER_TWO,
        simulations=mcts_simulations,
        name="MCTS AI",
    )

    game = Game(agent_one=minimax_agent, agent_two=mcts_agent)

    print_controls()
    print("Game started: Minimax AI (Player 1) vs MCTS AI (Player 2)")

    announced_result = False
    winning_cells: list[tuple[int, int]] | None = None
    last_move: tuple[int, int] | None = None
    paused = False
    last_move_tick = 0

    running = True
    while running:
        # -----------------------------------------------------------------
        # Event handling
        # -----------------------------------------------------------------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.VIDEORESIZE:
                screen = create_screen(event.w, event.h)
                renderer = Renderer(screen)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                action = renderer.get_button_action(event.pos)
                if action == "reset":
                    game.reset()
                    winning_cells = None
                    last_move = None
                    paused = False
                    announced_result = False
                    last_move_tick = pygame.time.get_ticks()
                    print("Game reset.")
                elif action == "pause":
                    paused = not paused
                    print("Game paused." if paused else "Game resumed.")
                elif action == "quit":
                    running = False
                elif action and action.startswith("speed:"):
                    try:
                        selected = float(action.split(":", 1)[1])
                    except ValueError:
                        selected = game_speed
                    game_speed = clamp_float(selected, 0.25, 5.0)
                    print(f"Game speed set to {game_speed:.2f}x")
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                elif event.key == pygame.K_r:
                    game.reset()
                    winning_cells = None
                    last_move = None
                    paused = False
                    announced_result = False
                    last_move_tick = pygame.time.get_ticks()
                    print("Game reset.")

                elif event.key == pygame.K_p:
                    paused = not paused
                    print("Game paused." if paused else "Game resumed.")

                elif event.key == pygame.K_UP:
                    minimax_agent.update_depth(minimax_agent.depth + 1)
                    print(minimax_agent.last_search_summary())
                elif event.key == pygame.K_DOWN:
                    minimax_agent.update_depth(max(1, minimax_agent.depth - 1))
                    print(minimax_agent.last_search_summary())

                elif event.key == pygame.K_RIGHT:
                    mcts_agent.update_simulations(mcts_agent.simulations + 100)
                    print(mcts_agent.last_search_summary())
                elif event.key == pygame.K_LEFT:
                    mcts_agent.update_simulations(max(100, mcts_agent.simulations - 100))
                    print(mcts_agent.last_search_summary())

                elif event.key == pygame.K_PAGEUP:
                    game_speed = clamp_float(game_speed + 0.25, 0.25, 5.0)
                    print(f"Game speed: x{game_speed:.2f}")
                elif event.key == pygame.K_PAGEDOWN:
                    game_speed = clamp_float(game_speed - 0.25, 0.25, 5.0)
                    print(f"Game speed: x{game_speed:.2f}")

                elif event.key in (pygame.K_PLUS, pygame.K_EQUALS):
                    animation_speed = clamp_int(animation_speed + 2, 2, 80)
                    print(f"Animation speed: {animation_speed}")
                elif event.key == pygame.K_MINUS:
                    animation_speed = clamp_int(animation_speed - 2, 2, 80)
                    print(f"Animation speed: {animation_speed}")

        # -----------------------------------------------------------------
        # AI move step (blocked during animation)
        # -----------------------------------------------------------------
        if not game.is_over and not paused:
            current_tick = pygame.time.get_ticks()
            speed_scale = effective_speed_scale(game_speed)
            dynamic_delay = int(AI_MOVE_DELAY_MS / speed_scale)

            if current_tick - last_move_tick >= dynamic_delay:
                moving_player = game.current_player
                col, row = game.step()

                if col is not None and row is not None:
                    last_move = (row, col)
                    thinking_agent_name = (
                        minimax_agent.name if moving_player == PLAYER_ONE else mcts_agent.name
                    )
                    # Hide newly placed piece during animation by drawing a temporary
                    # board copy without that specific token, then overlaying fall.
                    temp_board = game.board.copy()
                    temp_board.grid[row, col] = EMPTY

                    def draw_animation_frame(animated_piece: tuple[int, int, float]) -> None:
                        renderer.draw_frame(
                            temp_board,
                            status_text="Animating drop...",
                            turn_name=game.current_agent_name,
                            depth=minimax_agent.depth,
                            sims=mcts_agent.simulations,
                            speed=game_speed,
                            thinking=True,
                            thinking_agent=thinking_agent_name,
                            paused=paused,
                            winning_cells=None,
                            animated_piece=animated_piece,
                            last_move=last_move,
                            hovered_col=col,
                        )

                    animate_drop(
                        clock=clock,
                        fps=FPS,
                        column=col,
                        player=moving_player,
                        draw_callback=draw_animation_frame,
                        animation_speed=max(2, int(animation_speed * speed_scale)),
                        start_y=renderer.drop_start_y(),
                        target_y=renderer.drop_target_y(row),
                    )

                    last_move_tick = pygame.time.get_ticks()

        # -----------------------------------------------------------------
        # Terminal state handling
        # -----------------------------------------------------------------
        if game.state == GameState.WIN and winning_cells is None:
            winning_cells = game.board.get_winning_cells()

        if game.is_over and not announced_result:
            print(game.result_summary())
            announced_result = True

        # -----------------------------------------------------------------
        # Normal rendering
        # -----------------------------------------------------------------
        status = "Game paused" if paused and not game.is_over else get_status_text(game, minimax_agent, mcts_agent, game_speed)
        renderer.draw_frame(
            game.board,
            status_text=status,
            turn_name=game.current_agent_name if not game.is_over else "Game Over",
            depth=minimax_agent.depth,
            sims=mcts_agent.simulations,
            speed=game_speed,
            thinking=(not game.is_over and not paused),
            thinking_agent=game.current_agent_name if not game.is_over else "",
            paused=paused,
            winning_cells=winning_cells,
            animated_piece=None,
            last_move=last_move,
            hovered_col=None,
        )

        clock.tick(FPS)

    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
