"""
game.py
-------
High-level game controller for Five in a Row (AI vs AI).

Responsibilities
----------------
- Track whose turn it is.
- Ask the active AI agent for its chosen column.
- Apply the move to the board.
- Detect win / draw and update game state.
- Expose hooks used by the Pygame main loop (step, reset, state queries).

The Game class is intentionally UI-agnostic: it holds no Pygame objects.
The main loop in main.py drives rendering separately.
"""

from __future__ import annotations

from enum import Enum, auto
from typing import Optional, Tuple, TYPE_CHECKING

from core.board import Board
from core.constants import PLAYER_ONE, PLAYER_TWO

if TYPE_CHECKING:
    # Avoid circular imports at runtime; used only for type annotations.
    from ai.minimax_agent import MinimaxAgent
    from ai.mcts_agent import MCTSAgent


class GameState(Enum):
    """Represents the current phase of the game."""
    RUNNING   = auto()   # Game is in progress
    WIN       = auto()   # A player has five in a row
    DRAW      = auto()   # Board is full, no winner


class Game:
    """
    Orchestrates a complete Five in a Row match between two AI agents.

    Parameters
    ----------
    agent_one : MinimaxAgent
        The AI controlling Player 1 pieces.
    agent_two : MCTSAgent
        The AI controlling Player 2 pieces.
    """

    def __init__(self, agent_one: "MinimaxAgent", agent_two: "MCTSAgent") -> None:
        self.board: Board = Board()
        self.agent_one = agent_one
        self.agent_two = agent_two

        # Game state
        self.current_player: int = PLAYER_ONE   # Player 1 always starts
        self.state: GameState = GameState.RUNNING
        self.winner: Optional[int] = None       # Token of the winning player

        # Move history: list of (player, col, row) tuples
        self.move_history: list[Tuple[int, int, int]] = []

        # Pending move produced by step() – consumed by main.py for animation
        self.last_col: Optional[int] = None
        self.last_row: Optional[int] = None

    # ── Public Interface ──────────────────────────────────────────────────────

    def step(self) -> Tuple[Optional[int], Optional[int]]:
        """
        Execute one turn for the current AI agent.

        1. Ask the active agent to choose a column.
        2. Apply the move on the board.
        3. Check for win / draw.
        4. Advance the turn to the other player.

        Returns
        -------
        (col, row) : Tuple[int, int]
            The column and landing row of the piece just placed.
            Returns (None, None) if the game is already over.
        """
        if self.state != GameState.RUNNING:
            return None, None

        # -- Choose move -------------------------------------------------------
        col = self._get_agent_move()

        # -- Apply move --------------------------------------------------------
        row = self.board.drop_piece(col, self.current_player)
        self.move_history.append((self.current_player, col, row))
        self.last_col = col
        self.last_row = row

        # -- Check game over ---------------------------------------------------
        winner_token = self.board.check_winner()
        if winner_token is not None:
            self.winner = winner_token
            self.state = GameState.WIN
        elif self.board.is_full():
            self.state = GameState.DRAW

        # -- Advance turn (only if still running) ------------------------------
        if self.state == GameState.RUNNING:
            self._switch_player()

        return col, row

    def reset(self) -> None:
        """Reset the board and all state for a fresh game."""
        self.board.reset()
        self.current_player = PLAYER_ONE
        self.state = GameState.RUNNING
        self.winner = None
        self.move_history.clear()
        self.last_col = None
        self.last_row = None

    # ── State Queries ─────────────────────────────────────────────────────────

    @property
    def is_over(self) -> bool:
        """True once the game has ended (win or draw)."""
        return self.state != GameState.RUNNING

    @property
    def current_agent_name(self) -> str:
        """Human-readable name of whichever AI is moving next."""
        return (
            self.agent_one.name
            if self.current_player == PLAYER_ONE
            else self.agent_two.name
        )

    def result_summary(self) -> str:
        """Return a one-line result string for console / UI display."""
        if self.state == GameState.WIN:
            name = (
                self.agent_one.name
                if self.winner == PLAYER_ONE
                else self.agent_two.name
            )
            return f"{name} wins!"
        if self.state == GameState.DRAW:
            return "It's a draw!"
        return "Game in progress."

    # ── Private Helpers ───────────────────────────────────────────────────────

    def _get_agent_move(self) -> int:
        """Delegate move selection to the active agent."""
        if self.current_player == PLAYER_ONE:
            return self.agent_one.choose_move(self.board)
        return self.agent_two.choose_move(self.board)

    def _switch_player(self) -> None:
        """Flip the current player token between 1 and 2."""
        self.current_player = (
            PLAYER_TWO if self.current_player == PLAYER_ONE else PLAYER_ONE
        )
