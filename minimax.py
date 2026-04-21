"""
minimax.py
──────────
Pure Minimax algorithm for Tic-Tac-Toe.

The AI always plays as 'O' (maximising player).
The human always plays as 'X' (minimising player).

Score convention
────────────────
  +1  → AI  (O) wins
  -1  → Human (X) wins
   0  → Draw

Node counter
────────────
A mutable counter is passed as a parameter (list[int]) so the caller
can inspect how many nodes were visited without using globals.
Example:
    counter = [0]
    score = minimax(board, True, counter)
    print(counter[0])  # total nodes explored
"""

from __future__ import annotations
from game_logic import check_winner, get_empty_cells


# ─────────────────────────────────────────────────────────────────────────────
#  SCORE HELPER
# ─────────────────────────────────────────────────────────────────────────────

def _evaluate(board: list[str]) -> int | None:
    """
    Map the terminal state of *board* to an integer score.
    Returns None if the game is still in progress.
    """
    result = check_winner(board)
    if result == "O":
        return 1
    if result == "X":
        return -1
    if result == "Draw":
        return 0
    return None   # game ongoing


# ─────────────────────────────────────────────────────────────────────────────
#  MINIMAX
# ─────────────────────────────────────────────────────────────────────────────

def minimax(
    board: list[str],
    is_maximising: bool,
    node_counter: list[int],
) -> int:
    """
    Recursively evaluate all reachable game states (full tree search).

    Parameters
    ----------
    board           : 9-element list — cells are 'X', 'O', or ''.
    is_maximising   : True  → AI's  turn (O tries to maximise score).
                      False → Human's turn (X tries to minimise score).
    node_counter    : Single-element list used as a mutable integer.
                      Incremented once per recursive call so callers can
                      count total nodes explored without global state.

    Returns
    -------
    int  — best score the current player can guarantee from this position.
    """
    # ── Count this node ────────────────────────────────────────────────────
    node_counter[0] += 1

    # ── Base case: terminal state ──────────────────────────────────────────
    score = _evaluate(board)
    if score is not None:
        return score

    empty = get_empty_cells(board)

    if is_maximising:
        # O (AI) wants to MAXIMISE the score
        best = -999
        for idx in empty:
            board[idx] = "O"
            value = minimax(board, False, node_counter)
            board[idx] = ""        # undo move
            best = max(best, value)
        return best
    else:
        # X (human) wants to MINIMISE the score
        best = 999
        for idx in empty:
            board[idx] = "X"
            value = minimax(board, True, node_counter)
            board[idx] = ""        # undo move
            best = min(best, value)
        return best


# ─────────────────────────────────────────────────────────────────────────────
#  BEST MOVE FINDER
# ─────────────────────────────────────────────────────────────────────────────

def best_move_minimax(board: list[str]) -> tuple[int, int]:
    """
    Find the best move for the AI using plain Minimax.

    Returns
    -------
    (move_index, nodes_explored)
        move_index     : int  — index of the chosen cell (0-8)
        nodes_explored : int  — total nodes evaluated during search
    """
    counter    = [0]
    best_score = -999
    best_idx   = -1

    for idx in get_empty_cells(board):
        board[idx] = "O"
        score = minimax(board, False, counter)
        board[idx] = ""
        if score > best_score:
            best_score = score
            best_idx   = idx

    return best_idx, counter[0]
