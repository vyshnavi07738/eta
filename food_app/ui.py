from __future__ import annotations

from datetime import datetime
from html import escape

import streamlit as st

from food_app.nutrition import display_name

ICONS = {
    "dashboard": '<rect x="3" y="3" width="7" height="9" rx="1"/><rect x="14" y="3" width="7" height="5" rx="1"/><rect x="14" y="12" width="7" height="9" rx="1"/><rect x="3" y="16" width="7" height="5" rx="1"/>',
    "scan": '<path d="M4 7V5a1 1 0 0 1 1-1h2"/><path d="M17 4h2a1 1 0 0 1 1 1v2"/><path d="M20 17v2a1 1 0 0 1-1 1h-2"/><path d="M7 20H5a1 1 0 0 1-1-1v-2"/><path d="M7 12h10"/>',
    "nutrition": '<path d="M12 3v18"/><path d="M5 7h14"/><path d="M7 7 4 14h6L7 7Z"/><path d="m17 7-3 7h6l-3-7Z"/>',
    "tracker": '<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/><path d="m9 15 2 2 4-4"/>',
    "history": '<path d="M3 12a9 9 0 1 0 2.64-6.36L3 8"/><path d="M3 3v5h5"/><path d="M12 7v5l3 2"/>',
    "reports": '<path d="M4 19V5"/><path d="M4 19h17"/><path d="m7 15 4-4 3 2 6-7"/>',
    "about": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>',
    "fire": '<path d="M8.5 14.5A2.5 2.5 0 0 0 11 17h1a3 3 0 0 0 3-3c0-1.5-1-2.5-2-3.5S11 8 12 5c-4 2-7 5-7 9a7 7 0 0 0 14 0c0-2-1-4-3-6 0 3-1 4-2 5"/>',
    "protein": '<path d="M12 22c4-3 7-7 7-12a7 7 0 0 0-14 0c0 5 3 9 7 12Z"/><path d="M12 7v7m-3-3h6"/>',
    "carbs": '<path d="M12 3c3 4 6 7 6 11a6 6 0 0 1-12 0c0-4 3-7 6-11Z"/><path d="M9 15c.4 1.1 1.2 1.8 2.5 2"/>',
    "fat": '<path d="M12 3s7 7.3 7 12a7 7 0 0 1-14 0c0-4.7 7-12 7-12Z"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "arrow": '<path d="M5 12h14m-7-7 7 7-7 7"/>',
}


def icon(name: str, size: int = 18) -> str:
    return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS.get(name, ICONS["about"])}</svg>'


def apply_styles() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
        :root { --forest:#174C3C; --green:#238B65; --sage:#DDEBE1; --cream:#F8F7F0; --peach:#F5C6A5; --yellow:#F4D77B; --ink:#202923; --muted:#7B857E; }
        html, body, [class*="css"] { font-family:'DM Sans',sans-serif; color:var(--ink); }
        .stApp { background:var(--cream); }
        [data-testid="stSidebar"] { background:var(--forest); border-right:0; }
        [data-testid="stSidebar"] > div:first-child { padding-top:1.6rem; }
        [data-testid="stSidebar"] * { color:#F7F8F3; }
        [data-testid="stSidebar"] [data-testid="stRadio"] label { padding: .68rem .75rem; border-radius:12px; }
        [data-testid="stSidebar"] [data-testid="stRadio"] label:hover { background:rgba(255,255,255,.1); }
        [data-testid="stSidebar"] [data-testid="stRadio"] label p { font-size:.94rem; font-weight:500; }
        [data-testid="stSidebar"] [data-testid="stBaseButton-secondary"] { background:transparent!important; color:#F7F8F3!important; border:0!important; justify-content:flex-start!important; }
        [data-testid="stSidebar"] [data-testid="stBaseButton-secondary"] p { color:#F7F8F3!important; }
        [data-testid="stSidebar"] [data-testid="stBaseButton-secondary"]:hover { background:rgba(255,255,255,.1)!important; }
        [data-testid="stSidebar"] [data-testid="stBaseButton-primary"] { background:#DDEBE1!important; color:#174C3C!important; border:0!important; justify-content:flex-start!important; }
        [data-testid="stSidebar"] [data-testid="stBaseButton-primary"] p { color:#174C3C!important; }
        [data-testid="stAppViewContainer"] h1, [data-testid="stAppViewContainer"] h2, [data-testid="stAppViewContainer"] h3 { color:#202923!important; }
        header[data-testid="stHeader"] { background:transparent; }
        [data-testid="stToolbar"] { visibility:hidden; height:0; }
        .block-container { max-width:1420px; padding:2.1rem 3.2rem 3rem; }
        h1,h2,h3 { font-family:'Manrope',sans-serif !important; color:var(--ink); letter-spacing:-.035em; }
        h1 { font-size:2.45rem !important; font-weight:800 !important; margin-bottom:.2rem !important; }
        h2 { font-size:1.4rem !important; font-weight:750 !important; }
        h3 { font-size:1.05rem !important; font-weight:700 !important; }
        p, label { color:var(--ink); }
        .brand { display:flex; align-items:center; gap:11px; font-family:'Manrope',sans-serif; font-size:1.15rem; font-weight:800; margin:0 0 2.2rem .4rem; }
        .brand-mark { width:35px;height:35px;border-radius:12px;background:#F4D77B;color:#174C3C;display:flex;align-items:center;justify-content:center; }
        .eyebrow { color:var(--muted); font-size:.78rem; font-weight:700; letter-spacing:.12em; text-transform:uppercase; }
        .subtitle { color:var(--muted); font-size:1rem; margin:.2rem 0 1.7rem; }
        .date-chip { color:var(--muted); font-size:.88rem; font-weight:600; text-align:right; padding-top:.45rem; }
        .card { background:#fff; border:1px solid #EAEDE7; border-radius:20px; padding:1.25rem 1.35rem; box-shadow:0 5px 20px rgba(32,41,35,.035); transition:transform .18s ease, box-shadow .18s ease; }
        .card:hover { transform:translateY(-2px); box-shadow:0 11px 26px rgba(32,41,35,.07); }
        .stat-top { display:flex; justify-content:space-between; align-items:center; color:var(--muted); font-size:.88rem; font-weight:600; }
        .stat-icon { width:35px;height:35px;border-radius:12px;background:var(--sage);color:var(--forest);display:flex;align-items:center;justify-content:center; }
        .stat-value { font-family:'Manrope',sans-serif; font-size:1.9rem; font-weight:800; line-height:1.2; margin:.8rem 0 .1rem; }
        .stat-unit { color:var(--muted); font-size:.82rem; }
        .muted { color:var(--muted); }
        .section-head { display:flex; align-items:center; justify-content:space-between; margin:1.7rem 0 .8rem; }
        .empty { border:1px dashed #C9D4CA; border-radius:18px; padding:2rem; text-align:center; background:rgba(255,255,255,.55); color:var(--muted); }
        .food-row { display:flex; align-items:center; gap:12px; padding:.75rem 0; border-bottom:1px solid #EFF1EC; }
        .food-row:last-child { border-bottom:0; }
        .food-thumb { width:48px;height:48px;border-radius:13px;object-fit:cover;background:var(--sage); }
        .food-name { font-weight:700; color:var(--ink); }
        .food-meta { color:var(--muted); font-size:.82rem; margin-top:3px; }
        .confidence { font-size:.85rem; color:var(--green); font-weight:700; }
        .upload-panel { background:#fff; border:1px dashed #A9C6B3; border-radius:20px; padding:1rem; }
        .scan-pulse { width:88px;height:88px;border-radius:50%;background:var(--sage);display:flex;align-items:center;justify-content:center;margin:0 auto 1rem;animation:pulse 1.5s infinite; color:var(--forest); }
        @keyframes pulse { 0% { box-shadow:0 0 0 0 rgba(35,139,101,.25); } 70% { box-shadow:0 0 0 18px rgba(35,139,101,0); } 100% { box-shadow:0 0 0 0 rgba(35,139,101,0); } }
        .result-name { font-family:'Manrope',sans-serif;font-weight:800;font-size:1.8rem; }
        .stButton > button, .stDownloadButton > button { border-radius:12px; border:0; background:var(--forest); color:white; font-weight:700; padding:.62rem 1rem; transition:all .16s ease; }
        .stButton > button:hover, .stDownloadButton > button:hover { background:var(--green); color:#fff; transform:translateY(-1px); }
        .stButton > button[kind="secondary"] { background:#EDF3EE;color:var(--forest); }
        div[data-baseweb="select"] > div, .stTextInput input, .stNumberInput input { border-radius:11px !important; }
        [data-testid="stMetric"] { background:white;border:1px solid #EAEDE7;padding:1rem;border-radius:16px; }
        [data-testid="stMetricLabel"] { color:var(--muted); }
        hr { border-color:#E7EAE4; }
        @media(max-width:850px) { .block-container{padding:1.4rem 1.1rem;} h1{font-size:2rem!important;} }
        </style>
        """,
        unsafe_allow_html=True,
    )


def page_header(title: str, subtitle: str, icon_name: str | None = None) -> None:
    st.markdown(f'<div class="eyebrow">{escape(datetime.now().strftime("%A, %B %d"))}</div>', unsafe_allow_html=True)
    st.title(title)
    st.markdown(f'<div class="subtitle">{escape(subtitle)}</div>', unsafe_allow_html=True)


def food_row(food: dict, calories: float | None = None, show_time: bool = False) -> None:
    thumb = ""
    if food.get("image"):
        import base64
        thumb = "data:image/jpeg;base64," + base64.b64encode(food["image"]).decode("ascii")
    image_html = f'<img class="food-thumb" src="{thumb}"/>' if thumb else '<div class="food-thumb" style="display:flex;align-items:center;justify-content:center;font-size:1.4rem">🥗</div>'
    name = escape(display_name(food.get("food_name", "Food")))
    meta = f'{food.get("serving_g", 100):g} g · {escape(food.get("meal", "Recognized"))}'
    if show_time and food.get("created_at"):
        meta = datetime.fromisoformat(food["created_at"]).strftime("%b %d · %I:%M %p")
    detail = f"{calories if calories is not None else food.get('calories', 0):.0f} kcal"
    st.markdown(
        f'<div class="food-row">{image_html}<div style="flex:1"><div class="food-name">{name}</div><div class="food-meta">{meta}</div></div><div class="confidence">{detail}</div></div>',
        unsafe_allow_html=True,
    )
