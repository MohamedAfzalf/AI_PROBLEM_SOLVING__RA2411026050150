"""
ai_engine.py
────────────
AI orchestration layer — runs both Minimax and Alpha-Beta, measures wall-clock
time for each, and returns a structured result dict for the UI to consume.

This module is the single integration point between the algorithms and the UI,
keeping app.py free of algorithmic detail.

Returned dict schema
────────────────────
{
    "move"        : int,    # cell index chosen by AI (0-8)
    "mm_nodes"    : int,    # nodes explored by Minimax
    "mm_time_ms"  : float,  # wall-clock time for Minimax (milliseconds)
    "ab_nodes"    : int,    # nodes explored by Alpha-Beta
    "ab_time_ms"  : float,  # wall-clock time for Alpha-Beta (milliseconds)
    "nodes_saved" : int,    # mm_nodes - ab_nodes
    "pct_pruned"  : float,  # percentage of nodes pruned (0-100)
    "speedup_n"   : float,  # mm_nodes / ab_nodes
    "speedup_t"   : float,  # mm_time  / ab_time  (or 0.0 if ab_time == 0)
}
"""

from __future__ import annotations
import time

from minimax   import best_move_minimax
from alphabeta import best_move_alphabeta


# ─────────────────────────────────────────────────────────────────────────────
#  PUBLIC API
# ─────────────────────────────────────────────────────────────────────────────

def get_ai_move(board: list[str]) -> dict:
    """
    Run both Minimax and Alpha-Beta on the current *board*, compare their
    performance, and return a result dict (see module docstring for schema).

    The AI's actual move is taken from Alpha-Beta (same quality, faster).
    Both algorithms are executed so the performance comparison is always live.
    """
    # ── Minimax ──────────────────────────────────────────────────────────────
    mm_start = time.perf_counter()
    mm_move, mm_nodes = best_move_minimax(board)
    mm_time_ms = (time.perf_counter() - mm_start) * 1_000

    # ── Alpha-Beta ───────────────────────────────────────────────────────────
    ab_start = time.perf_counter()
    ab_move, ab_nodes = best_move_alphabeta(board)
    ab_time_ms = (time.perf_counter() - ab_start) * 1_000

    # ── Derived stats ────────────────────────────────────────────────────────
    nodes_saved = mm_nodes - ab_nodes
    pct_pruned  = (nodes_saved / mm_nodes * 100) if mm_nodes > 0 else 0.0
    speedup_n   = (mm_nodes / ab_nodes)           if ab_nodes > 0 else 0.0
    speedup_t   = (mm_time_ms / ab_time_ms)        if ab_time_ms > 0 else 0.0

    return {
        "move"        : ab_move,          # use Alpha-Beta's choice (optimal)
        "mm_nodes"    : mm_nodes,
        "mm_time_ms"  : mm_time_ms,
        "ab_nodes"    : ab_nodes,
        "ab_time_ms"  : ab_time_ms,
        "nodes_saved" : nodes_saved,
        "pct_pruned"  : pct_pruned,
        "speedup_n"   : speedup_n,
        "speedup_t"   : speedup_t,
    }
