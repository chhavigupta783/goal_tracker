"""
Goal & Life Tracker — Expedition/Explorer Theme
MongoDB Atlas persistence | Streamlit frontend
"""

import os
import json
import datetime
import uuid
import streamlit as st
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError

# ─────────────────────────── PAGE CONFIG ──────────────────────────────────────
st.set_page_config(
    page_title="⛰ Goal & Life Tracker",
    page_icon="⛰",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────── CUSTOM CSS ───────────────────────────────────────
st.markdown("""
<style>
/* ═══════════════════════════════════════════════════════════════
   DARK STORYBOOK & CAMPFIRE ADVENTURE THEME
   Deep obsidian canvas · Firelight glows · Ember animations
   ═══════════════════════════════════════════════════════════════ */

@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@400;600;700&family=Raleway:wght@300;400;500;600;700&family=Crimson+Text:ital,wght@0,400;0,600;1,400&display=swap');

/* ── Keyframe Animations ──────────────────────────────────── */
@keyframes ember-pulse {
  0%,100% { opacity:.55; transform: scale(1);    }
  50%      { opacity:.9;  transform: scale(1.04); }
}
@keyframes fire-border {
  0%,100% { box-shadow: 0 0 8px 1px rgba(255,107,43,.18), 0 4px 24px rgba(0,0,0,.55); }
  50%      { box-shadow: 0 0 18px 4px rgba(255,158,44,.28), 0 6px 32px rgba(0,0,0,.65); }
}
@keyframes glow-rise {
  0%   { text-shadow: 0 0 10px rgba(245,158,11,.2);  }
  50%  { text-shadow: 0 0 28px rgba(245,158,11,.55), 0 0 50px rgba(255,107,43,.2); }
  100% { text-shadow: 0 0 10px rgba(245,158,11,.2);  }
}
@keyframes shimmer-top {
  0%   { background-position: -200% 0; }
  100% { background-position:  200% 0; }
}
@keyframes float-up {
  0%,100% { transform: translateY(0px);  }
  50%      { transform: translateY(-3px); }
}

/* ── Root palette — Storybook × Obsidian × Firelight ─────── */
:root {
  --canvas:        #07090d;
  --canvas-2:      #0c1018;
  --canvas-3:      #101620;
  --bg-input:      #090d14;
  --fire:          #ff6b2b;
  --ember:         #ff9e2c;
  --amber:         #f59e0b;
  --amber-pale:    #fde68a;
  --emerald:       #22c55e;
  --emerald-glow:  rgba(34,197,94,.4);
  --text-bright:   #f3efe6;
  --text-main:     #dde3dc;
  --text-sub:      #8fa896;
  --text-muted:    #4a6155;
  --border-fire:   rgba(255,107,43,.22);
  --border-dim:    rgba(255,158,44,.1);
  --active-glow:   0 0 16px 4px #22c55e, 0 0 36px 10px rgba(34,197,94,.3);
}

/* ── Global canvas ────────────────────────────────────────── */
html, body, .stApp {
  background:
    radial-gradient(ellipse 80% 50% at 10% 0%,   rgba(255,107,43,.04) 0%, transparent 60%),
    radial-gradient(ellipse 60% 40% at 90% 100%,  rgba(245,158,11,.05) 0%, transparent 60%),
    linear-gradient(170deg, #0a0e18 0%, #07090d 50%, #0a0c10 100%) !important;
  color: var(--text-main) !important;
  font-family: 'Raleway', sans-serif !important;
  min-height: 100vh;
}

/* ── Streamlit chrome ─────────────────────────────────────── */
#MainMenu, footer, header { visibility: hidden !important; }
.block-container { padding: 1.8rem 2.4rem 3rem !important; max-width: 1320px !important; }

/* ── Headings ────────────────────────────────────────────── */
h1 {
  font-family: 'Cinzel', serif !important;
  color: var(--amber-pale) !important;
  font-size: 2.05rem !important;
  letter-spacing: .08rem !important;
  animation: glow-rise 4s ease-in-out infinite !important;
}
h2 {
  font-family: 'Cinzel', serif !important;
  color: var(--amber) !important;
  font-size: 1.5rem !important;
  text-shadow: 0 0 20px rgba(245,158,11,.3) !important;
}
h3 { font-family: 'Cinzel', serif !important; color: var(--ember) !important; }

/* ── Buttons — firelight ─────────────────────────────────── */
.stButton > button {
  background: linear-gradient(135deg, #1a1208 0%, #0e0d16 100%) !important;
  color: var(--amber) !important;
  border: 1px solid rgba(245,158,11,.4) !important;
  border-radius: 9px !important;
  font-family: 'Raleway', sans-serif !important;
  font-weight: 700 !important;
  font-size: .84rem !important;
  letter-spacing: .03rem !important;
  transition: all .22s cubic-bezier(.4,0,.2,1) !important;
  padding: .42rem 1.1rem !important;
  box-shadow: 0 2px 10px rgba(0,0,0,.5) !important;
}
.stButton > button:hover {
  background: linear-gradient(135deg, #2a1e0a 0%, #1a1420 100%) !important;
  box-shadow: 0 0 16px rgba(255,107,43,.35), 0 4px 20px rgba(0,0,0,.6) !important;
  border-color: var(--fire) !important;
  transform: translateY(-2px) !important;
  color: var(--amber-pale) !important;
}
.stButton > button:active { transform: translateY(0) !important; }

/* ── Inputs ──────────────────────────────────────────────── */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stSelectbox > div > div > div {
  background-color: var(--bg-input) !important;
  color: var(--text-bright) !important;
  border: 1px solid rgba(255,107,43,.18) !important;
  border-radius: 9px !important;
  font-family: 'Raleway', sans-serif !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
  border-color: rgba(255,158,44,.55) !important;
  box-shadow: 0 0 0 2px rgba(255,107,43,.12) !important;
}

/* ── Checkbox ────────────────────────────────────────────── */
.stCheckbox > label { color: var(--text-main) !important; font-size: .9rem !important; }

/* ════════════════════════════════════════════════════════════
   STORYBOOK DASHBOARD CARD — base layer
   ════════════════════════════════════════════════════════════ */
.dash-card {
  border-radius: 18px;
  padding: 1.25rem 1.4rem 1rem;
  margin-bottom: .9rem;
  min-height: 165px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  position: relative;
  overflow: hidden;
  transition:
    transform .28s cubic-bezier(.4,0,.2,1),
    box-shadow .28s cubic-bezier(.4,0,.2,1),
    border-color .28s ease;
  animation: fire-border 5s ease-in-out infinite;
}
/* Top shimmer line */
.dash-card::before {
  content: '';
  position: absolute;
  top: 0; left: -100%; right: -100%;
  height: 1px;
  background: linear-gradient(90deg, transparent 0%, var(--fire) 40%, var(--ember) 60%, transparent 100%);
  background-size: 200% 100%;
  animation: shimmer-top 4s linear infinite;
  opacity: .55;
}
/* Inner ember orb */
.dash-card::after {
  content: '';
  position: absolute;
  bottom: -30px; right: -30px;
  width: 90px; height: 90px;
  border-radius: 50%;
  opacity: .07;
  animation: ember-pulse 4s ease-in-out infinite;
  pointer-events: none;
}
.dash-card:hover {
  transform: translateY(-5px) !important;
}
.dash-card.active-year {
  border-color: var(--emerald) !important;
  box-shadow: var(--active-glow) !important;
}
.dash-card.active-year::before {
  background: linear-gradient(90deg, transparent, var(--emerald), transparent) !important;
  animation: none !important;
  opacity: 1 !important;
}

/* ── Per-card themes ─────────────────────────────────────── */

/* Year 1 — Awakening / Roots */
.card-y1 {
  background: linear-gradient(145deg, #061a10 0%, #091a0f 55%, #0a1a1a 100%);
  border: 1px solid rgba(52,197,94,.2);
  box-shadow: 0 4px 24px rgba(0,0,0,.55), inset 0 1px 0 rgba(52,197,94,.08);
}
.card-y1::after { background: radial-gradient(circle, #22c55e, transparent); }
.card-y1:hover  { box-shadow: 0 10px 36px rgba(52,197,94,.18), 0 4px 16px rgba(0,0,0,.7); border-color: rgba(52,197,94,.55); }

/* Year 2 — Trailblazer / Momentum */
.card-y2 {
  background: linear-gradient(145deg, #061616 0%, #0a1a1a 50%, #0d1a14 100%);
  border: 1px solid rgba(20,184,166,.22);
  box-shadow: 0 4px 24px rgba(0,0,0,.55), inset 0 1px 0 rgba(20,184,166,.08);
}
.card-y2::after { background: radial-gradient(circle, #14b8a6, transparent); }
.card-y2:hover  { box-shadow: 0 10px 36px rgba(20,184,166,.2), 0 4px 16px rgba(0,0,0,.7); border-color: rgba(20,184,166,.5); }

/* Year 3 — Forge / Ascent */
.card-y3 {
  background: linear-gradient(145deg, #1a0e04 0%, #1a1004 55%, #140e06 100%);
  border: 1px solid rgba(245,158,11,.22);
  box-shadow: 0 4px 24px rgba(0,0,0,.55), inset 0 1px 0 rgba(245,158,11,.1);
}
.card-y3::after { background: radial-gradient(circle, #f59e0b, transparent); }
.card-y3:hover  { box-shadow: 0 10px 36px rgba(255,107,43,.2), 0 4px 16px rgba(0,0,0,.7); border-color: rgba(245,158,11,.55); }

/* Year 4 — Summit / Horizon */
.card-y4 {
  background: linear-gradient(145deg, #0c0a1e 0%, #100e22 55%, #120c18 100%);
  border: 1px solid rgba(167,139,250,.22);
  box-shadow: 0 4px 24px rgba(0,0,0,.55), inset 0 1px 0 rgba(167,139,250,.08);
}
.card-y4::after { background: radial-gradient(circle, #a78bfa, transparent); }
.card-y4:hover  { box-shadow: 0 10px 36px rgba(167,139,250,.2), 0 4px 16px rgba(0,0,0,.7); border-color: rgba(167,139,250,.55); }

/* Events — Chronicle of Dates */
.card-events {
  background: linear-gradient(145deg, #060e1a 0%, #0a1020 55%, #0c1018 100%);
  border: 1px solid rgba(96,165,250,.2);
  box-shadow: 0 4px 24px rgba(0,0,0,.55), inset 0 1px 0 rgba(96,165,250,.07);
}
.card-events::after { background: radial-gradient(circle, #60a5fa, transparent); }
.card-events:hover  { box-shadow: 0 10px 36px rgba(96,165,250,.18), 0 4px 16px rgba(0,0,0,.7); border-color: rgba(96,165,250,.5); }

/* Daily Task — Daily Rituals & Quests */
.card-daily {
  background: linear-gradient(145deg, #061410 0%, #081a12 55%, #061212 100%);
  border: 1px solid rgba(52,211,153,.2);
  box-shadow: 0 4px 24px rgba(0,0,0,.55), inset 0 1px 0 rgba(52,211,153,.07);
}
.card-daily::after { background: radial-gradient(circle, #34d399, transparent); }
.card-daily:hover  { box-shadow: 0 10px 36px rgba(52,211,153,.18), 0 4px 16px rgba(0,0,0,.7); border-color: rgba(52,211,153,.5); }

/* Startup — Foundry & Launchpad */
.card-startup {
  background: linear-gradient(145deg, #1a0c06 0%, #1c1006 55%, #140c08 100%);
  border: 1px solid rgba(251,146,60,.22);
  box-shadow: 0 4px 24px rgba(0,0,0,.55), inset 0 1px 0 rgba(251,146,60,.09);
}
.card-startup::after { background: radial-gradient(circle, #fb923c, transparent); }
.card-startup:hover  { box-shadow: 0 10px 36px rgba(251,146,60,.22), 0 4px 16px rgba(0,0,0,.7); border-color: rgba(251,146,60,.55); }

/* Ideas — Spark & Ember Vault */
.card-ideas {
  background: linear-gradient(145deg, #160e04 0%, #1a1204 55%, #160e02 100%);
  border: 1px solid rgba(250,204,21,.2);
  box-shadow: 0 4px 24px rgba(0,0,0,.55), inset 0 1px 0 rgba(250,204,21,.08);
}
.card-ideas::after { background: radial-gradient(circle, #facc15, transparent); }
.card-ideas:hover  { box-shadow: 0 10px 36px rgba(250,204,21,.18), 0 4px 16px rgba(0,0,0,.7); border-color: rgba(250,204,21,.5); }

/* Personal Space — Mirror of Life */
.card-personal {
  background: linear-gradient(145deg, #100818 0%, #140a1e 55%, #0e0814 100%);
  border: 1px solid rgba(216,180,254,.18);
  box-shadow: 0 4px 24px rgba(0,0,0,.55), inset 0 1px 0 rgba(216,180,254,.07);
}
.card-personal::after { background: radial-gradient(circle, #d8b4fe, transparent); }
.card-personal:hover  { box-shadow: 0 10px 36px rgba(216,180,254,.16), 0 4px 16px rgba(0,0,0,.7); border-color: rgba(216,180,254,.45); }

/* Govt Exam — Citadel & Trials */
.card-govt {
  background: linear-gradient(145deg, #0a0618 0%, #0c0818 55%, #0e0810 100%);
  border: 1px solid rgba(239,68,68,.2);
  box-shadow: 0 4px 24px rgba(0,0,0,.55), inset 0 1px 0 rgba(239,68,68,.07);
}
.card-govt::after { background: radial-gradient(circle, #ef4444, transparent); }
.card-govt:hover  { box-shadow: 0 10px 36px rgba(239,68,68,.18), 0 4px 16px rgba(0,0,0,.7); border-color: rgba(239,68,68,.5); }

/* Cashflow — Treasure & Flow */
.card-cash {
  background: linear-gradient(145deg, #061410 0%, #081a0c 55%, #0a1a10 100%);
  border: 1px solid rgba(74,222,128,.2);
  box-shadow: 0 4px 24px rgba(0,0,0,.55), inset 0 1px 0 rgba(74,222,128,.08);
}
.card-cash::after { background: radial-gradient(circle, #4ade80, transparent); }
.card-cash:hover  { box-shadow: 0 10px 36px rgba(74,222,128,.18), 0 4px 16px rgba(0,0,0,.7); border-color: rgba(74,222,128,.5); }

/* Thought Box — Whispers & Reflections */
.card-thought {
  background: linear-gradient(145deg, #0e0818 0%, #120c20 55%, #100a16 100%);
  border: 1px solid rgba(251,191,36,.18);
  box-shadow: 0 4px 24px rgba(0,0,0,.55), inset 0 1px 0 rgba(251,191,36,.07);
}
.card-thought::after { background: radial-gradient(circle, #fbbf24, transparent); }
.card-thought:hover  { box-shadow: 0 10px 36px rgba(251,191,36,.16), 0 4px 16px rgba(0,0,0,.7); border-color: rgba(251,191,36,.45); }

/* ── Card text styles ────────────────────────────────────── */
.card-title {
  font-family: 'Cinzel', serif;
  color: var(--amber-pale);
  font-size: .98rem;
  font-weight: 700;
  margin-bottom: .28rem;
  line-height: 1.35;
  text-shadow: 0 0 12px rgba(245,158,11,.2);
}
.card-chapter {
  font-family: 'Crimson Text', serif;
  font-style: italic;
  font-size: .78rem;
  letter-spacing: .04rem;
  margin-bottom: .3rem;
  opacity: .75;
}
.card-icon {
  font-size: 1.9rem;
  margin-bottom: .3rem;
  display: block;
  animation: float-up 5s ease-in-out infinite;
}
.card-desc {
  font-size: .76rem;
  margin-top: .22rem;
  letter-spacing: .02rem;
  opacity: .6;
}

/* ── Active badge ────────────────────────────────────────── */
.active-badge {
  display: inline-block;
  background: var(--emerald);
  color: #030f07;
  font-size: .62rem;
  font-weight: 800;
  border-radius: 20px;
  padding: 2px 9px;
  margin-left: 8px;
  vertical-align: middle;
  letter-spacing: .04rem;
  box-shadow: 0 0 10px var(--emerald-glow);
}

/* ════════════════════════════════════════════════════════════
   LOCK SCREEN
   ════════════════════════════════════════════════════════════ */
.lock-wrap {
  display: flex; flex-direction: column;
  align-items: center; justify-content: center;
  min-height: 82vh; gap: 1.5rem;
}
.lock-title {
  font-family: 'Cinzel', serif;
  font-size: 2.7rem;
  color: var(--amber-pale);
  text-align: center;
  letter-spacing: .22rem;
  animation: glow-rise 4s ease-in-out infinite;
}
.lock-subtitle {
  color: var(--text-sub);
  font-family: 'Crimson Text', serif;
  font-style: italic;
  font-size: 1.05rem;
  text-align: center;
  letter-spacing: .06rem;
}
.lock-ornament {
  font-size: 5rem;
  filter: drop-shadow(0 0 20px rgba(255,107,43,.5));
  animation: float-up 4s ease-in-out infinite;
}

/* ════════════════════════════════════════════════════════════
   SECTION TITLE
   ════════════════════════════════════════════════════════════ */
.section-title {
  font-family: 'Cinzel', serif;
  color: var(--ember);
  font-size: 1.0rem;
  border-bottom: 1px solid rgba(255,107,43,.18);
  padding-bottom: .45rem;
  margin: 1.5rem 0 1rem 0;
  letter-spacing: .06rem;
  text-shadow: 0 0 14px rgba(255,158,44,.25);
}

/* ════════════════════════════════════════════════════════════
   ITEM ROW
   ════════════════════════════════════════════════════════════ */
.item-row {
  background: linear-gradient(135deg, #0a0e14 0%, #090c14 100%);
  border: 1px solid rgba(255,107,43,.12);
  border-left: 2px solid rgba(255,158,44,.35);
  border-radius: 10px;
  padding: .65rem 1.1rem;
  margin-bottom: .5rem;
  color: var(--text-bright);
  font-size: .91rem;
  transition: border-color .2s ease, box-shadow .2s ease;
}
.item-row:hover {
  border-color: rgba(255,158,44,.45);
  box-shadow: 0 2px 14px rgba(255,107,43,.1);
}

/* ════════════════════════════════════════════════════════════
   ROADMAP
   ════════════════════════════════════════════════════════════ */
.roadmap-node {
  background: linear-gradient(135deg, #0e0e1a, #0a1012);
  border: 2px solid rgba(245,158,11,.35);
  border-radius: 13px;
  padding: 1.1rem 1.5rem;
  position: relative;
  margin-left: 2.2rem;
  box-shadow: 0 4px 20px rgba(0,0,0,.5), 0 0 10px rgba(255,107,43,.06);
}
.roadmap-line {
  width: 4px; height: 44px;
  background: linear-gradient(to bottom, var(--fire), var(--amber));
  margin-left: 2.6rem;
  border-radius: 2px;
  opacity: .6;
}
.roadmap-dot {
  width: 17px; height: 17px;
  border-radius: 50%;
  background: var(--ember);
  position: absolute; left: -2.25rem; top: 1.15rem;
  box-shadow: 0 0 12px var(--fire);
}

/* ════════════════════════════════════════════════════════════
   COMPARISON BOX
   ════════════════════════════════════════════════════════════ */
.compare-wrap {
  background: linear-gradient(135deg, #0a0c16, #090d14);
  border: 1px solid rgba(216,180,254,.12);
  border-radius: 13px;
  padding: 1.1rem 1.2rem;
  margin-bottom: 1.1rem;
  box-shadow: 0 4px 20px rgba(0,0,0,.45);
}
.compare-heading {
  font-family: 'Cinzel', serif;
  color: var(--amber-pale);
  font-size: 1rem;
  margin-bottom: .65rem;
  text-align: center;
  letter-spacing: .04rem;
}
.divider-v {
  border-left: 1px solid rgba(255,107,43,.18);
  min-height: 70px;
  margin: 0 .4rem;
}

/* ════════════════════════════════════════════════════════════
   THOUGHT CARD
   ════════════════════════════════════════════════════════════ */
.thought-card {
  background: linear-gradient(135deg, #0e0818, #0c0a1a);
  border: 1px solid rgba(251,191,36,.12);
  border-left: 3px solid rgba(251,191,36,.5);
  border-radius: 11px;
  padding: .78rem 1.2rem;
  margin-bottom: .6rem;
  color: var(--text-bright);
  font-family: 'Crimson Text', serif;
  font-size: 1rem;
  line-height: 1.65;
  transition: border-color .2s ease, box-shadow .2s ease;
}
.thought-card:hover {
  border-color: rgba(251,191,36,.4);
  box-shadow: 0 4px 20px rgba(251,191,36,.1);
}

/* ════════════════════════════════════════════════════════════
   MISC COMPONENTS
   ════════════════════════════════════════════════════════════ */
.stAlert {
  background: #0a0d14 !important;
  border-color: rgba(255,107,43,.18) !important;
  border-radius: 10px !important;
  color: var(--text-main) !important;
}
.stDateInput input, .stTimeInput input {
  background: var(--bg-input) !important;
  color: var(--text-bright) !important;
  border: 1px solid rgba(255,107,43,.18) !important;
  border-radius: 9px !important;
}
.stRadio > label { color: var(--text-sub) !important; }
.stRadio [data-testid="stMarkdownContainer"] p { color: var(--text-sub) !important; }

details {
  background: #090c14 !important;
  border: 1px solid rgba(255,107,43,.14) !important;
  border-radius: 10px !important;
  padding: .2rem .5rem !important;
}
details > summary {
  color: var(--amber) !important;
  font-family: 'Cinzel', serif !important;
  font-size: .93rem !important;
  letter-spacing: .04rem !important;
}
hr { border-color: rgba(255,107,43,.12) !important; }

::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: var(--canvas); }
::-webkit-scrollbar-thumb { background: rgba(255,107,43,.2); border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: rgba(255,158,44,.4); }

.stDownloadButton > button {
  background: linear-gradient(135deg, #061a10, #060e1a) !important;
  color: #4ade80 !important;
  border: 1px solid rgba(74,222,128,.35) !important;
  border-radius: 9px !important;
  font-weight: 700 !important;
}

/* Sub-page form wrappers */
[data-testid="stForm"] {
  background: rgba(10,12,20,.7) !important;
  border: 1px solid rgba(255,107,43,.12) !important;
  border-radius: 12px !important;
  padding: .8rem !important;
}

</style>
""", unsafe_allow_html=True)


# ─────────────────────────── MONGODB CONNECTION ───────────────────────────────
@st.cache_resource(show_spinner=False)
def get_db():
    uri = None
    # 1) Streamlit secrets
    try:
        uri = st.secrets["MONGO_URI"]
    except Exception:
        pass
    # 2) Environment variable
    if not uri:
        uri = os.environ.get("MONGO_URI", "")
    if not uri:
        return None, "MONGO_URI not set"
    try:
        client = MongoClient(uri, serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
        db = client["goal_life_tracker"]
        return db, None
    except (ConnectionFailure, ServerSelectionTimeoutError) as e:
        return None, str(e)


def db():
    """Return db handle; show error UI + stop if unavailable."""
    database, err = get_db()
    if database is None:
        st.error(
            "🔌 **MongoDB not connected.**\n\n"
            f"Reason: `{err}`\n\n"
            "**How to fix:** Set your `MONGO_URI` environment variable (or Streamlit secret) "
            "to your MongoDB Atlas connection string, then restart the app.\n\n"
            "Example format: `mongodb+srv://user:password@cluster.mongodb.net/`"
        )
        st.stop()
    return database


# ─────────────────────────── HELPERS ──────────────────────────────────────────
def new_id():
    return str(uuid.uuid4())


def col(name):
    return db()[name]


# ══ Generic list helpers ══════════════════════════════════════════════════════
def get_list(collection_name, filter_q=None):
    q = filter_q or {}
    return list(col(collection_name).find(q, {"_id": 0}))


def insert_doc(collection_name, doc):
    col(collection_name).insert_one(doc)


def update_doc(collection_name, doc_id, update_fields):
    col(collection_name).update_one({"id": doc_id}, {"$set": update_fields})


def delete_doc(collection_name, doc_id):
    col(collection_name).delete_one({"id": doc_id})


# ══ Settings helpers ══════════════════════════════════════════════════════════
def get_setting(key, default=None):
    doc = col("settings").find_one({"key": key}, {"_id": 0})
    return doc["value"] if doc else default


def set_setting(key, value):
    col("settings").update_one({"key": key}, {"$set": {"value": value}}, upsert=True)


# ─────────────────────────── BACKUP / RESTORE ─────────────────────────────────
COLLECTIONS = [
    "settings", "year_goals", "year_interests", "year_achievements",
    "events", "daily_tasks", "startup_milestones",
    "ideas", "comparisons", "govt_exams", "cashflow_items", "thoughts",
]


def export_all():
    data = {}
    for c in COLLECTIONS:
        docs = list(col(c).find({}, {"_id": 0}))
        data[c] = docs
    return json.dumps(data, indent=2, default=str)


def import_all(json_str):
    data = json.loads(json_str)
    for c in COLLECTIONS:
        if c in data:
            col(c).delete_many({})
            if data[c]:
                col(c).insert_many(data[c])


# ─────────────────────────── PASSWORD LOCK ────────────────────────────────────
PASSWORD = "51027"


def show_lock_screen():
    st.markdown("""
    <div class="lock-wrap">
      <div class="lock-ornament">🔥</div>
      <div class="lock-title">GOAL &amp; LIFE TRACKER</div>
      <div class="lock-subtitle">📖 A Dark Storybook of Your Expedition</div>
      <div class="lock-subtitle" style="font-size:.88rem; margin-top:-.5rem; opacity:.65;">
          Speak the passphrase to enter your campfire
      </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1.2, 1])
    with col2:
        pwd = st.text_input(
            "🔑 Passphrase",
            type="password",
            placeholder="Enter passphrase…",
            key="lock_input",
        )
        if st.button("🚀 Unlock Expedition", use_container_width=True):
            if pwd == PASSWORD:
                st.session_state["unlocked"] = True
                st.rerun()
            else:
                st.error("❌ Incorrect passphrase. Try again.")


# ─────────────────────────── HOME PAGE ────────────────────────────────────────
def show_home():
    # ── Top bar ──────────────────────────────────────────────────────────────
    hc1, hc2 = st.columns([6, 1])
    with hc1:
        st.markdown(
            "<h1 style='margin-bottom:0;'>⛰️ Goal &amp; Life Tracker</h1>"
            "<p style='color:#8fa896; font-family:\"Crimson Text\",serif; font-style:italic;"
            " font-size:1.05rem; margin-top:.15rem; letter-spacing:.04rem;'>"
            "🧭 A Dark Storybook of Your Expedition</p>",
            unsafe_allow_html=True,
        )
    with hc2:
        if st.button("🔒 Lock App"):
            st.session_state["unlocked"] = False
            st.rerun()

    st.divider()

    # ── Backup bar ────────────────────────────────────────────────────────────
    with st.expander("💾 Backup & Restore Data", expanded=False):
        bc1, bc2 = st.columns(2)
        with bc1:
            if st.button("📤 Export JSON Backup", use_container_width=True):
                payload = export_all()
                st.download_button(
                    label="⬇️ Download backup.json",
                    data=payload,
                    file_name=f"goal_tracker_backup_{datetime.date.today()}.json",
                    mime="application/json",
                    use_container_width=True,
                )
        with bc2:
            uploaded = st.file_uploader("📥 Import JSON Backup", type="json", key="import_file")
            if uploaded:
                if st.button("🔄 Restore from File", use_container_width=True):
                    try:
                        import_all(uploaded.read().decode())
                        st.success("✅ Data restored successfully!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Restore failed: {e}")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Active year from DB ───────────────────────────────────────────────────
    active_year = get_setting("active_year", "1st Year")
    year_labels = ["1st Year", "2nd Year", "3rd Year", "4th Year"]

    # ── Active year radio (compact) ───────────────────────────────────────────
    st.markdown("<div class='section-title'>🕯️ Select the Active Chapter</div>", unsafe_allow_html=True)
    new_active = st.radio(
        "Active Year",
        year_labels,
        index=year_labels.index(active_year) if active_year in year_labels else 0,
        horizontal=True,
        label_visibility="collapsed",
    )
    if new_active != active_year:
        set_setting("active_year", new_active)
        active_year = new_active
        st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Group A: Year cards ───────────────────────────────────────────────────
    st.markdown("<div class='section-title'>📖 The Four Chapters of Your Journey</div>", unsafe_allow_html=True)
    ya, yb, yc, yd = st.columns(4)
    year_cols = [ya, yb, yc, yd]

    # Per-year card data: (css_class, icon, chapter_label, subtitle, desc_color)
    year_card_data = [
        ("card-y1", "🌱", "Chapter I", "Awakening &amp; Roots",    "#6ee7a0"),
        ("card-y2", "🧭", "Chapter II", "Trailblazer &amp; Momentum", "#5eead4"),
        ("card-y3", "⚒️", "Chapter III", "Forge &amp; Ascent",      "#fcd34d"),
        ("card-y4", "🏔️", "Chapter IV", "Summit &amp; Horizon",     "#c4b5fd"),
    ]

    for i, yr in enumerate(year_labels):
        is_active = yr == active_year
        badge = '<span class="active-badge">● ACTIVE</span>' if is_active else ""
        css_cls, icon, chapter, subtitle, desc_col = year_card_data[i]
        # active year keeps its themed card class + active-year glow class
        card_class = f"dash-card {css_cls} active-year" if is_active else f"dash-card {css_cls}"
        with year_cols[i]:
            st.markdown(
                f"""<div class="{card_class}">
                  <span class="card-icon">{icon}</span>
                  <div class="card-chapter" style="color:{desc_col};">{chapter}</div>
                  <div class="card-title">{yr}{badge}</div>
                  <div class="card-desc" style="color:{desc_col}; opacity:.7;">{subtitle}</div>
                </div>""",
                unsafe_allow_html=True,
            )
            if st.button(f"Open {yr}", key=f"open_{yr}", use_container_width=True):
                st.session_state["page"] = f"year_{yr}"
                st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Group B: Specialized cards ────────────────────────────────────────────
    st.markdown("<div class='section-title'>🗺 Expedition Modules</div>", unsafe_allow_html=True)

    # (css_class, icon, title, chapter_label, desc, page_key, accent_color)
    spec_items = [
        ("card-events",  "🕯️",  "Registered Event Reminder", "Chronicle of Dates",
         "Deadlines &amp; sacred deadlines",   "events_page",        "#93c5fd"),
        ("card-daily",   "⚔️",  "Daily Task",                "Daily Rituals &amp; Quests",
         "Everyday action &amp; discipline",   "daily_task_page",    "#6ee7b7"),
        ("card-startup", "🔥",  "STARTUP Journey",           "Foundry &amp; Launchpad",
         "Build from zero to launch",          "startup_page",       "#fdba74"),
        ("card-ideas",   "✨",  "New Idea",                  "Spark &amp; Ember Vault",
         "Raw sparks &amp; fresh concepts",    "ideas_page",         "#fde68a"),
        ("card-personal","🪞",  "Personal Life Space",       "Mirror of Life &amp; Choices",
         "Side-by-side life comparisons",      "personal_space_page","#ddd6fe"),
        ("card-govt",    "🏛️",  "Govt Job Exam",             "Citadel &amp; Trials",
         "Exam prep &amp; discipline",         "govt_exam_page",     "#fca5a5"),
        ("card-cash",    "💎",  "Cashflow Making",           "Treasure &amp; Flow",
         "Wealth &amp; cashflow streams",      "cashflow_page",      "#86efac"),
    ]

    rows = [spec_items[:4], spec_items[4:]]
    for row in rows:
        rcols = st.columns(len(row))
        for idx, (css_cls, icon, title, chapter, desc, page_key, acc) in enumerate(row):
            with rcols[idx]:
                st.markdown(
                    f"""<div class="dash-card {css_cls}">
                      <span class="card-icon">{icon}</span>
                      <div class="card-chapter" style="color:{acc};">{chapter}</div>
                      <div class="card-title">{title}</div>
                      <div class="card-desc" style="color:{acc}; opacity:.65;">{desc}</div>
                    </div>""",
                    unsafe_allow_html=True,
                )
                if st.button("Open", key=f"open_{page_key}", use_container_width=True):
                    st.session_state["page"] = page_key
                    st.rerun()

    # ── Thought Box ───────────────────────────────────────────────────────────
    st.markdown("<br><div class='section-title'>🌙 Thought Box</div>", unsafe_allow_html=True)
    tb_col1, tb_col2, tb_col3 = st.columns([1, 2, 1])
    with tb_col2:
        st.markdown(
            """<div class="dash-card card-thought" style="min-height:130px; text-align:center;">
              <span class="card-icon">🌙</span>
              <div class="card-chapter" style="color:#fbbf24;">Whispers &amp; Reflections</div>
              <div class="card-title">Thought Box</div>
              <div class="card-desc" style="color:#fbbf24; opacity:.65;">Capture fleeting thoughts &amp; inner reflections</div>
            </div>""",
            unsafe_allow_html=True,
        )
        if st.button("Open Thought Box", key="open_thought_page", use_container_width=True):
            st.session_state["page"] = "thought_page"
            st.rerun()


# ─────────────────────────── SHARED: BACK BUTTON ──────────────────────────────
def back_home():
    if st.button("← Back to Home"):
        st.session_state["page"] = "home"
        st.rerun()


# ─────────────────────────── YEAR DETAIL PAGE ─────────────────────────────────
def show_year_page(year_label):
    # Map year label → storybook chapter info
    _chapter_map = {
        "1st Year": ("Chapter I",   "Awakening &amp; Roots",    "#6ee7a0", "🌱"),
        "2nd Year": ("Chapter II",  "Trailblazer &amp; Momentum","#5eead4", "🧭"),
        "3rd Year": ("Chapter III", "Forge &amp; Ascent",        "#fcd34d", "⚒️"),
        "4th Year": ("Chapter IV",  "Summit &amp; Horizon",      "#c4b5fd", "🏔️"),
    }
    chapter, subtitle, acc, icon = _chapter_map.get(year_label, ("", "", "#f59e0b", "📖"))
    back_home()
    st.markdown(
        f"<h2 style='margin-bottom:.1rem;'>{icon} {year_label} — {chapter}</h2>"
        f"<p style='color:{acc}; font-family:\"Crimson Text\",serif; font-style:italic;"
        f" font-size:1rem; margin-top:0; letter-spacing:.03rem;'>{subtitle}</p>",
        unsafe_allow_html=True,
    )
    st.divider()

    # ── SECTION 1: Goal and Motive ────────────────────────────────────────────
    st.markdown("<div class='section-title'>🎯 Goal and Motive of the Year</div>", unsafe_allow_html=True)

    goals = get_list("year_goals", {"year": year_label})
    for g in goals:
        gcols = st.columns([6, 1, 1])
        with gcols[0]:
            if st.session_state.get(f"edit_goal_{g['id']}"):
                new_text = st.text_input("Edit goal", value=g["text"], key=f"goal_edit_input_{g['id']}")
                if st.button("💾 Save", key=f"goal_save_{g['id']}"):
                    update_doc("year_goals", g["id"], {"text": new_text})
                    st.session_state[f"edit_goal_{g['id']}"] = False
                    st.rerun()
            else:
                st.markdown(f"<div class='item-row'>• {g['text']}</div>", unsafe_allow_html=True)
        with gcols[1]:
            if st.button("✏️", key=f"goal_edit_btn_{g['id']}"):
                st.session_state[f"edit_goal_{g['id']}"] = True
                st.rerun()
        with gcols[2]:
            if st.button("🗑️", key=f"goal_del_{g['id']}"):
                delete_doc("year_goals", g["id"])
                st.rerun()

    with st.form(key=f"add_goal_{year_label}", clear_on_submit=True):
        new_goal = st.text_input("+ Add goal / motive line", placeholder="Write a goal or motive…")
        if st.form_submit_button("➕ Add Line"):
            if new_goal.strip():
                insert_doc("year_goals", {"id": new_id(), "year": year_label, "text": new_goal.strip()})
                st.rerun()

    # ── SECTION 2: Interests Checklist ────────────────────────────────────────
    st.markdown("<br><div class='section-title'>⭐ Interests Checklist</div>", unsafe_allow_html=True)

    interests = get_list("year_interests", {"year": year_label})
    for item in interests:
        ic1, ic2, ic3 = st.columns([0.5, 5.5, 1])
        with ic1:
            checked = st.checkbox("", value=item.get("checked", False), key=f"int_chk_{item['id']}")
            if checked != item.get("checked", False):
                update_doc("year_interests", item["id"], {"checked": checked})
                st.rerun()
        with ic2:
            if st.session_state.get(f"edit_int_{item['id']}"):
                new_txt = st.text_input("Edit interest", value=item["text"], key=f"int_edit_input_{item['id']}")
                if st.button("💾", key=f"int_save_{item['id']}"):
                    update_doc("year_interests", item["id"], {"text": new_txt})
                    st.session_state[f"edit_int_{item['id']}"] = False
                    st.rerun()
            else:
                style = "text-decoration:line-through; color:var(--text-muted);" if item.get("checked") else ""
                st.markdown(f"<div class='item-row' style='{style}'>{item['text']}</div>", unsafe_allow_html=True)
        with ic3:
            bcol1, bcol2 = st.columns(2)
            with bcol1:
                if st.button("✏️", key=f"int_edit_btn_{item['id']}"):
                    st.session_state[f"edit_int_{item['id']}"] = True
                    st.rerun()
            with bcol2:
                if st.button("🗑️", key=f"int_del_{item['id']}"):
                    delete_doc("year_interests", item["id"])
                    st.rerun()

    with st.form(key=f"add_int_{year_label}", clear_on_submit=True):
        new_int = st.text_input("+ Add Interest", placeholder="e.g. Photography, Coding…")
        if st.form_submit_button("➕ Add Interest"):
            if new_int.strip():
                insert_doc("year_interests", {"id": new_id(), "year": year_label, "text": new_int.strip(), "checked": False})
                st.rerun()

    # ── SECTION 3: Year-End Achievements ──────────────────────────────────────
    st.markdown("<br><div class='section-title'>🏆 What I Achieve at the Ending of This Year</div>", unsafe_allow_html=True)

    achievements = get_list("year_achievements", {"year": year_label})
    for ach in achievements:
        ac1, ac2, ac3 = st.columns([6, 1, 1])
        with ac1:
            if st.session_state.get(f"edit_ach_{ach['id']}"):
                new_a = st.text_input("Edit achievement", value=ach["text"], key=f"ach_edit_input_{ach['id']}")
                if st.button("💾 Save", key=f"ach_save_{ach['id']}"):
                    update_doc("year_achievements", ach["id"], {"text": new_a})
                    st.session_state[f"edit_ach_{ach['id']}"] = False
                    st.rerun()
            else:
                st.markdown(f"<div class='item-row'>🏅 {ach['text']}</div>", unsafe_allow_html=True)
        with ac2:
            if st.button("✏️", key=f"ach_edit_btn_{ach['id']}"):
                st.session_state[f"edit_ach_{ach['id']}"] = True
                st.rerun()
        with ac3:
            if st.button("🗑️", key=f"ach_del_{ach['id']}"):
                delete_doc("year_achievements", ach["id"])
                st.rerun()

    with st.form(key=f"add_ach_{year_label}", clear_on_submit=True):
        new_ach = st.text_input("+ Add Achievement", placeholder="What you achieved…")
        if st.form_submit_button("➕ Add Achievement"):
            if new_ach.strip():
                insert_doc("year_achievements", {"id": new_id(), "year": year_label, "text": new_ach.strip()})
                st.rerun()


# ─────────────────────────── BOX 5: EVENTS ────────────────────────────────────
def show_events_page():
    back_home()
    st.markdown(
        "<h2>🕯️ Registered Event Reminder</h2>"
        "<p style='color:#93c5fd; font-family:\"Crimson Text\",serif; font-style:italic;"
        " font-size:1rem; margin-top:-.3rem;'>Chronicle of Dates — your sacred deadlines &amp; appointments</p>",
        unsafe_allow_html=True,
    )
    st.divider()

    # Add form
    with st.expander("➕ Add Event / Interest", expanded=False):
        with st.form("add_event_form", clear_on_submit=True):
            title = st.text_input("Event / Interest Title", placeholder="Enter title…")
            d_date = st.date_input("Deadline Date", value=datetime.date.today())
            d_time = st.time_input("Deadline Time", value=datetime.time(9, 0))
            if st.form_submit_button("➕ Add Event"):
                if title.strip():
                    insert_doc("events", {
                        "id": new_id(),
                        "title": title.strip(),
                        "date": str(d_date),
                        "time": str(d_time),
                    })
                    st.success("✅ Event added!")
                    st.rerun()

    events = get_list("events")
    events.sort(key=lambda x: (x.get("date", ""), x.get("time", "")))

    if not events:
        st.info("No events yet. Add your first event above! 📅")
        return

    for ev in events:
        is_editing = st.session_state.get(f"edit_ev_{ev['id']}", False)
        with st.container():
            if is_editing:
                ec1, ec2 = st.columns([5, 1])
                with ec1:
                    new_title = st.text_input("Title", value=ev["title"], key=f"ev_title_{ev['id']}")
                    nd = st.date_input("Date", value=datetime.date.fromisoformat(ev["date"]), key=f"ev_date_{ev['id']}")
                    nt = st.time_input("Time", value=datetime.time.fromisoformat(ev["time"]), key=f"ev_time_{ev['id']}")
                    if st.button("💾 Save Event", key=f"ev_save_{ev['id']}"):
                        update_doc("events", ev["id"], {"title": new_title, "date": str(nd), "time": str(nt)})
                        st.session_state[f"edit_ev_{ev['id']}"] = False
                        st.rerun()
                with ec2:
                    if st.button("✖ Cancel", key=f"ev_cancel_{ev['id']}"):
                        st.session_state[f"edit_ev_{ev['id']}"] = False
                        st.rerun()
            else:
                ec1, ec2, ec3 = st.columns([6, 1, 1])
                with ec1:
                    st.markdown(
                        f"<div class='item-row'>"
                        f"<b style='color:var(--amber);'>{ev['title']}</b>"
                        f"&nbsp;&nbsp;📅 {ev.get('date','?')} &nbsp;⏰ {ev.get('time','?')}"
                        f"</div>",
                        unsafe_allow_html=True,
                    )
                with ec2:
                    if st.button("✏️", key=f"ev_edit_{ev['id']}"):
                        st.session_state[f"edit_ev_{ev['id']}"] = True
                        st.rerun()
                with ec3:
                    if st.button("🗑️", key=f"ev_del_{ev['id']}"):
                        delete_doc("events", ev["id"])
                        st.rerun()


# ─────────────────────────── BOX 6: DAILY TASK ────────────────────────────────
def show_daily_task_page():
    back_home()
    st.markdown(
        "<h2>⚔️ Daily Task</h2>"
        "<p style='color:#6ee7b7; font-family:\"Crimson Text\",serif; font-style:italic;"
        " font-size:1rem; margin-top:-.3rem;'>Daily Rituals &amp; Quests — discipline forged one task at a time</p>",
        unsafe_allow_html=True,
    )
    st.divider()

    with st.form("add_task_form", clear_on_submit=True):
        new_task = st.text_input("+ Add Task", placeholder="What's your task today?")
        if st.form_submit_button("➕ Add Task"):
            if new_task.strip():
                insert_doc("daily_tasks", {"id": new_id(), "text": new_task.strip(), "done": False})
                st.rerun()

    tasks = get_list("daily_tasks")
    if not tasks:
        st.info("No tasks yet. Add your first task above! ✅")
        return

    for task in tasks:
        tc1, tc2, tc3, tc4 = st.columns([0.5, 5.5, 0.9, 0.9])
        with tc1:
            done = st.checkbox("", value=task.get("done", False), key=f"task_chk_{task['id']}")
            if done != task.get("done", False):
                update_doc("daily_tasks", task["id"], {"done": done})
                st.rerun()
        with tc2:
            if st.session_state.get(f"edit_task_{task['id']}"):
                new_txt = st.text_input("Edit task", value=task["text"], key=f"task_edit_input_{task['id']}")
                if st.button("💾", key=f"task_save_{task['id']}"):
                    update_doc("daily_tasks", task["id"], {"text": new_txt})
                    st.session_state[f"edit_task_{task['id']}"] = False
                    st.rerun()
            else:
                style = "text-decoration:line-through; color:var(--text-muted);" if task.get("done") else ""
                st.markdown(f"<div class='item-row' style='{style}'>{task['text']}</div>", unsafe_allow_html=True)
        with tc3:
            if st.button("✏️", key=f"task_edit_btn_{task['id']}"):
                st.session_state[f"edit_task_{task['id']}"] = True
                st.rerun()
        with tc4:
            if st.button("🗑️", key=f"task_del_{task['id']}"):
                delete_doc("daily_tasks", task["id"])
                st.rerun()


# ─────────────────────────── BOX 7: STARTUP JOURNEY ──────────────────────────
STATUS_COLORS = {
    "Planned":     "#e8a84c",
    "In Progress": "#3ddc84",
    "Done":        "#2aab65",
    "Blocked":     "#c0392b",
}


def show_startup_page():
    back_home()
    st.markdown(
        "<h2>🔥 STARTUP Journey Roadmap</h2>"
        "<p style='color:#fdba74; font-family:\"Crimson Text\",serif; font-style:italic;"
        " font-size:1rem; margin-top:-.3rem;'>Foundry &amp; Launchpad — build your empire milestone by milestone</p>",
        unsafe_allow_html=True,
    )
    st.divider()

    with st.expander("➕ Add Milestone", expanded=False):
        with st.form("add_milestone_form", clear_on_submit=True):
            s_title = st.text_input("Stage Title", placeholder="e.g. Idea Validation")
            s_desc  = st.text_area("Description / Notes", placeholder="Details about this stage…")
            s_status = st.selectbox("Status", ["Planned", "In Progress", "Done", "Blocked"])
            if st.form_submit_button("➕ Add Milestone"):
                if s_title.strip():
                    insert_doc("startup_milestones", {
                        "id": new_id(),
                        "title": s_title.strip(),
                        "desc": s_desc.strip(),
                        "status": s_status,
                        "order": int(datetime.datetime.utcnow().timestamp() * 1000),
                    })
                    st.rerun()

    milestones = get_list("startup_milestones")
    milestones.sort(key=lambda x: x.get("order", 0))

    if not milestones:
        st.info("No milestones yet. Chart your startup journey above! 🚀")
        return

    for idx, m in enumerate(milestones):
        color = STATUS_COLORS.get(m.get("status", "Planned"), "#e8a84c")

        if idx < len(milestones) - 1:
            st.markdown("<div class='roadmap-line'></div>", unsafe_allow_html=True)

        is_editing = st.session_state.get(f"edit_ms_{m['id']}", False)

        st.markdown(
            f"<div class='roadmap-node'>"
            f"<div class='roadmap-dot' style='background:{color};box-shadow:0 0 8px {color};'></div>",
            unsafe_allow_html=True,
        )

        if is_editing:
            mc1, mc2 = st.columns([5, 1])
            with mc1:
                nt = st.text_input("Title", value=m["title"], key=f"ms_title_{m['id']}")
                nd = st.text_area("Description", value=m.get("desc", ""), key=f"ms_desc_{m['id']}")
                ns = st.selectbox("Status", ["Planned", "In Progress", "Done", "Blocked"],
                                  index=["Planned", "In Progress", "Done", "Blocked"].index(m.get("status", "Planned")),
                                  key=f"ms_status_{m['id']}")
                if st.button("💾 Save Milestone", key=f"ms_save_{m['id']}"):
                    update_doc("startup_milestones", m["id"], {"title": nt, "desc": nd, "status": ns})
                    st.session_state[f"edit_ms_{m['id']}"] = False
                    st.rerun()
            with mc2:
                if st.button("✖ Cancel", key=f"ms_cancel_{m['id']}"):
                    st.session_state[f"edit_ms_{m['id']}"] = False
                    st.rerun()
        else:
            mc1, mc2, mc3 = st.columns([5.5, 0.9, 0.9])
            with mc1:
                st.markdown(
                    f"<b style='color:var(--amber); font-size:1rem;'>{m['title']}</b>"
                    f"&nbsp;&nbsp;<span style='background:{color}; color:#0a1812; border-radius:12px;"
                    f"padding:2px 10px; font-size:.75rem; font-weight:700;'>{m.get('status','')}</span>",
                    unsafe_allow_html=True,
                )
                if m.get("desc"):
                    st.markdown(
                        f"<p style='color:#8fa896; margin:.4rem 0 0 0; font-size:.88rem;"
                        f" font-family:\"Crimson Text\",serif; font-style:italic;'>{m['desc']}</p>",
                        unsafe_allow_html=True,
                    )
            with mc2:
                if st.button("✏️", key=f"ms_edit_btn_{m['id']}"):
                    st.session_state[f"edit_ms_{m['id']}"] = True
                    st.rerun()
            with mc3:
                if st.button("🗑️", key=f"ms_del_{m['id']}"):
                    delete_doc("startup_milestones", m["id"])
                    st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)


# ─────────────────────────── BOX 8: NEW IDEA ──────────────────────────────────
def show_ideas_page():
    back_home()
    st.markdown(
        "<h2>✨ New Idea Vault</h2>"
        "<p style='color:#fde68a; font-family:\"Crimson Text\",serif; font-style:italic;"
        " font-size:1rem; margin-top:-.3rem;'>Spark &amp; Ember Vault — every great journey began with a single spark</p>",
        unsafe_allow_html=True,
    )
    st.divider()

    with st.form("add_idea_form", clear_on_submit=True):
        idea_text = st.text_area("+ Add Idea / Interest", placeholder="Describe your idea…", height=100)
        if st.form_submit_button("➕ Add Idea"):
            if idea_text.strip():
                insert_doc("ideas", {"id": new_id(), "text": idea_text.strip()})
                st.rerun()

    ideas = get_list("ideas")
    if not ideas:
        st.info("No ideas yet. Spark your first idea above! 💡")
        return

    for idea in ideas:
        ic1, ic2, ic3 = st.columns([6, 1, 1])
        with ic1:
            if st.session_state.get(f"edit_idea_{idea['id']}"):
                new_txt = st.text_area("Edit idea", value=idea["text"], key=f"idea_edit_input_{idea['id']}", height=80)
                if st.button("💾 Save", key=f"idea_save_{idea['id']}"):
                    update_doc("ideas", idea["id"], {"text": new_txt})
                    st.session_state[f"edit_idea_{idea['id']}"] = False
                    st.rerun()
            else:
                st.markdown(
                    f"<div class='item-row' style='min-height:60px;'>💡 {idea['text']}</div>",
                    unsafe_allow_html=True,
                )
        with ic2:
            if st.button("✏️", key=f"idea_edit_btn_{idea['id']}"):
                st.session_state[f"edit_idea_{idea['id']}"] = True
                st.rerun()
        with ic3:
            if st.button("🗑️", key=f"idea_del_{idea['id']}"):
                delete_doc("ideas", idea["id"])
                st.rerun()


# ─────────────────────────── BOX 9: PERSONAL LIFE SPACE ───────────────────────
def show_personal_space_page():
    back_home()
    st.markdown(
        "<h2>🪞 Personal Life Space</h2>"
        "<p style='color:#ddd6fe; font-family:\"Crimson Text\",serif; font-style:italic;"
        " font-size:1rem; margin-top:-.3rem;'>Mirror of Life &amp; Choices — hold two paths side by side and see clearly</p>",
        unsafe_allow_html=True,
    )
    st.divider()

    with st.form("add_comparison_form", clear_on_submit=True):
        heading   = st.text_input("Comparison Box Heading", placeholder="e.g. Career vs Passion")
        left_txt  = st.text_area("Left Side", placeholder="Option A / Pros / Side A…", height=100)
        right_txt = st.text_area("Right Side", placeholder="Option B / Cons / Side B…", height=100)
        if st.form_submit_button("➕ Add Comparison Box"):
            if heading.strip():
                insert_doc("comparisons", {
                    "id": new_id(),
                    "heading": heading.strip(),
                    "left": left_txt.strip(),
                    "right": right_txt.strip(),
                })
                st.rerun()

    comps = get_list("comparisons")
    if not comps:
        st.info("No comparisons yet. Add your first box above! 🌐")
        return

    for comp in comps:
        is_editing = st.session_state.get(f"edit_comp_{comp['id']}", False)
        st.markdown("<div class='compare-wrap'>", unsafe_allow_html=True)

        if is_editing:
            st.markdown(f"<div class='compare-heading'>✏️ Editing: {comp['heading']}</div>", unsafe_allow_html=True)
            new_h = st.text_input("Heading", value=comp["heading"], key=f"comp_h_{comp['id']}")
            ccol1, _, ccol2 = st.columns([5, 0.2, 5])
            with ccol1:
                new_l = st.text_area("Left Side", value=comp.get("left", ""), key=f"comp_l_{comp['id']}", height=120)
            with ccol2:
                new_r = st.text_area("Right Side", value=comp.get("right", ""), key=f"comp_r_{comp['id']}", height=120)
            sv1, sv2 = st.columns(2)
            with sv1:
                if st.button("💾 Save", key=f"comp_save_{comp['id']}"):
                    update_doc("comparisons", comp["id"], {"heading": new_h, "left": new_l, "right": new_r})
                    st.session_state[f"edit_comp_{comp['id']}"] = False
                    st.rerun()
            with sv2:
                if st.button("✖ Cancel", key=f"comp_cancel_{comp['id']}"):
                    st.session_state[f"edit_comp_{comp['id']}"] = False
                    st.rerun()
        else:
            ch1, ch2, ch3 = st.columns([6, 1, 1])
            with ch1:
                st.markdown(f"<div class='compare-heading'>{comp['heading']}</div>", unsafe_allow_html=True)
            with ch2:
                if st.button("✏️", key=f"comp_edit_btn_{comp['id']}"):
                    st.session_state[f"edit_comp_{comp['id']}"] = True
                    st.rerun()
            with ch3:
                if st.button("🗑️", key=f"comp_del_{comp['id']}"):
                    delete_doc("comparisons", comp["id"])
                    st.rerun()

            ccol1, divider_col, ccol2 = st.columns([5, 0.1, 5])
            with ccol1:
                st.markdown(
                    f"<div style='background:#09090f; border-radius:8px; padding:.7rem 1rem;"
                    f"min-height:80px; color:var(--text-bright); font-size:.9rem;'>"
                    f"{comp.get('left','') or '<span style=\"color:var(--text-muted);\">Empty</span>'}</div>",
                    unsafe_allow_html=True,
                )
            with divider_col:
                st.markdown("<div class='divider-v'></div>", unsafe_allow_html=True)
            with ccol2:
                st.markdown(
                    f"<div style='background:#09090f; border-radius:8px; padding:.7rem 1rem;"
                    f"min-height:80px; color:var(--text-bright); font-size:.9rem;'>"
                    f"{comp.get('right','') or '<span style=\"color:var(--text-muted);\">Empty</span>'}</div>",
                    unsafe_allow_html=True,
                )

        st.markdown("</div><br>", unsafe_allow_html=True)


# ─────────────────────────── BOX 10: GOVT JOB EXAM ───────────────────────────
def show_govt_exam_page():
    back_home()
    st.markdown(
        "<h2>🏛️ Govt Job Exam Tracker</h2>"
        "<p style='color:#fca5a5; font-family:\"Crimson Text\",serif; font-style:italic;"
        " font-size:1rem; margin-top:-.3rem;'>Citadel &amp; Trials — discipline, preparation, and the reward that awaits</p>",
        unsafe_allow_html=True,
    )
    st.divider()

    with st.expander("➕ Add Exam", expanded=False):
        with st.form("add_exam_form", clear_on_submit=True):
            exam_name = st.text_input("Exam Name", placeholder="e.g. UPSC CSE, SSC CGL…")
            deadline  = st.date_input("Deadline", value=datetime.date.today())
            interest  = st.text_area("Why I Take Interest", placeholder="Your motivation…", height=80)
            profit    = st.text_area("My Profit", placeholder="What you gain from clearing this exam…", height=80)
            if st.form_submit_button("➕ Add Exam"):
                if exam_name.strip():
                    insert_doc("govt_exams", {
                        "id": new_id(),
                        "name": exam_name.strip(),
                        "deadline": str(deadline),
                        "interest": interest.strip(),
                        "profit": profit.strip(),
                    })
                    st.success("✅ Exam added!")
                    st.rerun()

    exams = get_list("govt_exams")
    exams.sort(key=lambda x: x.get("deadline", ""))

    if not exams:
        st.info("No exams tracked yet. Add your first exam above! 📋")
        return

    for exam in exams:
        is_editing = st.session_state.get(f"edit_exam_{exam['id']}", False)
        st.markdown(
            "<div style='background:#0a0d16; border:1px solid rgba(239,68,68,.18);"
            " border-radius:12px; padding:1rem 1.4rem; margin-bottom:1rem;'>",
            unsafe_allow_html=True,
        )

        if is_editing:
            ec1, ec2 = st.columns([5, 1])
            with ec1:
                new_name = st.text_input("Exam Name", value=exam["name"], key=f"ex_name_{exam['id']}")
                new_dl   = st.date_input("Deadline", value=datetime.date.fromisoformat(exam["deadline"]),
                                         key=f"ex_dl_{exam['id']}")
                new_int  = st.text_area("Why I Take Interest", value=exam.get("interest",""),
                                        key=f"ex_int_{exam['id']}", height=70)
                new_prof = st.text_area("My Profit", value=exam.get("profit",""),
                                        key=f"ex_prof_{exam['id']}", height=70)
                if st.button("💾 Save Exam", key=f"ex_save_{exam['id']}"):
                    update_doc("govt_exams", exam["id"], {
                        "name": new_name, "deadline": str(new_dl),
                        "interest": new_int, "profit": new_prof
                    })
                    st.session_state[f"edit_exam_{exam['id']}"] = False
                    st.rerun()
            with ec2:
                if st.button("✖ Cancel", key=f"ex_cancel_{exam['id']}"):
                    st.session_state[f"edit_exam_{exam['id']}"] = False
                    st.rerun()
        else:
            eh1, eh2, eh3 = st.columns([6, 1, 1])
            with eh1:
                st.markdown(
                    f"<b style='color:var(--amber); font-size:1.05rem;'>{exam['name']}</b>"
                    f"&nbsp;&nbsp;📅 <span style='color:#8fa896;'>{exam.get('deadline','?')}</span>",
                    unsafe_allow_html=True,
                )
                st.markdown(
                    f"<p style='margin:.4rem 0 .2rem 0; color:var(--text-muted); font-size:.78rem; letter-spacing:.06rem;'>WHY I TAKE INTEREST</p>"
                    f"<p style='color:var(--text-bright); font-size:.9rem; margin:0 0 .4rem 0;'>{exam.get('interest','—')}</p>"
                    f"<p style='margin:.4rem 0 .2rem 0; color:var(--text-muted); font-size:.78rem; letter-spacing:.06rem;'>MY PROFIT</p>"
                    f"<p style='color:#86efac; font-size:.9rem; margin:0;'>{exam.get('profit','—')}</p>",
                    unsafe_allow_html=True,
                )
            with eh2:
                if st.button("✏️", key=f"ex_edit_btn_{exam['id']}"):
                    st.session_state[f"edit_exam_{exam['id']}"] = True
                    st.rerun()
            with eh3:
                if st.button("🗑️", key=f"ex_del_{exam['id']}"):
                    delete_doc("govt_exams", exam["id"])
                    st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)


# ─────────────────────────── THOUGHT BOX ─────────────────────────────────────
def show_thought_page():
    back_home()
    st.markdown(
        "<h2>🌙 Thought Box</h2>"
        "<p style='color:#fbbf24; font-family:\"Crimson Text\",serif; font-style:italic;"
        " font-size:1rem; margin-top:-.3rem;'>Whispers &amp; Reflections — a quiet corner for your inner voice</p>",
        unsafe_allow_html=True,
    )
    st.divider()

    with st.form("add_thought_form", clear_on_submit=True):
        thought_text = st.text_area(
            "+ Add Thought",
            placeholder="Write your thought, reflection, or observation…",
            height=100,
        )
        if st.form_submit_button("➕ Add Thought"):
            if thought_text.strip():
                insert_doc("thoughts", {
                    "id": new_id(),
                    "text": thought_text.strip(),
                    "ts": str(datetime.datetime.now().strftime("%Y-%m-%d %H:%M")),
                })
                st.rerun()

    thoughts = get_list("thoughts")
    # Newest first
    thoughts = list(reversed(thoughts))

    if not thoughts:
        st.info("No thoughts yet. Add your first thought above! 🧠")
        return

    for thought in thoughts:
        tc1, tc2, tc3 = st.columns([6.5, 0.9, 0.9])
        with tc1:
            if st.session_state.get(f"edit_thought_{thought['id']}"):
                new_txt = st.text_area(
                    "Edit thought",
                    value=thought["text"],
                    key=f"thought_edit_input_{thought['id']}",
                    height=90,
                )
                if st.button("💾 Save", key=f"thought_save_{thought['id']}"):
                    update_doc("thoughts", thought["id"], {"text": new_txt})
                    st.session_state[f"edit_thought_{thought['id']}"] = False
                    st.rerun()
            else:
                ts_str = thought.get("ts", "")
                ts_label = (
                    f"<span style='font-size:.72rem; color:var(--text-muted); "
                    f"float:right; margin-top:2px;'>{ts_str}</span>"
                    if ts_str else ""
                )
                st.markdown(
                    f"<div class='thought-card'>{ts_label}{thought['text']}</div>",
                    unsafe_allow_html=True,
                )
        with tc2:
            if st.button("✏️", key=f"thought_edit_btn_{thought['id']}"):
                st.session_state[f"edit_thought_{thought['id']}"] = True
                st.rerun()
        with tc3:
            if st.button("🗑️", key=f"thought_del_{thought['id']}"):
                delete_doc("thoughts", thought["id"])
                st.rerun()


# ─────────────────────────── BOX 11: CASHFLOW ─────────────────────────────────
def show_cashflow_page():
    back_home()
    st.markdown(
        "<h2>💎 Cashflow Making</h2>"
        "<p style='color:#86efac; font-family:\"Crimson Text\",serif; font-style:italic;"
        " font-size:1rem; margin-top:-.3rem;'>Treasure &amp; Flow — build your streams of abundance one by one</p>",
        unsafe_allow_html=True,
    )
    st.divider()

    with st.form("add_cashflow_form", clear_on_submit=True):
        item_text = st.text_input("+ Add Cashflow Item", placeholder="e.g. Freelance project, Dividend…")
        if st.form_submit_button("➕ Add Item"):
            if item_text.strip():
                insert_doc("cashflow_items", {"id": new_id(), "text": item_text.strip(), "done": False})
                st.rerun()

    items = get_list("cashflow_items")
    if not items:
        st.info("No cashflow items yet. Add your first one above! 💰")
        return

    for item in items:
        cc1, cc2, cc3, cc4 = st.columns([0.5, 5.5, 0.9, 0.9])
        with cc1:
            done = st.checkbox("", value=item.get("done", False), key=f"cf_chk_{item['id']}")
            if done != item.get("done", False):
                update_doc("cashflow_items", item["id"], {"done": done})
                st.rerun()
        with cc2:
            if st.session_state.get(f"edit_cf_{item['id']}"):
                new_txt = st.text_input("Edit item", value=item["text"], key=f"cf_edit_input_{item['id']}")
                if st.button("💾", key=f"cf_save_{item['id']}"):
                    update_doc("cashflow_items", item["id"], {"text": new_txt})
                    st.session_state[f"edit_cf_{item['id']}"] = False
                    st.rerun()
            else:
                style = "text-decoration:line-through; color:var(--text-muted);" if item.get("done") else ""
                st.markdown(f"<div class='item-row' style='{style}'>💰 {item['text']}</div>", unsafe_allow_html=True)
        with cc3:
            if st.button("✏️", key=f"cf_edit_btn_{item['id']}"):
                st.session_state[f"edit_cf_{item['id']}"] = True
                st.rerun()
        with cc4:
            if st.button("🗑️", key=f"cf_del_{item['id']}"):
                delete_doc("cashflow_items", item["id"])
                st.rerun()


# ─────────────────────────── ROUTER ───────────────────────────────────────────
def main():
    # Initialise session state
    if "unlocked" not in st.session_state:
        st.session_state["unlocked"] = False
    if "page" not in st.session_state:
        st.session_state["page"] = "home"

    # Lock screen gate
    if not st.session_state["unlocked"]:
        show_lock_screen()
        return

    page = st.session_state.get("page", "home")

    if page == "home":
        show_home()
    elif page.startswith("year_"):
        year_label = page[len("year_"):]
        show_year_page(year_label)
    elif page == "events_page":
        show_events_page()
    elif page == "daily_task_page":
        show_daily_task_page()
    elif page == "startup_page":
        show_startup_page()
    elif page == "ideas_page":
        show_ideas_page()
    elif page == "personal_space_page":
        show_personal_space_page()
    elif page == "govt_exam_page":
        show_govt_exam_page()
    elif page == "cashflow_page":
        show_cashflow_page()
    elif page == "thought_page":
        show_thought_page()
    else:
        st.session_state["page"] = "home"
        st.rerun()


if __name__ == "__main__":
    main()

