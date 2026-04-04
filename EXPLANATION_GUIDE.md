# Explanation Guide (For Presentation)

This guide is written in simple language so you can confidently explain the project to your teacher.

## 1. Simple Explanation of the Project

This project is a board game called Five in a Row.

Two AI agents play against each other:

- Minimax AI
- Monte Carlo Tree Search (MCTS) AI

The board is 10x10, and a player wins by making 5 connected pieces in a line.

## 2. What Problem This Project Solves

The project demonstrates how different AI decision strategies work on the same problem.

It solves the problem of: "How can an AI choose good moves in a competitive board game?"

It also compares:

- A logic-heavy search algorithm (Minimax)
- A simulation-heavy search algorithm (MCTS)

## 3. Why Minimax and Monte Carlo Are Used

Minimax is used because:

- It is a classic algorithm for turn-based games
- It assumes both players play optimally
- It is easy to explain with max and min turns

MCTS is used because:

- It works well in large search spaces
- It uses many simulations to estimate best moves
- It often performs strongly even without handcrafted deep rules

Using both in one project creates a meaningful AI comparison.

## 4. Differences Between the Two Algorithms

Minimax:

- Deterministic
- Uses fixed depth search
- Needs heuristic scoring function
- Uses alpha-beta pruning for speed

MCTS:

- Probabilistic/statistical
- Uses many random playouts
- Uses UCT to balance exploration and exploitation
- Improves with more simulations

Simple summary:

- Minimax "reasons" deeply with evaluation
- MCTS "experiments" many futures and learns from outcomes

## 5. How the Game Works Internally

1. Current AI picks a column.
2. Piece drops to lowest empty row in that column.
3. Board checks for 5 in a row.
4. If win, game ends.
5. If board full, draw.
6. Otherwise, turn switches to other AI.

The board logic is in core/board.py.
The turn flow is in core/game.py.

## 6. Key Files to Explain During Presentation

Recommended order:

1. core/constants.py
   - board size, connect number, colors, speed values
2. core/board.py
   - move logic, win detection, draw detection
3. ai/heuristics.py
   - board scoring for Minimax
4. ai/minimax_agent.py
   - alpha-beta minimax algorithm
5. ai/node.py + ai/mcts_agent.py
   - MCTS node structure and 4-phase workflow
6. ui/renderer.py
   - how game is drawn
7. ui/animations.py
   - falling piece animation
8. main.py
   - full game loop and controls

## 7. What to Demonstrate When Running the Game

During live demo, show:

1. AI vs AI match start.
2. Responsive modern UI with centered board and clear header.
3. Smooth falling animation after each move.
4. Thinking indicator in header with AI-specific background colors.
5. Adjusting Minimax depth and MCTS simulations with keyboard.
6. Pause / Resume using button or `P` key.
7. Winning state: highlighted winner message + white line across winning 5 pieces.
8. Reset game with button or `R` key.

This proves both algorithmic and UI/UX features are implemented.

## 8. UI/UX Features You Can Explain Quickly

- The UI is responsive and resizable, so layout adapts to different window sizes.
- Header uses a structured two-line design to avoid text overlap.
- Piece colors are fixed and distinct:
  - Minimax: `#58bfec`
  - MCTS: `#ed6b5e`
- Background theme changes by game state:
  - Minimax thinking theme
  - MCTS thinking theme
  - Winning theme
- Footer has clickable controls: Reset, Pause/Resume, Quit.

## 9. Expected Teacher Questions and Suggested Answers

Q1: Why did you use NumPy for the board?
A1: NumPy is efficient for matrix-like board operations and makes board copying and slicing clean for AI search.

Q2: Why does Minimax need a heuristic?
A2: Full search to game end is too expensive on a 10x10 board, so heuristic evaluation estimates board quality at limited depth.

Q3: What is alpha-beta pruning?
A3: It removes branches that cannot change the final minimax decision, so the algorithm searches fewer nodes and runs faster.

Q4: Why can MCTS work without a complex heuristic?
A4: MCTS estimates move quality from many simulated games, so it relies more on statistics than handcrafted evaluation.

Q5: Which AI is better?
A5: It depends on settings. Minimax can be strong with good depth and heuristic. MCTS improves with more simulations and can handle large branching well.

Q6: What did you learn from this project?
A6: I learned how to structure an AI project professionally, compare algorithms fairly, and connect backend AI logic with an interactive Pygame UI.

---

## 1-Minute Presentation Script (Optional)

"This project is Five in a Row, where two AI agents compete on a 10x10 gravity-based board. One AI uses Minimax with alpha-beta pruning and a heuristic function, while the other uses Monte Carlo Tree Search with UCT and random simulations. The system is modular: core logic, AI, UI, and utilities are separated. The UI is responsive, includes Reset/Pause/Quit buttons, and changes background theme based on which AI is thinking. At game end, the winner message is highlighted and a white line is drawn across the winning five pieces. This project demonstrates both deterministic and statistical AI approaches in the same game environment for clear comparison."
