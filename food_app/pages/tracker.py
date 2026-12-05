from __future__ import annotations

import streamlit as st

from food_app.database import delete_entry, entries_for_day
from food_app.nutrition import display_name
from food_app.ui import food_row, page_header

MEALS = ["Breakfast", "Lunch", "Dinner", "Snacks"]


def render() -> None:
    page_header("Daily food tracker", "Your day, one meal at a time.")
    entries = entries_for_day()
    calories = sum(float(item["calories"]) for item in entries)
    goal = 2000
    progress = min(calories / goal, 1)
    st.markdown(
        f'<div class="card"><div class="stat-top"><span>Daily calorie progress</span><span class="confidence">{calories:,.0f} / {goal:,} kcal</span></div>'
        f'<div style="height:10px;background:#EDF1EC;border-radius:9px;margin-top:1rem"><div style="height:10px;width:{progress*100:.1f}%;background:#238B65;border-radius:9px"></div></div>'
        f'<div class="food-meta" style="margin-top:.55rem">{max(goal-calories, 0):,.0f} kcal remaining to your reference goal</div></div>',
        unsafe_allow_html=True,
    )
    st.write("")

    for meal in MEALS:
        meal_entries = [item for item in entries if item["meal"] == meal]
        meal_calories = sum(float(item["calories"]) for item in meal_entries)
        with st.container(border=True):
            st.markdown(
                f'<div style="display:flex;justify-content:space-between;align-items:center"><h3>{meal}</h3>'
                f'<span class="muted">{meal_calories:.0f} kcal · {len(meal_entries)} items</span></div>',
                unsafe_allow_html=True,
            )
            if not meal_entries:
                st.markdown('<div class="food-meta" style="padding:.4rem 0 1rem">No food logged for this meal yet.</div>', unsafe_allow_html=True)
            for item in meal_entries:
                col, action = st.columns([1, 0.12], vertical_alignment="center")
                with col:
                    food_row(item)
                with action:
                    if st.button("✕", key=f"delete_entry_{item['id']}", help=f"Remove {display_name(item['food_name'])}"):
                        delete_entry(int(item["id"]))
                        st.rerun()

    st.caption("Calories and nutrients are estimated from typical reference values and the portion size entered.")
