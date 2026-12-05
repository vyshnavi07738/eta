from __future__ import annotations

import hashlib
import json
import sqlite3

import streamlit as st
from huggingface_hub.errors import HfHubHTTPError

from food_app.database import add_food_entry, add_recognition
from food_app.model import classify_image, validate_image
from food_app.nutrition import display_name, estimate
from food_app.ui import icon, page_header


def render() -> None:
    page_header("Food recognition", "One photo, a clearer picture of what’s on your plate.")
    left, right = st.columns([1.05, 0.95], gap="large")
    result = st.session_state.get("recognition_result")
    uploaded_bytes = None
    with left:
        st.markdown('<div class="upload-panel">', unsafe_allow_html=True)
        st.markdown(
            '<div style="text-align:center;padding:1.2rem .5rem .3rem"><div class="scan-pulse">'
            + icon("scan", 28)
            + '</div><h3>Drop your food photo here</h3><div class="muted">A clear, well-lit photo works best</div></div>',
            unsafe_allow_html=True,
        )
        upload = st.file_uploader("Choose an image", type=["jpg", "jpeg", "png", "webp"], label_visibility="collapsed")
        if upload:
            uploaded_bytes = upload.getvalue()
            signature = hashlib.sha256(uploaded_bytes).hexdigest()
            if signature != st.session_state.get("recognition_signature"):
                st.session_state.pop("recognition_result", None)
                st.session_state.pop("recognition_saved", None)
                st.session_state["recognition_signature"] = signature
                result = None
            try:
                image = validate_image(uploaded_bytes)
                st.image(image, width="stretch")
            except ValueError as exc:
                st.error(str(exc))
                uploaded_bytes = None
        st.caption("JPG, PNG or WEBP · maximum 12 MB · single food item recommended")
        if st.button("✨  Recognize food", disabled=uploaded_bytes is None, width="stretch", key="run_recognition"):
            try:
                image = validate_image(uploaded_bytes)
                with st.spinner("Looking closely at your meal…"):
                    predictions = classify_image(image)
            except (HfHubHTTPError, OSError, RuntimeError, ValueError) as exc:
                st.error(f"FoodVision could not complete inference. Check your connection and model setup. Details: {exc}")
            else:
                try:
                    record_id = add_recognition(
                        predictions[0]["name"], float(predictions[0]["confidence"]),
                        json.dumps(predictions), uploaded_bytes,
                    )
                except sqlite3.Error as exc:
                    st.error(f"The prediction succeeded, but its history could not be saved: {exc}")
                else:
                    result = {
                        "id": record_id, "predictions": predictions, "image": uploaded_bytes,
                        "signature": st.session_state.get("recognition_signature"),
                    }
                    st.session_state["recognition_result"] = result
                    st.session_state["recognition_saved"] = False
                    st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        if not result:
            st.markdown('<div class="section-head"><h2>Your result</h2></div>', unsafe_allow_html=True)
            st.markdown(
                '<div class="empty" style="padding:3rem 1.5rem"><div style="font-size:2rem;margin-bottom:.6rem">✦</div>'
                '<strong>Ready when you are</strong><br><span class="muted">Your top food matches and nutrition estimate will show up here.</span></div>',
                unsafe_allow_html=True,
            )
            with st.expander("About the AI model"):
                st.write("FoodVision ConvNeXt Small is fine-tuned for the 101 Food-101 categories. Predictions are visual matches, not ingredient detection. Scores are model confidence estimates, not calibrated probabilities.")
            return

        predictions = result["predictions"]
        best = predictions[0]
        st.markdown('<div class="section-head"><h2>Recognition result</h2></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="result-name">{display_name(best["name"])}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="confidence" style="margin:.25rem 0 1rem">{float(best["confidence"])*100:.1f}% model confidence</div>', unsafe_allow_html=True)
        st.image(result["image"], width="stretch")
        st.caption("Top matches")
        for rank, prediction in enumerate(predictions, 1):
            st.progress(float(prediction["confidence"]), text=f"{rank}. {display_name(prediction['name'])} · {float(prediction['confidence'])*100:.1f}%")

        nutrients = estimate(best["name"], 100)
        st.markdown('<div class="section-head"><h2>Nutrition estimate</h2></div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="card"><div class="stat-top"><span>Per 100 g reference serving</span>'
            f'<span class="confidence">{nutrients["calories"]:.0f} kcal</span></div>'
            f'<div class="food-meta" style="margin-top:.7rem">Protein {nutrients["protein"]:.1f} g · Carbs {nutrients["carbs"]:.1f} g · '
            f'Fat {nutrients["fat"]:.1f} g · Fiber {nutrients["fiber"]:.1f} g</div></div>',
            unsafe_allow_html=True,
        )
        st.caption("Approximate reference values for a typical preparation. Actual nutrition varies by recipe and portion.")
        if st.session_state.get("recognition_saved"):
            st.success("Added to your food diary.")
        else:
            meal = st.selectbox("Add to meal", ["Breakfast", "Lunch", "Dinner", "Snacks"], key="recognition_meal")
            serving = st.number_input("Serving size (g)", min_value=10, max_value=1500, value=150, step=10, key="recognition_serving")
            if st.button("Add to food diary", width="stretch", key="add_recognized_food"):
                add_food_entry(
                    best["name"], meal, float(serving), estimate(best["name"], float(serving)),
                    result["image"], int(result["id"]),
                )
                st.session_state["recognition_saved"] = True
                st.rerun()
