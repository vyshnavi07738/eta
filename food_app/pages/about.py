from __future__ import annotations

import streamlit as st

from food_app.config import MODEL_REPO
from food_app.ui import page_header


def render() -> None:
    page_header("About Nourish AI", "A thoughtful companion for understanding the food you eat.")
    st.markdown(
        '<div class="card" style="padding:2rem"><div class="eyebrow">The idea</div>'
        '<h2 style="margin-top:.5rem">Make everyday nutrition a little easier to see.</h2>'
        '<div class="muted" style="max-width:780px;line-height:1.75">Nourish AI brings food image recognition and a lightweight nutrition diary together. '
        'It is designed to make meal logging more approachable—not to judge food choices or replace professional advice.</div></div>',
        unsafe_allow_html=True,
    )
    left, right = st.columns(2, gap="large")
    with left:
        st.subheader("Problem statement")
        st.write("Manual food logging can be repetitive, and nutrition labels are not always available for home-cooked or restaurant meals. An image-based starting point can reduce friction, while keeping estimates transparent.")
        st.subheader("Objectives")
        st.markdown("- Classify a single food image into a supported Food-101 category.\n- Show a serving-adjustable reference estimate.\n- Keep a local food diary and recognition history.\n- Summarize logged data in a downloadable report.")
        st.subheader("System workflow")
        st.markdown("1. Upload a JPG, PNG, or WEBP image.\n2. ConvNeXt Small ranks the 101 Food-101 categories.\n3. Review the top matches and estimated nutrition.\n4. Adjust a serving and save it to the local SQLite diary.")
    with right:
        st.subheader("Technologies")
        st.markdown("Python · Streamlit · PyTorch · Torchvision · Hugging Face Hub · Pillow · Plotly · Pandas · SQLite · ReportLab")
        st.subheader("AI model")
        st.write("FoodVision ConvNeXt Small fine-tuned on Food-101.")
        st.code(MODEL_REPO, language="text")
        st.markdown(f"[View model card](https://huggingface.co/{MODEL_REPO})")
        st.subheader("Limitations")
        st.markdown("- Only the 101 Food-101 classes are supported; unfamiliar foods may be mislabeled.\n- Top scores are not calibrated probabilities and the model does not detect ingredients or portion sizes.\n- Nutrition values are generic estimates per typical preparation, not product-specific measurements.\n- Local database data stays on this machine; it is not encrypted or synchronized.\n- This project is not medical advice.")
