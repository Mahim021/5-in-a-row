"""
mcts_agent.py
-------------
Monte Carlo Tree Search (MCTS) agent for Five in a Row.

Implements the standard 4 phases per simulation:
1. Selection      - follow best UCT child until a leaf/expandable node.
2. Expansion      - add one new child by trying an unexpanded move.
3. Simulation     - play random rollout until terminal state.
4. Backpropagate  - update visit/win stats up to root.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Optional

from core.board import Board
from core.constants import PLAYER_ONE, PLAYER_TWO
from ai.node import MCTSNode


@dataclass
class MCTSStats:
    """Runtime stats for diagnostics and UI logging."""
    simulations: int = 0


class MCTSAgent:
    """
    Monte Carlo Tree Search AI player.

    Parameters
    ----------
    player_token : int
        Player token this agent controls (PLAYER_ONE or PLAYER_TWO).
    simulations : int
        Number of MCTS iterations run per move decision.
    exploration_c : float
        Exploration constant in UCT formula (typically sqrt(2)).
    name : str
        Display name for UI / logs.
    """

    def __init__(
        self,
        player_token: int,
        simulations: int = 600,
        exploration_c: float = math.sqrt(2.0),
        name: str = "MCTS AI",
    ) -> None:
        if player_token not in (PLAYER_ONE, PLAYER_TWO):
            raise ValueError("player_token must be PLAYER_ONE or PLAYER_TWO")
        if simulations < 1:
            raise ValueError("simulations must be >= 1")

        self.player_token = player_token
        self.opponent_token = PLAYER_TWO if player_token == PLAYER_ONE else PLAYER_ONE
        self.simulations = simulations
        self.exploration_c = exploration_c
        self.name = name

        self.stats = MCTSStats()

    # ---------------------------------------------------------------------
    # Public API
    # ---------------------------------------------------------------------

    def choose_move(self, board: Board) -> int:
        """
        Choose a move using Monte Carlo Tree Search.

        Strategy for final move selection:
        choose the root child with the highest visit count.
        """
        valid_moves = board.get_valid_columns()
        if not valid_moves:
            raise RuntimeError("No valid moves available for MCTSAgent")
        if len(valid_moves) == 1:
            return valid_moves[0]

        self.stats = MCTSStats()

        root = MCTSNode(
            board=board.copy(),
            player_to_move=self.player_token,
            parent=None,
            move_from_parent=None,
        )

        for _ in range(self.simulations):
            self.stats.simulations += 1

            # 1) Selection
            node = self._selection(root)

            # 2) Expansion
            if not node.is_terminal and not node.is_fully_expanded():
                node = self._expansion(node)

            # 3) Simulation
            result_for_root = self._simulation(node)

            # 4) Backpropagation
            self._backpropagation(node, result_for_root)

        # Pick the move with highest visit count (robust child).
        best_move = self._best_move_by_visits(root)
        if best_move is None:
            # Defensive fallback (should not happen)
            return random.choice(valid_moves)
        return best_move

    # ---------------------------------------------------------------------
    # MCTS phases
    # ---------------------------------------------------------------------

    def _selection(self, node: MCTSNode) -> MCTSNode:
        """
        Descend the tree by UCT while node is fully expanded and non-terminal.
        """
        current = node
        while not current.is_terminal and current.is_fully_expanded() and current.children:
            current = current.best_child_uct(self.exploration_c)
        return current

    def _expansion(self, node: MCTSNode) -> MCTSNode:
        """
        Expand one new child from an untried move.
        """
        next_player = self._opponent_of(node.player_to_move)
        return node.expand_one_child(next_player_after_move=next_player)

    def _simulation(self, node: MCTSNode) -> float:
        """
        Run a random rollout from node state to terminal state.

        Returns
        -------
        float
            Result from root player's perspective:
            1.0 (win), 0.5 (draw), 0.0 (loss)
        """
        sim_board = node.board.copy()
        current_player = node.player_to_move

        winner = sim_board.check_winner()
        while winner is None and not sim_board.is_full():
            valid = sim_board.get_valid_columns()
            if not valid:
                break
            move = random.choice(valid)
            sim_board.drop_piece(move, current_player)

            winner = sim_board.check_winner()
            if winner is not None:
                break
            current_player = self._opponent_of(current_player)

        if winner == self.player_token:
            return 1.0
        if winner == self.opponent_token:
            return 0.0
        return 0.5

    def _backpropagation(self, node: MCTSNode, result_for_root: float) -> None:
        """
        Propagate simulation result from node to root.
        """
        current: Optional[MCTSNode] = node
        while current is not None:
            current.update(result_for_root)
            current = current.parent

    # ---------------------------------------------------------------------
    # Helpers
    # ---------------------------------------------------------------------

    def _best_move_by_visits(self, root: MCTSNode) -> Optional[int]:
        """
        Return root child move with max visits. Tie-break by win rate.
        """
        if not root.children:
            return None

        best_move: Optional[int] = None
        best_visits = -1
        best_rate = -1.0

        for move, child in root.children.items():
            visits = child.visits
            rate = (child.wins / visits) if visits > 0 else 0.0

            if visits > best_visits:
                best_visits = visits
                best_rate = rate
                best_move = move
            elif visits == best_visits and rate > best_rate:
                best_rate = rate
                best_move = move

        return best_move

    @staticmethod
    def _opponent_of(player: int) -> int:
        """Return the opposite player token."""
        return PLAYER_TWO if player == PLAYER_ONE else PLAYER_ONE

    def update_simulations(self, new_simulations: int) -> None:
        """Allow runtime control of simulation budget from main.py."""
        if new_simulations < 1:
            raise ValueError("new_simulations must be >= 1")
        self.simulations = new_simulations

    def last_search_summary(self) -> str:
        """Return compact diagnostic summary for latest move search."""
        return f"{self.name}: simulations={self.stats.simulations}, c={self.exploration_c:.3f}"
