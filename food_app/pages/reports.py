from __future__ import annotations

from datetime import date, timedelta

import pandas as pd
import plotly.express as px
import streamlit as st

from food_app.database import all_entries
from food_app.reports import build_pdf
from food_app.ui import page_header


def render() -> None:
    page_header("Nutrition reports", "A simple, shareable view of what you’ve logged.")
    start, end = st.date_input(
        "Report period",
        value=(date.today() - timedelta(days=6), date.today()),
        key="report_period",
    )
    if start > end:
        st.error("Choose a start date on or before the end date.")
        return
    entries = all_entries(start, end)
    totals = {
        key: sum(float(item[key]) for item in entries)
        for key in ("calories", "protein", "carbs", "fat", "fiber")
    }
    a, b, c, d = st.columns(4)
    a.metric("Calories", f"{totals['calories']:,.0f} kcal")
    b.metric("Protein", f"{totals['protein']:.1f} g")
    c.metric("Carbohydrates", f"{totals['carbs']:.1f} g")
    d.metric("Fat", f"{totals['fat']:.1f} g")

    if entries:
        frame = pd.DataFrame(entries)
        frame["date"] = pd.to_datetime(frame["created_at"]).dt.date
        daily = frame.groupby("date", as_index=False)["calories"].sum()
        left, right = st.columns([1.1, 0.9], gap="large")
        with left:
            with st.container(border=True):
                st.subheader("Calories by day")
                fig = px.bar(daily, x="date", y="calories", color_discrete_sequence=["#238B65"])
                fig.update_layout(
                    showlegend=False, margin={"l": 8, "r": 8, "t": 12, "b": 0}, height=290,
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    xaxis={"title": None, "showgrid": False}, yaxis={"title": "kcal", "gridcolor": "#E9EDE7"},
                )
                st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        with right:
            with st.container(border=True):
                st.subheader("Macro distribution")
                fig = px.pie(
                    values=[totals["protein"], totals["carbs"], totals["fat"]],
                    names=["Protein", "Carbohydrates", "Fat"], hole=.72,
                    color_discrete_sequence=["#238B65", "#E99B62", "#F4D77B"],
                )
                fig.update_layout(
                    margin={"l": 8, "r": 8, "t": 12, "b": 0}, height=290,
                    paper_bgcolor="rgba(0,0,0,0)", legend={"orientation": "h", "y": -.12},
                )
                fig.update_traces(textinfo="none")
                st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        st.subheader("Food consumption")
        st.dataframe(
            [{"Date": item["created_at"][:10], "Meal": item["meal"],
              "Food": item["food_name"].replace("_", " ").title(), "Serving": f"{item['serving_g']:.0f} g",
              "Calories": f"{item['calories']:.0f} kcal"} for item in entries],
            width="stretch", hide_index=True,
        )
    else:
        st.markdown('<div class="empty">Your report will fill in as you add meals to your diary.</div>', unsafe_allow_html=True)
    pdf = build_pdf(entries, start, end)
    st.download_button(
        "Download PDF report", data=pdf, file_name=f"nourish-report-{start.isoformat()}-{end.isoformat()}.pdf",
        mime="application/pdf",
    )
