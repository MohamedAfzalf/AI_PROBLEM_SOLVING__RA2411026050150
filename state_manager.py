"""
state_manager.py
────────────────
Centralised Streamlit session-state management.

All session keys live here so that app.py never hard-codes key names or
default values.  Every key is documented, making the state contract
explicit and the codebase easier to audit or extend.

Public functions
────────────────
  init_state()        — Called once per session; safe to call repeatedly.
  reset_board()       — Clear board + result for a new game (keeps scores).
  reset_all()         — Full reset including scores and performance history.
  record_result(...)  — Update scores after a game ends.
  record_perf(...)    — Store algorithm performance data after an AI move.
  append_perf_history(...)  — Accumulate per-move stats for the history table.
"""

from __future__ import annotations
import streamlit as st


# ─────────────────────────────────────────────────────────────────────────────
#  DEFAULT VALUES
# ─────────────────────────────────────────────────────────────────────────────

_DEFAULTS: dict = {
    # ── Board & game state ───────────────────────────────────────────────────
    "board"        : [""] * 9,   # 9-cell list; values: 'X', 'O', ''
    "game_over"    : False,
    "winner"       : None,       # 'X' | 'O' | 'Draw' | None
    "win_cells"    : [],         # indices of winning line ([] if none)
    "ai_last_move" : -1,         # last cell index played by AI (-1 = none)
    "move_number"  : 0,          # total moves made this game

    # ── Scoreboard (persists across games) ──────────────────────────────────
    "score_you"    : 0,
    "score_ai"     : 0,
    "score_draw"   : 0,
    "games_played" : 0,

    # ── Latest AI performance result (from ai_engine.get_ai_move) ───────────
    "perf"         : None,       # dict | None  (see ai_engine.py for schema)

    # ── Per-move performance history (for the comparison table) ─────────────
    # Each entry is a dict with keys:
    #   move_no, mm_nodes, mm_time_ms, ab_nodes, ab_time_ms,
    #   nodes_saved, pct_pruned, speedup_n, speedup_t
    "perf_history" : [],
}


# ─────────────────────────────────────────────────────────────────────────────
#  PUBLIC FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────────

def init_state() -> None:
    """
    Initialise all session-state keys with their default values.
    Keys that already exist are left untouched, so this is safe to call
    at the top of every Streamlit re-run.
    """
    for key, default in _DEFAULTS.items():
        if key not in st.session_state:
            # Lists/dicts must be copied so reruns don't share references
            st.session_state[key] = (
                default.copy() if isinstance(default, (list, dict)) else default
            )


def reset_board() -> None:
    """
    Reset only the per-game keys (board, result, move counter).
    Scores, games_played, and perf_history are preserved.
    """
    st.session_state.board        = [""] * 9
    st.session_state.game_over    = False
    st.session_state.winner       = None
    st.session_state.win_cells    = []
    st.session_state.ai_last_move = -1
    st.session_state.move_number  = 0
    st.session_state.perf         = None


def reset_all() -> None:
    """Full reset — clears everything including scores and history."""
    for key, default in _DEFAULTS.items():
        st.session_state[key] = (
            default.copy() if isinstance(default, (list, dict)) else default
        )


def record_result(winner: str) -> None:
    """
    Increment the appropriate score counter and games_played.

    Parameters
    ----------
    winner : 'X' → human wins, 'O' → AI wins, 'Draw' → draw.
    """
    st.session_state.games_played += 1
    if winner == "X":
        st.session_state.score_you += 1
    elif winner == "O":
        st.session_state.score_ai += 1
    elif winner == "Draw":
        st.session_state.score_draw += 1


def record_perf(perf: dict) -> None:
    """
    Store the latest performance result dict in session state.
    Also appends it to perf_history with the current move number.
    """
    st.session_state.perf = perf
    append_perf_history(perf)


def append_perf_history(perf: dict) -> None:
    """
    Add a move's performance stats to the running history list.
    The move number is taken from session state and auto-incremented.
    """
    st.session_state.move_number += 1
    entry = {"Move #": st.session_state.move_number} | {
        k: perf[k]
        for k in (
            "mm_nodes", "mm_time_ms",
            "ab_nodes", "ab_time_ms",
            "nodes_saved", "pct_pruned",
            "speedup_n",
        )
    }
    st.session_state.perf_history.append(entry)
