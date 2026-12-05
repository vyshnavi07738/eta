from __future__ import annotations

import sqlite3

import streamlit as st

from food_app.config import APP_NAME
from food_app.database import initialize_db
from food_app.pages import about, dashboard, history, nutrition_analysis, recognition, reports, tracker
from food_app.ui import apply_styles, icon

st.set_page_config(
    page_title=f"{APP_NAME} · Food & nutrition",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_styles()
try:
    initialize_db()
except (sqlite3.Error, OSError) as exc:
    st.error(f"Could not initialize the local food diary database: {exc}")
    st.stop()

PAGES = {
    "Dashboard": (dashboard.render, "dashboard"),
    "Food Recognition": (recognition.render, "scan"),
    "Nutrition Analysis": (nutrition_analysis.render, "nutrition"),
    "Daily Food Tracker": (tracker.render, "tracker"),
    "Food History": (history.render, "history"),
    "Reports": (reports.render, "reports"),
    "About": (about.render, "about"),
}

if st.session_state.get("active_page") not in PAGES:
    st.session_state["active_page"] = "Dashboard"

with st.sidebar:
    st.markdown(
        '<div class="brand"><div class="brand-mark">✳</div><span>Nourish AI</span></div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="eyebrow" style="color:#A8C6B4;margin:0 0 .7rem .75rem">Workspace</div>', unsafe_allow_html=True)
    for label, (renderer, icon_name) in PAGES.items():
        cols = st.columns([0.18, 0.82], vertical_alignment="center")
        with cols[0]:
            st.markdown(f'<div style="color:#DDEBE1;padding-left:.35rem">{icon(icon_name, 18)}</div>', unsafe_allow_html=True)
        with cols[1]:
            if st.button(
                label,
                key=f"navigate_{label}",
                width="stretch",
                type="primary" if st.session_state["active_page"] == label else "secondary",
            ):
                st.session_state["active_page"] = label
                st.rerun()
    st.markdown(
        '<div style="position:fixed;bottom:1.2rem;color:#A8C6B4;font-size:.78rem">Your food journey, made clearer.</div>',
        unsafe_allow_html=True,
    )

renderer = PAGES[st.session_state["active_page"]][0]
renderer()
