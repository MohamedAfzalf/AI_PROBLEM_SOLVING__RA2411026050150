"""
alphabeta.py
────────────
Alpha-Beta Pruning — an optimised variant of Minimax.

Alpha-Beta produces IDENTICAL results to plain Minimax but prunes
branches that cannot possibly influence the final decision, dramatically
reducing the number of nodes evaluated.

Parameters
──────────
  alpha : best score the MAXIMISER (AI/O)    can guarantee so far  (starts -∞)
  beta  : best score the MINIMISER (human/X) can guarantee so far  (starts +∞)

Pruning rules
─────────────
  Maximiser: if current score ≥ beta  → β-cutoff  (prune siblings)
  Minimiser: if current score ≤ alpha → α-cutoff  (prune siblings)

Node counter
────────────
Same parameter-counter pattern as minimax.py — a list[int] passed by
reference so the caller sees the total without using global variables.
"""

from __future__ import annotations
from game_logic import check_winner, get_empty_cells


# ─────────────────────────────────────────────────────────────────────────────
#  SCORE HELPER
# ─────────────────────────────────────────────────────────────────────────────

def _evaluate(board: list[str]) -> int | None:
    """Map terminal board state to +1 / -1 / 0, or None if ongoing."""
    result = check_winner(board)
    if result == "O":
        return 1
    if result == "X":
        return -1
    if result == "Draw":
        return 0
    return None


# ─────────────────────────────────────────────────────────────────────────────
#  ALPHA-BETA PRUNING
# ─────────────────────────────────────────────────────────────────────────────

def alpha_beta(
    board: list[str],
    is_maximising: bool,
    alpha: int,
    beta: int,
    node_counter: list[int],
) -> int:
    """
    Minimax with Alpha-Beta pruning.

    Parameters
    ----------
    board           : 9-element list — cells are 'X', 'O', or ''.
    is_maximising   : True  → AI's turn (O); False → Human's turn (X).
    alpha           : Best score maximiser can already guarantee.
    beta            : Best score minimiser can already guarantee.
    node_counter    : Single-element list used as a mutable counter
                      (incremented once per call — no global state needed).

    Returns
    -------
    int  — best score the current player can guarantee (same value as
           plain Minimax, reached with fewer node evaluations).
    """
    # ── Count this node ────────────────────────────────────────────────────
    node_counter[0] += 1

    # ── Base case: terminal state ──────────────────────────────────────────
    score = _evaluate(board)
    if score is not None:
        return score

    empty = get_empty_cells(board)

    if is_maximising:
        # O (AI) maximises ─────────────────────────────────────────────────
        best = -999
        for idx in empty:
            board[idx] = "O"
            value = alpha_beta(board, False, alpha, beta, node_counter)
            board[idx] = ""            # undo move

            best  = max(best, value)
            alpha = max(alpha, best)

            # β-cutoff: minimiser has a better option elsewhere → prune
            if beta <= alpha:
                break

        return best

    else:
        # X (human) minimises ──────────────────────────────────────────────
        best = 999
        for idx in empty:
            board[idx] = "X"
            value = alpha_beta(board, True, alpha, beta, node_counter)
            board[idx] = ""            # undo move

            best = min(best, value)
            beta = min(beta, best)

            # α-cutoff: maximiser has a better option elsewhere → prune
            if beta <= alpha:
                break

        return best


# ─────────────────────────────────────────────────────────────────────────────
#  BEST MOVE FINDER
# ─────────────────────────────────────────────────────────────────────────────

def best_move_alphabeta(board: list[str]) -> tuple[int, int]:
    """
    Find the best move for the AI using Alpha-Beta pruning.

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
        score = alpha_beta(board, False, -999, 999, counter)
        board[idx] = ""
        if score > best_score:
            best_score = score
            best_idx   = idx

    return best_idx, counter[0]
