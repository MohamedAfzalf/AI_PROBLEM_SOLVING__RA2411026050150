# 🎮 Tic-Tac-Toe AI — Minimax vs Alpha-Beta Pruning

A fully-featured, unbeatable Tic-Tac-Toe AI built with **Python** and **Streamlit**.
The app runs both Minimax and Alpha-Beta side-by-side on every AI turn and shows
live performance data + a full move-by-move comparison table.

---

## Features

| Feature | Details |
|---|---|
| 🤖 Unbeatable AI | Optimal play via Minimax — you can at best draw |
| ⚡ Alpha-Beta Pruning | Same result, ~97% fewer nodes explored |
| 📊 Live performance cards | Nodes explored · time elapsed after every move |
| 📋 Full comparison table | Per-move history with totals & averages |
| 🏆 Persistent scoreboard | Win / draw / loss counts across games |
| 🎨 Dark neon UI | Custom CSS theme · responsive · no Streamlit chrome |

---

## Project Structure

```
tictactoe_ai/
├── app.py            # Streamlit UI — rendering, board loop, result display
├── state_manager.py  # All session-state keys, defaults, and mutators
├── ai_engine.py      # Orchestrates both algorithms, returns perf dict
├── minimax.py        # Pure Minimax (parameter node counter, no globals)
├── alphabeta.py      # Alpha-Beta Pruning (same interface as minimax)
├── game_logic.py     # Win detection, empty-cell helper, win-line lookup
├── requirements.txt
├── .gitignore
└── README.md
```

Each module has a single responsibility and zero circular imports.

---

## Quick Start

```bash
# 1. Clone / unzip the project
cd tictactoe_ai

# 2. (Optional) create a virtual environment
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Launch
streamlit run app.py
```

Open **http://localhost:8501** in your browser.

---

## How It Works

### Game Rules (`game_logic.py`)
- Win detection checks all 8 lines (3 rows, 3 columns, 2 diagonals).
- Draw is declared when all 9 cells are filled with no winner.

### Minimax (`minimax.py`)
Recursively explores every possible future state.

| Outcome | Score |
|---|---|
| AI  (O) wins | +1 |
| Human (X) wins | −1 |
| Draw | 0 |

The AI picks the move that maximises its guaranteed score.

### Alpha-Beta Pruning (`alphabeta.py`)
Adds two bounds to Minimax:
- **α** — best score the *maximiser* (AI) can already guarantee
- **β** — best score the *minimiser* (human) can already guarantee

When `β ≤ α`, the current subtree is pruned — it cannot affect the result.
This reduces explored nodes by **60–97%** depending on board state, with
**no change** in the chosen move.

### Node Counter Design
Both algorithms receive a `node_counter: list[int]` parameter.
The list acts as a mutable integer reference, incremented inside each
recursive call.  This avoids global variables and makes unit testing trivial:

```python
from minimax import best_move_minimax

board = [""] * 9
move, nodes = best_move_minimax(board)
print(f"AI plays cell {move}, explored {nodes:,} nodes")
```

### Session State (`state_manager.py`)
All Streamlit `session_state` keys are declared in one place with typed defaults.
Mutator functions (`reset_board`, `record_result`, `record_perf`, …) are the
only code that writes to session state — `app.py` never touches keys directly.

---

## Performance Benchmark (empty board)

| Algorithm | Nodes Explored |
|---|---|
| Minimax | 549,946 |
| Alpha-Beta | ≈ 18,000 |
| **Reduction** | **≈ 97%** |

---

## GitHub Checklist

- [x] Modular architecture (one responsibility per file)
- [x] No global mutable state — counters passed as parameters
- [x] Type hints on all public functions
- [x] Docstrings on every module and public function
- [x] `.gitignore` included
- [x] `requirements.txt` with minimum pinned versions
- [x] README with architecture diagram and usage instructions
