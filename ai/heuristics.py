"""
heuristics.py
-------------
Static board evaluation functions used by the Minimax agent.

The evaluator scores a board position from the perspective of a given player.
A high positive score means the position is favourable for *player*;
a high negative score means it is favourable for the opponent.

Scoring philosophy
------------------
1. **Sequence scoring** – sliding windows of length CONNECT_N are examined
   across every row, column and diagonal.  A window earns points based on how
   many of the current player's pieces it contains and how "open" it is
   (i.e. how many empty cells remain in it).

2. **Center bonus** – pieces closer to the centre columns/rows give the player
   more directions to extend, so they earn a small positional bonus.

3. **Threat detection** – opponent sequences are scored negatively so the
   agent is naturally motivated to block them.
"""

from __future__ import annotations

import numpy as np
from typing import List

from core.board import Board
from core.constants import (
    ROWS, COLS, CONNECT_N,
    EMPTY, PLAYER_ONE, PLAYER_TWO,
    SCORE_FIVE, SCORE_FOUR, SCORE_THREE, SCORE_TWO, SCORE_CENTER,
)


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

def evaluate_board(board: Board, player: int) -> int:
    """
    Return a scalar heuristic score for *board* from *player*'s perspective.

    Higher is better for *player*.  The function is called at leaf nodes of
    the Minimax search tree.

    Parameters
    ----------
    board  : Board   – current game state
    player : int     – the maximising player (PLAYER_ONE or PLAYER_TWO)
    """
    opponent = _opponent(player)
    score = 0

    # ── 1. Positional (centre) bonus ────────────────────────────────────────
    score += _center_bonus(board, player)

    # ── 2. Window-based sequence scoring ────────────────────────────────────
    # Horizontal windows
    for row in range(ROWS):
        for col in range(COLS - CONNECT_N + 1):
            window = board.grid[row, col: col + CONNECT_N].tolist()
            score += _score_window(window, player, opponent)

    # Vertical windows
    for col in range(COLS):
        for row in range(ROWS - CONNECT_N + 1):
            window = board.grid[row: row + CONNECT_N, col].tolist()
            score += _score_window(window, player, opponent)

    # Diagonal ↘ windows
    for row in range(ROWS - CONNECT_N + 1):
        for col in range(COLS - CONNECT_N + 1):
            window = [board.grid[row + i, col + i] for i in range(CONNECT_N)]
            score += _score_window(window, player, opponent)

    # Diagonal ↙ windows
    for row in range(CONNECT_N - 1, ROWS):
        for col in range(COLS - CONNECT_N + 1):
            window = [board.grid[row - i, col + i] for i in range(CONNECT_N)]
            score += _score_window(window, player, opponent)

    return score


# ---------------------------------------------------------------------------
# Window scoring
# ---------------------------------------------------------------------------

def _score_window(window: List[int], player: int, opponent: int) -> int:
    """
    Score a single window of CONNECT_N cells.

    Rules
    -----
    - A window that contains *both* player and opponent pieces is "blocked"
      and scores 0 (neither side can win through it).
    - Otherwise the score depends on how many player / opponent pieces are
      present.  Opponent sequences are scored negatively to encourage blocking.
    """
    player_count   = window.count(player)
    opponent_count = window.count(opponent)
    empty_count    = window.count(EMPTY)

    # Window is contested – no value
    if player_count > 0 and opponent_count > 0:
        return 0

    score = 0

    # ── Player sequences ────────────────────────────────────────────────────
    if player_count == CONNECT_N:
        score += SCORE_FIVE
    elif player_count == CONNECT_N - 1 and empty_count == 1:
        score += SCORE_FOUR
    elif player_count == CONNECT_N - 2 and empty_count == 2:
        score += SCORE_THREE
    elif player_count == CONNECT_N - 3 and empty_count == 3:
        score += SCORE_TWO

    # ── Opponent sequences (threats to block) ────────────────────────────────
    if opponent_count == CONNECT_N:
        score -= SCORE_FIVE
    elif opponent_count == CONNECT_N - 1 and empty_count == 1:
        # Imminent threat – heavily penalised so the agent prioritises blocking
        score -= SCORE_FOUR * 2
    elif opponent_count == CONNECT_N - 2 and empty_count == 2:
        score -= SCORE_THREE
    elif opponent_count == CONNECT_N - 3 and empty_count == 3:
        score -= SCORE_TWO

    return score


# ---------------------------------------------------------------------------
# Centre bonus
# ---------------------------------------------------------------------------

def _center_bonus(board: Board, player: int) -> int:
    """
    Award a small bonus for pieces placed near the centre of the board.

    Centre positions naturally command more directions and therefore offer
    more winning opportunities to whoever occupies them.
    """
    score = 0
    center_col = COLS // 2
    center_row = ROWS // 2

    for row in range(ROWS):
        for col in range(COLS):
            if board.grid[row, col] == player:
                # Distance from centre: closer = higher bonus
                col_dist = abs(col - center_col)
                row_dist = abs(row - center_row)
                bonus = max(0, SCORE_CENTER - col_dist - row_dist)
                score += bonus

    return score


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _opponent(player: int) -> int:
    """Return the token of the other player."""
    return PLAYER_TWO if player == PLAYER_ONE else PLAYER_ONE


def is_terminal_node(board: Board) -> bool:
    """
    Return True if the position is a terminal state (win or draw).

    Used by Minimax to stop recursion early.
    """
    return board.check_winner() is not None or board.is_full()
