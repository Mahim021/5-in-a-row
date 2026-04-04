"""
minimax_agent.py
----------------
Minimax AI with Alpha-Beta pruning for Five in a Row.

This agent performs depth-limited adversarial search:
- Maximising levels represent this AI's moves.
- Minimising levels represent the opponent's moves.
- Alpha-Beta pruning removes branches that cannot affect the final decision.

The leaf node evaluation is delegated to ai.heuristics.evaluate_board().
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Optional, Tuple

from core.board import Board
from core.constants import PLAYER_ONE, PLAYER_TWO
from ai.heuristics import evaluate_board, is_terminal_node


@dataclass
class SearchStats:
    """Tracks search diagnostics for optional logging/debugging."""
    nodes_visited: int = 0
    prunes: int = 0


class MinimaxAgent:
    """
    Minimax-based AI player.

    Parameters
    ----------
    player_token : int
        The board token this agent controls (PLAYER_ONE or PLAYER_TWO).
    depth : int
        Maximum minimax depth (ply count).
    name : str
        Display name used in UI and logs.
    """

    def __init__(self, player_token: int, depth: int = 4, name: str = "Minimax AI") -> None:
        if player_token not in (PLAYER_ONE, PLAYER_TWO):
            raise ValueError("player_token must be PLAYER_ONE or PLAYER_TWO")
        if depth < 1:
            raise ValueError("depth must be >= 1")

        self.player_token = player_token
        self.opponent_token = PLAYER_TWO if player_token == PLAYER_ONE else PLAYER_ONE
        self.depth = depth
        self.name = name

        self.stats = SearchStats()

    # -----------------------------------------------------------------------
    # Public API
    # -----------------------------------------------------------------------

    def choose_move(self, board: Board) -> int:
        """
        Choose the best column using Minimax + Alpha-Beta pruning.

        Returns
        -------
        int
            Column index where this AI wants to drop the next piece.
        """
        valid_moves = board.get_valid_columns()
        if not valid_moves:
            raise RuntimeError("No valid moves available for MinimaxAgent")

        self.stats = SearchStats()

        # Fallback: choose random valid move in case all branches are equal.
        best_col = random.choice(valid_moves)
        best_score = -math.inf

        # Move ordering: center-first often improves pruning effectiveness.
        ordered_moves = self._order_moves_center_first(valid_moves, board_width=board.grid.shape[1])

        alpha = -math.inf
        beta = math.inf

        for col in ordered_moves:
            child = board.copy()
            child.drop_piece(col, self.player_token)

            score = self._minimax(
                board=child,
                depth=self.depth - 1,
                alpha=alpha,
                beta=beta,
                maximizing=False,
            )

            if score > best_score:
                best_score = score
                best_col = col

            alpha = max(alpha, best_score)

        return best_col

    # -----------------------------------------------------------------------
    # Core Minimax
    # -----------------------------------------------------------------------

    def _minimax(
        self,
        board: Board,
        depth: int,
        alpha: float,
        beta: float,
        maximizing: bool,
    ) -> float:
        """
        Recursive minimax search with alpha-beta pruning.

        Terminal criteria:
        - depth == 0
        - board is a win/loss/draw
        """
        self.stats.nodes_visited += 1

        winner = board.check_winner()
        terminal = winner is not None or board.is_full()

        # Hard terminal states should dominate heuristic values.
        if terminal:
            if winner == self.player_token:
                return 1_000_000 + depth  # quicker win is slightly better
            if winner == self.opponent_token:
                return -1_000_000 - depth  # slower loss is slightly better
            return 0  # draw

        if depth == 0 or is_terminal_node(board):
            return float(evaluate_board(board, self.player_token))

        valid_moves = board.get_valid_columns()
        ordered_moves = self._order_moves_center_first(valid_moves, board_width=board.grid.shape[1])

        if maximizing:
            value = -math.inf
            for col in ordered_moves:
                child = board.copy()
                child.drop_piece(col, self.player_token)

                value = max(
                    value,
                    self._minimax(
                        board=child,
                        depth=depth - 1,
                        alpha=alpha,
                        beta=beta,
                        maximizing=False,
                    ),
                )
                alpha = max(alpha, value)
                if alpha >= beta:
                    self.stats.prunes += 1
                    break
            return value

        # Minimizing opponent turn
        value = math.inf
        for col in ordered_moves:
            child = board.copy()
            child.drop_piece(col, self.opponent_token)

            value = min(
                value,
                self._minimax(
                    board=child,
                    depth=depth - 1,
                    alpha=alpha,
                    beta=beta,
                    maximizing=True,
                ),
            )
            beta = min(beta, value)
            if alpha >= beta:
                self.stats.prunes += 1
                break
        return value

    # -----------------------------------------------------------------------
    # Utilities
    # -----------------------------------------------------------------------

    @staticmethod
    def _order_moves_center_first(valid_moves: list[int], board_width: int) -> list[int]:
        """
        Return valid moves sorted by distance to the center column.

        This improves alpha-beta effectiveness because stronger moves are often
        explored earlier, increasing cutoffs.
        """
        center = board_width // 2
        return sorted(valid_moves, key=lambda c: abs(c - center))

    def update_depth(self, new_depth: int) -> None:
        """Allow runtime depth adjustment from main.py controls."""
        if new_depth < 1:
            raise ValueError("new_depth must be >= 1")
        self.depth = new_depth

    def last_search_summary(self) -> str:
        """Return compact stats about the most recent search."""
        return (
            f"{self.name}: depth={self.depth}, "
            f"nodes={self.stats.nodes_visited}, prunes={self.stats.prunes}"
        )
