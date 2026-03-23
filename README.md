# Five in a Row (Connect Five): Minimax vs MCTS

A professional AI board-game project in Python where two different decision-making agents play against each other:

- Player 1: Minimax with Alpha-Beta Pruning
- Player 2: Monte Carlo Tree Search (MCTS)

The game is rendered with Pygame, board state is managed with NumPy, and the codebase is structured with clear modular design for educational and research purposes. The current UI includes a modern responsive layout, clickable control buttons, and dynamic visual states for AI thinking and game completion.

## 1. Project Overview

This project implements an AI-vs-AI game inspired by Connect Four, but played on a 10x10 board with a connect-5 objective.

Each turn, an AI chooses a column and the piece falls to the lowest available row (gravity rule). The match continues until one AI forms 5 consecutive pieces in a row (horizontal, vertical, or diagonal) or the board fills up (draw).

The project focuses on:

- Search-based game AI
- Algorithm comparison (deterministic search vs stochastic planning)
- Clean software architecture for maintainability and presentation

## 2. Game Rules

- Board size: 10 rows x 10 columns
- Players:
  - Player 1 (Minimax AI)
  - Player 2 (MCTS AI)
- Move rule:
  - A player drops a piece into a column
  - The piece lands on the lowest empty cell in that column
- Win condition:
  - 5 consecutive pieces horizontally, vertically, or diagonally
- Draw condition:
  - Board is full and no player has 5 in a row

## 3. System Architecture

The system uses a layered architecture:

- Core layer
  - Pure game mechanics and state transitions
- AI layer
  - Independent agent implementations and search logic
- UI layer
  - Pygame visualization, status display, and animations
- Utility layer
  - Shared helper functions

This separation allows each part to evolve independently (for example replacing MCTS policy without touching renderer code).

## 4. Folder Structure Explanation

```text
project_root/

    main.py

    core/
        __init__.py
        board.py
        game.py
        constants.py

    ai/
        __init__.py
        minimax_agent.py
        mcts_agent.py
        node.py
        heuristics.py

    ui/
        __init__.py
        renderer.py
        animations.py

    utils/
        __init__.py
        helpers.py

    README.md
    EXPLANATION_GUIDE.md
```

Key responsibilities:

- core/constants.py: shared configuration values (board dimensions, colors, speed, default AI params)
- core/board.py: board representation and rule enforcement
- core/game.py: turn manager and game state machine
- ai/minimax_agent.py: depth-limited minimax + alpha-beta
- ai/mcts_agent.py: UCT-based Monte Carlo Tree Search
- ai/node.py: tree node abstraction for MCTS
- ai/heuristics.py: board scoring function for minimax leaf evaluation
- ui/renderer.py: all drawing logic (responsive layout, header, board, buttons, result effects)
- ui/animations.py: drop animation logic
- main.py: glue code, event loop, runtime controls, AI-vs-AI execution

## 5. How the Board Logic Works

The Board class stores a NumPy 2D integer array:

- 0 = empty
- 1 = Player 1 token
- 2 = Player 2 token

Main operations:

- Validate move: a column is valid if top cell is empty
- Compute landing row: scan from bottom to top to find first empty slot
- Apply move: set board[row, col] = player
- Check winner: from each occupied cell, scan in 4 directions
  - horizontal
  - vertical
  - diagonal down-right
  - diagonal down-left
- Draw detection: board full and no winner

The board module also returns exact winning cells so the UI can highlight the winning sequence.

## 6. How Minimax Works in This Project

Minimax assumes both players act optimally:

- Max node: Minimax AI tries to maximize score
- Min node: opponent tries to minimize score

Enhancements used:

- Depth-limited search for performance
- Alpha-beta pruning to skip branches that cannot improve final decision
- Center-first move ordering to improve pruning effectiveness
- Heuristic evaluation at leaf states

Heuristic factors include:

- 2-in-a-row, 3-in-a-row, 4-in-a-row, 5-in-a-row
- center board advantage
- opponent threat penalties to encourage blocking

## 7. How Monte Carlo Tree Search Works

MCTS runs many simulated playouts and chooses moves statistically.

Each simulation has 4 phases:

1. Selection: traverse tree by maximum UCT value
2. Expansion: add one unexplored move as a new node
3. Simulation: play random rollout until terminal state
4. Backpropagation: update visit and win statistics along path

UCT formula:

$$
UCT = \frac{W_i}{N_i} + c \sqrt{\frac{\ln N_p}{N_i}}
$$

Where:

- $W_i$: wins of child node
- $N_i$: visits of child node
- $N_p$: visits of parent node
- $c$: exploration constant

Final move selection uses the root child with highest visit count.

## 8. How the Pygame UI Works

The renderer is responsible for:

- drawing a responsive two-line header/status panel
- drawing the centered board and pieces
- drawing AI-specific thinking indicator and theme colors
- drawing a white winning line across the winning 5 cells
- drawing Reset / Pause / Quit buttons
- presenting temporary animated piece overlay

Visual style choices:

- modern dark default background with dynamic state themes
- Minimax piece color: `#58bfec`
- MCTS piece color: `#ed6b5e`
- clear status hierarchy and high-contrast text

## 9. How the Animation Works

Drop animation simulates gravity:

1. piece starts above board top
2. each frame, piece y-position increases
3. velocity increases slightly per frame (acceleration feel)
4. y-position is clamped to exact target cell center
5. next move is blocked until animation completes

During animation, background theme still reflects the current AI (Minimax or MCTS), keeping visual feedback consistent.

Animation speed is configurable from constants and runtime controls.

## 10. Possible Improvements

- Add transposition table and Zobrist hashing for minimax
- Improve MCTS rollout policy (semi-random tactical rollouts)
- Add game replay export (JSON or PGN-like log)
- Add tournament mode and aggregate win-rate statistics
- Add profiling dashboard for node count / move time
- Add unit tests for win detection and AI correctness
- Add optional human-vs-AI mode

## 11. Screenshots

Placeholder section (insert images after running the game):

- Main board view
- Mid-game state with thinking indicator
- Winning state with highlighted connect-5

---

## Installation and Running

### Requirements

- Python 3.10+
- pygame
- numpy

### Install dependencies

```bash
pip install pygame numpy
```

### Run game

```bash
python main.py
```

### Optional runtime parameters

```bash
python main.py --minimax-depth 4 --mcts-simulations 600 --animation-speed 20 --game-speed 1.0
```

### Keyboard controls

- R: reset game
- P: pause / resume game
- ESC: quit
- UP / DOWN: Minimax depth +/- 1
- RIGHT / LEFT: MCTS simulations +/- 100
- PGUP / PGDN: game speed +/- 0.25x
- - / -: animation speed +/- 2

### Mouse controls

- Reset button: start a fresh game
- Pause / Resume button: toggle game progression
- Quit button: close the game window

---

## Educational Note

This project is designed for university-level explanation and comparison of adversarial search methods. It demonstrates both deterministic planning (Minimax) and probabilistic planning (MCTS) within the same game environment for fair and interpretable comparison.
