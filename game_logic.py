"""
game_logic.py
─────────────
Pure Tic-Tac-Toe game rules — no UI, no AI, no side-effects.

Exported helpers
────────────────
  check_winner(board)       → 'X' | 'O' | 'Draw' | None
  get_winning_cells(board)  → list[int]   (indices of winning line)
  get_empty_cells(board)    → list[int]   (indices of empty cells)
  is_terminal(board)        → bool
"""

from __future__ import annotations

# ── Win-line lookup (computed once at import time) ────────────────────────────
WIN_LINES: list[tuple[int, int, int]] = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),   # rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),   # columns
    (0, 4, 8), (2, 4, 6),               # diagonals
]


# ─────────────────────────────────────────────────────────────────────────────
#  PUBLIC API
# ─────────────────────────────────────────────────────────────────────────────

def check_winner(board: list[str]) -> str | None:
    """
    Inspect *board* and return:
      - 'X'    if X has completed a line
      - 'O'    if O has completed a line
      - 'Draw' if all 9 cells are filled with no winner
      - None   if the game is still in progress
    """
    for a, b, c in WIN_LINES:
        if board[a] == board[b] == board[c] and board[a] != "":
            return board[a]  # 'X' or 'O'
    if all(cell != "" for cell in board):
        return "Draw"
    return None


def get_winning_cells(board: list[str]) -> list[int]:
    """
    Return the three cell indices that form the winning line,
    or an empty list if there is no winner yet.
    """
    for a, b, c in WIN_LINES:
        if board[a] == board[b] == board[c] and board[a] != "":
            return [a, b, c]
    return []


def get_empty_cells(board: list[str]) -> list[int]:
    """Return indices of all empty ('') cells."""
    return [i for i, cell in enumerate(board) if cell == ""]


def is_terminal(board: list[str]) -> bool:
    """Return True if the game has ended (win or draw)."""
    return check_winner(board) is not None
