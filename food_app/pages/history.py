from __future__ import annotations

from datetime import date, timedelta
import json

import streamlit as st

from food_app.database import delete_recognition, recognition_history
from food_app.nutrition import display_name
from food_app.ui import page_header


def render() -> None:
    page_header("Food history", "A visual timeline of your food recognitions.")
    c1, c2, c3 = st.columns([1.2, 1, 1])
    with c1:
        search = st.text_input("Search foods", placeholder="Try ‘salmon’")
    with c2:
        start = st.date_input("From", value=date.today() - timedelta(days=30), key="history_start")
    with c3:
        end = st.date_input("To", value=date.today(), key="history_end")

    if start > end:
        st.error("The start date must be on or before the end date.")
        return
    rows = recognition_history(search, start, end)
    st.caption(f"{len(rows)} recognition{'s' if len(rows) != 1 else ''}")
    if not rows:
        st.markdown('<div class="empty">No recognitions found for these filters. Try another date range or recognize your next meal.</div>', unsafe_allow_html=True)
        return

    for row in rows:
        col, detail, action = st.columns([0.2, 0.68, 0.12], vertical_alignment="center")
        with col:
            if row["image"]:
                st.image(row["image"], width="stretch")
        with detail:
            st.markdown(f"### {display_name(row['food_name'])}")
            stamp = date.fromisoformat(row["created_at"][:10]).strftime("%b %d, %Y")
            st.caption(f"{stamp} · {row['confidence'] * 100:.1f}% model confidence")
            st.caption(f"{row['calories']:.0f} kcal logged" if row["calories"] is not None else "Not added to your diary")
            try:
                candidates = json.loads(row["top_predictions"])
                st.caption("Also considered: " + ", ".join(display_name(item["name"]) for item in candidates[1:]))
            except (TypeError, ValueError, KeyError):
                st.caption("Top match saved")
        with action:
            if st.button("Delete", key=f"delete_recognition_{row['id']}"):
                delete_recognition(int(row["id"]))
                st.rerun()
        st.divider()
