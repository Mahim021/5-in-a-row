"""
board.py
--------
Core board model for Five in a Row.

Responsibilities
----------------
- Represent the 10×10 board as a NumPy 2-D integer array.
- Validate and apply moves (gravity-based column drop).
- Detect win conditions (5 consecutive pieces in any direction).
- Detect draw (board full).
- Expose a lightweight copy method used by the AI search trees.
"""

from __future__ import annotations

import numpy as np
from typing import List, Optional, Tuple

from core.constants import (
    ROWS, COLS, CONNECT_N,
    EMPTY, PLAYER_ONE, PLAYER_TWO,
)


class Board:
    """
    Manages the game state for Five in a Row.

    The internal grid uses integer tokens:
        0 → empty
        1 → Player 1  (Minimax AI)
        2 → Player 2  (MCTS AI)

    Row 0 is the TOP of the board; row ROWS-1 is the BOTTOM.
    Pieces are dropped into a column and fall to the lowest empty row
    (highest index), simulating gravity.
    """

    # Pre-computed direction vectors for win checking
    # (row_delta, col_delta) pairs covering all 4 axes.
    _DIRECTIONS: Tuple[Tuple[int, int], ...] = (
        (0,  1),   # Horizontal  →
        (1,  0),   # Vertical    ↓
        (1,  1),   # Diagonal    ↘
        (1, -1),   # Diagonal    ↙
    )

    def __init__(self) -> None:
        self.grid: np.ndarray = np.zeros((ROWS, COLS), dtype=np.int8)

    # ── State Queries ────────────────────────────────────────────────────────

    def is_valid_column(self, col: int) -> bool:
        """Return True if the column has at least one empty cell."""
        return 0 <= col < COLS and self.grid[0, col] == EMPTY

    def get_valid_columns(self) -> List[int]:
        """Return a list of all columns that can still accept a piece."""
        return [c for c in range(COLS) if self.is_valid_column(c)]

    def get_next_open_row(self, col: int) -> int:
        """
        Return the row index where a piece will land when dropped into *col*.

        Scans from the bottom upward and returns the first empty row.
        Raises ValueError if the column is full.
        """
        for row in range(ROWS - 1, -1, -1):
            if self.grid[row, col] == EMPTY:
                return row
        raise ValueError(f"Column {col} is full.")

    def is_full(self) -> bool:
        """Return True when no valid move remains (draw condition)."""
        return len(self.get_valid_columns()) == 0

    # ── Mutations ─────────────────────────────────────────────────────────────

    def drop_piece(self, col: int, player: int) -> int:
        """
        Drop a piece for *player* into *col*.

        Returns the row index where the piece landed.
        Raises ValueError for an invalid move.
        """
        if not self.is_valid_column(col):
            raise ValueError(f"Column {col} is not a valid move.")
        row = self.get_next_open_row(col)
        self.grid[row, col] = player
        return row

    def reset(self) -> None:
        """Clear the board to its initial empty state."""
        self.grid[:] = EMPTY

    # ── Win Detection ─────────────────────────────────────────────────────────

    def check_winner(self) -> Optional[int]:
        """
        Scan the board for a winning sequence of CONNECT_N pieces.

        Returns the winning player token (1 or 2) or None if no winner yet.
        Checks all four directional axes using the pre-computed direction table.
        """
        for row in range(ROWS):
            for col in range(COLS):
                player = self.grid[row, col]
                if player == EMPTY:
                    continue
                # Check each direction from this cell
                for dr, dc in self._DIRECTIONS:
                    if self._count_sequence(row, col, dr, dc, player) >= CONNECT_N:
                        return player
        return None

    def _count_sequence(
        self, row: int, col: int, dr: int, dc: int, player: int
    ) -> int:
        """
        Count consecutive *player* pieces starting at (row, col)
        and stepping by (dr, dc).
        """
        count = 0
        r, c = row, col
        while 0 <= r < ROWS and 0 <= c < COLS and self.grid[r, c] == player:
            count += 1
            r += dr
            c += dc
        return count

    def get_winning_cells(self) -> Optional[List[Tuple[int, int]]]:
        """
        Return the list of (row, col) tuples that form the winning sequence,
        or None if there is no winner.

        Used by the renderer to highlight the winning pieces.
        """
        for row in range(ROWS):
            for col in range(COLS):
                player = self.grid[row, col]
                if player == EMPTY:
                    continue
                for dr, dc in self._DIRECTIONS:
                    cells = self._collect_sequence(row, col, dr, dc, player)
                    if len(cells) >= CONNECT_N:
                        return cells[:CONNECT_N]
        return None

    def _collect_sequence(
        self, row: int, col: int, dr: int, dc: int, player: int
    ) -> List[Tuple[int, int]]:
        """Collect consecutive (row, col) cells belonging to *player*."""
        cells: List[Tuple[int, int]] = []
        r, c = row, col
        while 0 <= r < ROWS and 0 <= c < COLS and self.grid[r, c] == player:
            cells.append((r, c))
            r += dr
            c += dc
        return cells

    # ── Utility ───────────────────────────────────────────────────────────────

    def copy(self) -> "Board":
        """
        Return a deep copy of this board.

        AI agents call this heavily during search; NumPy array copy is fast.
        """
        new_board = Board()
        new_board.grid = self.grid.copy()
        return new_board

    def __repr__(self) -> str:  # pragma: no cover
        symbols = {EMPTY: ".", PLAYER_ONE: "X", PLAYER_TWO: "O"}
        rows = []
        for row in self.grid:
            rows.append(" ".join(symbols[int(cell)] for cell in row))
        return "\n".join(rows)
