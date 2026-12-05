from __future__ import annotations

import streamlit as st

from food_app.charts import donut_chart
from food_app.config import FOOD_CLASSES
from food_app.nutrition import NUTRITION_PER_100G, display_name, estimate
from food_app.ui import page_header


def render() -> None:
    page_header("Nutrition analysis", "Explore a serving and see how its nutrition changes with portion size.")
    last_result = st.session_state.get("recognition_result")
    default_food = last_result["predictions"][0]["name"] if last_result else "pizza"
    options = list(FOOD_CLASSES)
    chosen = default_food if default_food in options else options[0]
    food_name = st.selectbox("Choose a Food-101 category", options, index=options.index(chosen), format_func=display_name)
    serving = st.slider("Serving size", min_value=50, max_value=500, value=150, step=10, format="%d g")
    nutrients = estimate(food_name, serving)
    labels = ["Protein", "Carbohydrates", "Fat"]
    values = [nutrients["protein"], nutrients["carbs"], nutrients["fat"]]

    st.markdown(f"## {display_name(food_name)} · {serving} g")
    columns = st.columns(5)
    for col, label, key, unit in zip(
        columns, ["Calories", "Protein", "Carbohydrates", "Fat", "Fiber"],
        ["calories", "protein", "carbs", "fat", "fiber"], ["kcal", "g", "g", "g", "g"],
    ):
        with col:
            st.metric(label, f'{nutrients[key]:.0f} {unit}' if key == "calories" else f'{nutrients[key]:.1f} {unit}')

    left, right = st.columns([0.85, 1.15], gap="large")
    with left:
        with st.container(border=True):
            st.subheader("Macro balance")
            st.plotly_chart(donut_chart(values, labels), width="stretch", config={"displayModeBar": False})
    with right:
        with st.container(border=True):
            st.subheader("Nutrition per serving")
            for label, key, color in [
                ("Protein", "protein", "#238B65"), ("Carbohydrates", "carbs", "#E99B62"),
                ("Fat", "fat", "#F4D77B"), ("Fiber", "fiber", "#174C3C"),
            ]:
                amount = nutrients[key]
                reference = NUTRITION_PER_100G[food_name][key] * 5
                pct = min(amount / reference, 1) if reference else 0
                st.markdown(
                    f'<div style="display:flex;justify-content:space-between;margin:1rem 0 .4rem"><b>{label}</b>'
                    f'<span>{amount:.1f} g</span></div><div style="height:7px;background:#EDF1EC;border-radius:8px">'
                    f'<div style="height:7px;width:{pct*100:.1f}%;background:{color};border-radius:8px"></div></div>',
                    unsafe_allow_html=True,
                )
    st.info("Nutrition values are approximate estimates per typical preparation. A recipe’s ingredients, cooking method, and actual serving size can change the totals; this tool is not medical or dietary advice.")
