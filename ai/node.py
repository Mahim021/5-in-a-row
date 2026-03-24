"""
node.py
-------
Tree node model for Monte Carlo Tree Search (MCTS).

A node stores:
- The board state at this point in the game.
- The player to move from this state.
- Parent/children links.
- Visit and win statistics for UCT selection.
- The move (column) that produced this node from its parent.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from typing import Dict, Optional

from core.board import Board


@dataclass
class MCTSNode:
    """
    One node in the Monte Carlo search tree.

    Parameters
    ----------
    board : Board
        Immutable snapshot for this node (copied externally before assignment).
    player_to_move : int
        Token of the player whose turn it is from this state.
    parent : Optional[MCTSNode]
        Parent node reference (None for root).
    move_from_parent : Optional[int]
        Column that was played to reach this node from parent.
    """

    board: Board
    player_to_move: int
    parent: Optional["MCTSNode"] = None
    move_from_parent: Optional[int] = None

    visits: int = 0
    wins: float = 0.0

    # Mapping: column -> child node
    children: Dict[int, "MCTSNode"] = field(default_factory=dict)

    # ---------------------------------------------------------------------
    # Expansion helpers
    # ---------------------------------------------------------------------

    def untried_moves(self) -> list[int]:
        """
        Return valid moves that have not yet been expanded from this node.
        """
        valid = self.board.get_valid_columns()
        return [m for m in valid if m not in self.children]

    def is_fully_expanded(self) -> bool:
        """True if all currently valid moves have child nodes."""
        return len(self.untried_moves()) == 0

    def expand_one_child(self, next_player_after_move: int) -> "MCTSNode":
        """
        Expand one random untried move and return the new child node.

        Parameters
        ----------
        next_player_after_move : int
            Player token that will move after the expansion move is applied.
        """
        moves = self.untried_moves()
        if not moves:
            raise RuntimeError("No untried moves available for expansion.")

        move = random.choice(moves)
        child_board = self.board.copy()

        # Apply move for the CURRENT player at this node.
        child_board.drop_piece(move, self.player_to_move)

        child = MCTSNode(
            board=child_board,
            player_to_move=next_player_after_move,
            parent=self,
            move_from_parent=move,
        )
        self.children[move] = child
        return child

    # ---------------------------------------------------------------------
    # Tree policy (selection)
    # ---------------------------------------------------------------------

    def best_child_uct(self, exploration_c: float) -> "MCTSNode":
        """
        Return child maximizing UCT score.

        UCT(child) = exploitation + exploration
        exploitation = child.wins / child.visits
        exploration = c * sqrt(ln(parent.visits) / child.visits)
        """
        if not self.children:
            raise RuntimeError("best_child_uct called on node with no children.")

        best_score = -math.inf
        best_nodes: list[MCTSNode] = []

        for child in self.children.values():
            score = child.uct_score(exploration_c)
            if score > best_score:
                best_score = score
                best_nodes = [child]
            elif math.isclose(score, best_score, rel_tol=1e-12, abs_tol=1e-12):
                best_nodes.append(child)

        return random.choice(best_nodes)

    def uct_score(self, exploration_c: float) -> float:
        """Compute this node's UCT score relative to its parent."""
        if self.parent is None:
            return 0.0

        if self.visits == 0:
            return math.inf  # Force at least one visit per child

        exploitation = self.wins / self.visits
        exploration = exploration_c * math.sqrt(
            math.log(max(1, self.parent.visits)) / self.visits
        )
        return exploitation + exploration

    # ---------------------------------------------------------------------
    # Backpropagation helper
    # ---------------------------------------------------------------------

    def update(self, result_for_root_player: float) -> None:
        """
        Update this node's visit/win statistics from a simulation result.

        result_for_root_player convention:
        - 1.0 : root player wins
        - 0.5 : draw
        - 0.0 : root player loses
        """
        self.visits += 1
        self.wins += result_for_root_player

    # ---------------------------------------------------------------------
    # Utility
    # ---------------------------------------------------------------------

    @property
    def is_terminal(self) -> bool:
        """True if node state is win or draw."""
        return self.board.check_winner() is not None or self.board.is_full()
