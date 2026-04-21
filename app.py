"""
app.py
──────
Main Streamlit entry-point for the Tic-Tac-Toe AI application.

Run with:
    streamlit run app.py

Architecture
────────────
  app.py          ← UI layer (this file)
  state_manager   ← Streamlit session-state management
  ai_engine       ← Orchestrates Minimax + Alpha-Beta, returns perf dict
  minimax         ← Pure Minimax implementation
  alphabeta       ← Alpha-Beta Pruning implementation
  game_logic      ← Win detection, helper utilities
"""

import streamlit as st
import pandas as pd

from game_logic    import check_winner, get_winning_cells
from ai_engine     import get_ai_move
from state_manager import (
    init_state,
    reset_board,
    record_result,
    record_perf,
)

# ─────────────────────────────────────────────────────────────────────────────
#  PAGE CONFIG  (must be first Streamlit call)
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="TicTacToe AI",
    page_icon="🎮",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────────────────────────────────────
#  SESSION STATE INIT
# ─────────────────────────────────────────────────────────────────────────────
init_state()

# ─────────────────────────────────────────────────────────────────────────────
#  GLOBAL CSS
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Syne:wght@400;600;800&display=swap');

:root {
    --bg:       #0a0a0f;
    --surface:  #12121a;
    --border:   #1e1e2e;
    --ax:       #ff4d6d;
    --ao:       #00d4ff;
    --ag:       #7c3aed;
    --text:     #e2e8f0;
    --muted:    #64748b;
}

html, body, [data-testid="stAppViewContainer"] {
    background: var(--bg) !important;
    color: var(--text) !important;
    font-family: 'Syne', sans-serif;
}
[data-testid="stAppViewContainer"]::before {
    content: '';
    position: fixed; inset: 0;
    background:
        radial-gradient(ellipse at 15% 15%, rgba(124,58,237,.09) 0%, transparent 60%),
        radial-gradient(ellipse at 85% 85%, rgba(0,212,255,.06) 0%, transparent 60%);
    pointer-events: none; z-index: 0;
}
[data-testid="stMainBlockContainer"] { padding-top: 2rem; position: relative; z-index: 1; }
#MainMenu, footer, header { display: none !important; }

/* ── HERO ── */
.hero-title {
    text-align: center; font-family: 'Syne', sans-serif;
    font-weight: 800; font-size: clamp(2rem,5vw,3.5rem);
    letter-spacing: -.02em; line-height: 1.1;
    background: linear-gradient(135deg, var(--ax) 0%, var(--ag) 50%, var(--ao) 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
    margin-bottom: 0;
}
.hero-sub {
    text-align: center; color: var(--muted);
    font-family: 'Space Mono', monospace; font-size: .72rem;
    letter-spacing: .2em; text-transform: uppercase;
    margin: .25rem 0 2rem;
}

/* ── SCOREBOARD ── */
.scoreboard { display: flex; justify-content: center; gap: 1.25rem; margin-bottom: 1.5rem; }
.score-pill {
    padding: .45rem 1.1rem; border-radius: 50px;
    font-family: 'Syne', sans-serif; font-weight: 700; font-size: .95rem;
    display: flex; align-items: center; gap: .45rem;
}
.score-pill.you  { background: rgba(255,77,109,.12); border:1px solid rgba(255,77,109,.4); color:var(--ax); }
.score-pill.ai   { background: rgba(0,212,255,.12);  border:1px solid rgba(0,212,255,.4);  color:var(--ao); }
.score-pill.draw { background: rgba(251,191,36,.12); border:1px solid rgba(251,191,36,.4); color:#fbbf24; }

/* ── STATUS ── */
.status-banner {
    text-align: center; font-family: 'Syne', sans-serif; font-size: 1.15rem;
    font-weight: 600; padding: .7rem 1.4rem; border-radius: 12px;
    margin: .75rem auto 1.4rem; max-width: 380px;
    border: 1px solid var(--border); background: var(--surface);
}
.s-play  { border-color:var(--ag);   color:#c4b5fd; }
.s-you   { border-color:var(--ax);   color:var(--ax);   box-shadow:0 0 20px rgba(255,77,109,.3); }
.s-ai    { border-color:var(--ao);   color:var(--ao);   box-shadow:0 0 20px rgba(0,212,255,.3); }
.s-draw  { border-color:#fbbf24;     color:#fbbf24;     box-shadow:0 0 20px rgba(251,191,36,.3); }

/* ── LEGEND ── */
.legend { display:flex; justify-content:center; gap:2rem; margin-bottom:1.25rem; }
.legend-item { display:flex; align-items:center; gap:.45rem; font-family:'Space Mono',monospace; font-size:.72rem; color:var(--muted); }
.dot { width:9px; height:9px; border-radius:50%; }
.dot-x { background:var(--ax); box-shadow:0 0 6px var(--ax); }
.dot-o { background:var(--ao); box-shadow:0 0 6px var(--ao); }

/* ── BOARD CELLS ── */
div[data-testid="stButton"] > button {
    width:100% !important; height:108px !important;
    font-family:'Syne',sans-serif !important; font-size:2.8rem !important; font-weight:800 !important;
    border-radius:16px !important; border:2px solid var(--border) !important;
    background:var(--surface) !important; color:var(--muted) !important;
    transition:all .18s ease !important;
}
div[data-testid="stButton"] > button:hover {
    border-color:var(--ag) !important; background:#1a1a2e !important;
    transform:translateY(-2px) !important; box-shadow:0 8px 24px rgba(124,58,237,.2) !important;
}
.cell-x > div[data-testid="stButton"] > button {
    color:var(--ax) !important; border-color:rgba(255,77,109,.4) !important;
    background:rgba(255,77,109,.06) !important; text-shadow:0 0 20px var(--ax);
}
.cell-o > div[data-testid="stButton"] > button {
    color:var(--ao) !important; border-color:rgba(0,212,255,.4) !important;
    background:rgba(0,212,255,.06) !important; text-shadow:0 0 20px var(--ao);
}
div[data-testid="stButton"] > button:disabled { opacity:1 !important; cursor:default !important; transform:none !important; }

/* ── RESTART BUTTON ── */
.restart-wrap > div[data-testid="stButton"] > button {
    background:linear-gradient(135deg,var(--ag),#a855f7) !important;
    color:#fff !important; border:none !important; height:50px !important;
    font-size:.95rem !important; font-weight:700 !important; letter-spacing:.05em !important;
    box-shadow:0 4px 20px rgba(124,58,237,.4) !important;
}
.restart-wrap > div[data-testid="stButton"] > button:hover {
    transform:translateY(-2px) !important; box-shadow:0 8px 32px rgba(124,58,237,.6) !important;
}

/* ── SECTION TITLE ── */
.section-title {
    font-family:'Syne',sans-serif; font-weight:700; font-size:1.05rem;
    color:var(--text); margin:1.5rem 0 .75rem;
}

/* ── PERF SUMMARY CARDS ── */
.perf-grid { display:grid; grid-template-columns:1fr 1fr; gap:.9rem; margin:.75rem 0; }
.perf-card {
    background:var(--surface); border:1px solid var(--border);
    border-radius:14px; padding:1.1rem; position:relative; overflow:hidden;
}
.perf-card::before { content:''; position:absolute; top:0;left:0;right:0; height:3px; }
.perf-card.mm::before { background:linear-gradient(90deg,var(--ax),#ff8fa3); }
.perf-card.ab::before { background:linear-gradient(90deg,var(--ao),#a0f0ff); }
.pc-algo { font-family:'Syne',sans-serif; font-size:.95rem; font-weight:700; margin-bottom:.6rem; }
.perf-card.mm .pc-algo { color:var(--ax); }
.perf-card.ab .pc-algo { color:var(--ao); }
.pc-row { display:flex; justify-content:space-between; margin-bottom:.3rem; }
.pc-label { font-family:'Space Mono',monospace; font-size:.66rem; color:var(--muted); }
.pc-val   { font-family:'Space Mono',monospace; font-size:.8rem;  font-weight:700; color:var(--text); }

.speedup-bar {
    text-align:center; padding:.65rem; border-radius:9px;
    background:rgba(124,58,237,.1); border:1px solid rgba(124,58,237,.3);
    font-family:'Space Mono',monospace; font-size:.78rem; color:#c4b5fd; margin-top:.75rem;
}

/* ── TABLE ── */
[data-testid="stDataFrame"] { border-radius:12px; overflow:hidden; }
[data-testid="stDataFrame"] table { font-family:'Space Mono',monospace !important; font-size:.75rem !important; }
[data-testid="stDataFrame"] thead tr th {
    background:var(--surface) !important; color:var(--muted) !important;
    font-size:.65rem !important; letter-spacing:.1em; text-transform:uppercase;
    border-bottom:1px solid var(--border) !important;
}
[data-testid="stDataFrame"] tbody tr td {
    background:var(--surface) !important; color:var(--text) !important;
    border-bottom:1px solid var(--border) !important;
}
[data-testid="stDataFrame"] tbody tr:last-child td { border-bottom:none !important; }

hr { border-color:var(--border) !important; margin:1.4rem 0 !important; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
#  CONSTANTS
# ─────────────────────────────────────────────────────────────────────────────
SYMBOLS = {"X": "✕", "O": "◯", "": "·"}


# ─────────────────────────────────────────────────────────────────────────────
#  HEADER
# ─────────────────────────────────────────────────────────────────────────────
st.markdown('<h1 class="hero-title">TIC · TAC · TOE</h1>', unsafe_allow_html=True)
st.markdown('<p class="hero-sub">Minimax AI · Alpha-Beta Pruning · Python + Streamlit</p>', unsafe_allow_html=True)

st.markdown("""
<div class="legend">
  <div class="legend-item"><div class="dot dot-x"></div>You (X)</div>
  <div class="legend-item"><div class="dot dot-o"></div>AI  (O)</div>
</div>""", unsafe_allow_html=True)

# ── Scoreboard ────────────────────────────────────────────────────────────────
ss = st.session_state
st.markdown(f"""
<div class="scoreboard">
  <div class="score-pill you">✕ &nbsp; {ss.score_you}</div>
  <div class="score-pill draw">⊘ &nbsp; {ss.score_draw}</div>
  <div class="score-pill ai">◯ &nbsp; {ss.score_ai}</div>
</div>""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
#  STATUS BANNER
# ─────────────────────────────────────────────────────────────────────────────
if not ss.game_over:
    cls, txt = "s-play", "🎮 Your turn — place X"
elif ss.winner == "X":
    cls, txt = "s-you",  "🎉 You Win!"
elif ss.winner == "O":
    cls, txt = "s-ai",   "🤖 AI Wins!"
else:
    cls, txt = "s-draw",  "🤝 It's a Draw!"

st.markdown(f'<div class="status-banner {cls}">{txt}</div>', unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
#  BOARD
# ─────────────────────────────────────────────────────────────────────────────
board = ss.board

for row in range(3):
    cols = st.columns(3, gap="small")
    for col in range(3):
        idx      = row * 3 + col
        cell     = board[idx]
        label    = SYMBOLS.get(cell, "·")
        disabled = (cell != "") or ss.game_over
        cell_cls = "cell-x" if cell == "X" else ("cell-o" if cell == "O" else "")

        with cols[col]:
            st.markdown(f'<div class="{cell_cls}">', unsafe_allow_html=True)
            clicked = st.button(label, key=f"cell_{idx}",
                                disabled=disabled, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

            if clicked and not ss.game_over and cell == "":
                # ── Human move ───────────────────────────────────────────
                board[idx] = "X"
                result = check_winner(board)

                if result:
                    ss.winner    = result
                    ss.game_over = True
                    ss.win_cells = get_winning_cells(board)
                    record_result(result)
                else:
                    # ── AI move ──────────────────────────────────────────
                    perf = get_ai_move(board)
                    move = perf["move"]
                    if move != -1:
                        board[move]    = "O"
                        ss.ai_last_move = move
                        record_perf(perf)       # saves to session state + history

                        result = check_winner(board)
                        if result:
                            ss.winner    = result
                            ss.game_over = True
                            ss.win_cells = get_winning_cells(board)
                            record_result(result)

                st.rerun()


# ─────────────────────────────────────────────────────────────────────────────
#  RESTART BUTTON
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
_, mid, _ = st.columns([1, 2, 1])
with mid:
    st.markdown('<div class="restart-wrap">', unsafe_allow_html=True)
    if st.button("↺  New Game", key="restart", use_container_width=True):
        reset_board()
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

st.markdown("<hr>", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
#  PERFORMANCE COMPARISON — LATEST MOVE CARDS
# ─────────────────────────────────────────────────────────────────────────────
st.markdown('<p class="section-title">📊 Algorithm Performance — Last Move</p>', unsafe_allow_html=True)

perf = ss.perf

if perf is None:
    st.markdown(
        '<p style="font-family:\'Space Mono\',monospace;font-size:.78rem;'
        'color:#64748b;text-align:center;padding:.5rem 0;">'
        'Make your first move to see live performance data.</p>',
        unsafe_allow_html=True
    )
else:
    st.markdown(f"""
    <div class="perf-grid">
      <div class="perf-card mm">
        <div class="pc-algo">Minimax</div>
        <div class="pc-row">
          <span class="pc-label">Nodes Explored</span>
          <span class="pc-val">{perf['mm_nodes']:,}</span>
        </div>
        <div class="pc-row">
          <span class="pc-label">Time Elapsed</span>
          <span class="pc-val">{perf['mm_time_ms']:.3f} ms</span>
        </div>
      </div>
      <div class="perf-card ab">
        <div class="pc-algo">Alpha-Beta</div>
        <div class="pc-row">
          <span class="pc-label">Nodes Explored</span>
          <span class="pc-val">{perf['ab_nodes']:,}</span>
        </div>
        <div class="pc-row">
          <span class="pc-label">Time Elapsed</span>
          <span class="pc-val">{perf['ab_time_ms']:.3f} ms</span>
        </div>
      </div>
    </div>
    <div class="speedup-bar">
      ⚡ Alpha-Beta pruned <strong>{perf['pct_pruned']:.0f}%</strong> of nodes
      &nbsp;·&nbsp; <strong>{perf['speedup_n']:.1f}×</strong> fewer evaluations
    </div>
    """, unsafe_allow_html=True)

st.markdown("<hr>", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
#  PERFORMANCE COMPARISON — FULL HISTORY TABLE
# ─────────────────────────────────────────────────────────────────────────────
st.markdown('<p class="section-title">📋 Full Comparison Table — All Moves</p>', unsafe_allow_html=True)

history = ss.perf_history

if not history:
    st.markdown(
        '<p style="font-family:\'Space Mono\',monospace;font-size:.78rem;'
        'color:#64748b;text-align:center;padding:.5rem 0;">'
        'No moves yet — play a game to populate the table.</p>',
        unsafe_allow_html=True
    )
else:
    df = pd.DataFrame(history)

    # ── Rename columns to be human-readable ─────────────────────────────────
    df = df.rename(columns={
        "Move #"      : "Move",
        "mm_nodes"    : "MM Nodes",
        "mm_time_ms"  : "MM Time (ms)",
        "ab_nodes"    : "AB Nodes",
        "ab_time_ms"  : "AB Time (ms)",
        "nodes_saved" : "Nodes Saved",
        "pct_pruned"  : "Pruned %",
        "speedup_n"   : "Speedup (×)",
    })

    # ── Format floats ────────────────────────────────────────────────────────
    df["MM Time (ms)"] = df["MM Time (ms)"].map("{:.3f}".format)
    df["AB Time (ms)"] = df["AB Time (ms)"].map("{:.3f}".format)
    df["Pruned %"]     = df["Pruned %"].map("{:.1f}".format)
    df["Speedup (×)"]  = df["Speedup (×)"].map("{:.1f}".format)

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
    )

    # ── Summary totals row below the table ──────────────────────────────────
    total_mm = sum(r["mm_nodes"]   for r in history)
    total_ab = sum(r["ab_nodes"]   for r in history)
    saved    = total_mm - total_ab
    avg_prune = sum(r["pct_pruned"] for r in history) / len(history)

    st.markdown(f"""
    <div class="speedup-bar" style="margin-top:.6rem;">
      Total across all moves — MM: <strong>{total_mm:,}</strong> nodes &nbsp;|&nbsp;
      AB: <strong>{total_ab:,}</strong> nodes &nbsp;|&nbsp;
      Saved: <strong>{saved:,}</strong> &nbsp;|&nbsp;
      Avg pruned: <strong>{avg_prune:.0f}%</strong>
    </div>
    """, unsafe_allow_html=True)
