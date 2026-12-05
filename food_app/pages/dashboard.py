from __future__ import annotations

from datetime import date

import streamlit as st

from food_app.charts import donut_chart, weekly_chart
from food_app.database import entries_for_day, recent_entries, weekly_totals
from food_app.ui import food_row, icon, page_header


CALORIE_GOAL = 2000
MACRO_GOALS = {"protein": 120, "carbs": 250, "fat": 65}


def render() -> None:
    top = st.columns([1, 0.28])
    with top[0]:
        page_header("A little better, every day.", "Small choices add up. Here’s your nutrition snapshot.")
    with top[1]:
        st.markdown(f'<div class="date-chip">{date.today().strftime("%A, %b %d")}</div>', unsafe_allow_html=True)

    entries = entries_for_day()
    totals = {
        key: sum(float(item[key]) for item in entries)
        for key in ("calories", "protein", "carbs", "fat")
    }
    stats = [
        ("Daily calories", totals["calories"], "kcal", CALORIE_GOAL, "fire"),
        ("Protein", totals["protein"], "g", MACRO_GOALS["protein"], "protein"),
        ("Carbohydrates", totals["carbs"], "g", MACRO_GOALS["carbs"], "carbs"),
        ("Fat", totals["fat"], "g", MACRO_GOALS["fat"], "fat"),
    ]
    columns = st.columns(4, gap="medium")
    for column, (label, value, unit, goal, symbol) in zip(columns, stats):
        pct = min(value / goal, 1) if goal else 0
        with column:
            st.markdown(
                f'<div class="card"><div class="stat-top"><span>{label}</span><span class="stat-icon">{icon(symbol)}</span></div>'
                f'<div class="stat-value">{value:,.0f}<span class="stat-unit"> {unit}</span></div>'
                f'<div class="stat-unit">{value:,.0f} of {goal:,} {unit} goal</div>'
                f'<div style="height:5px;background:#EDF1EC;border-radius:8px;margin-top:12px"><div style="height:5px;width:{pct*100:.1f}%;background:#238B65;border-radius:8px"></div></div></div>',
                unsafe_allow_html=True,
            )

    st.markdown('<div class="section-head"><h2>Today at a glance</h2></div>', unsafe_allow_html=True)
    left, right = st.columns([1.2, 0.8], gap="medium")
    with left:
        with st.container(border=True):
            st.subheader("Weekly calorie rhythm")
            st.plotly_chart(weekly_chart(weekly_totals(), CALORIE_GOAL), width="stretch", config={"displayModeBar": False})
    with right:
        with st.container(border=True):
            st.subheader("Your macros today")
            macro_values = [totals["protein"], totals["carbs"], totals["fat"]]
            if sum(macro_values) > 0:
                st.plotly_chart(donut_chart(macro_values, ["Protein", "Carbs", "Fat"]), width="stretch", config={"displayModeBar": False})
                st.caption("Grams logged today. Values are estimates based on typical preparations.")
            else:
                st.markdown('<div class="empty">Your macro chart will appear once you log a meal.</div>', unsafe_allow_html=True)
                st.write("")

    left, right = st.columns([1.2, 0.8], gap="medium")
    with left:
        st.markdown('<div class="section-head"><h2>Recently logged</h2></div>', unsafe_allow_html=True)
        with st.container(border=True):
            items = recent_entries(4)
            if items:
                for item in items:
                    food_row(item)
            else:
                st.markdown('<div class="empty">No meals yet. Add your first meal to start seeing your trends.</div>', unsafe_allow_html=True)
    with right:
        st.markdown('<div class="section-head"><h2>Quick action</h2></div>', unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown(
                '<div style="padding:.45rem 0 1rem"><div class="stat-icon" style="width:46px;height:46px;margin-bottom:1rem">'
                + icon("scan", 22)
                + '</div><div style="font:800 1.15rem Manrope,sans-serif">What’s on your plate?</div>'
                '<div class="muted" style="margin:.45rem 0 1rem">Get a Food-101 prediction and an estimated nutrition breakdown.</div></div>',
                unsafe_allow_html=True,
            )
            if st.button("Recognize a meal  →", key="dashboard_recognize", width="stretch"):
                st.session_state["active_page"] = "Food Recognition"
                st.rerun()

