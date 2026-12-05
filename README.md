# Nourish AI — AI-Based Food Recognition & Nutrition Analysis

A Streamlit food-tech dashboard for Food-101 image recognition, transparent nutrition estimates, an SQLite food diary, history, charts, and PDF reports.

## Project structure

```text
.
├── app.py
├── food_app/
│   ├── config.py
│   ├── database.py
│   ├── model.py
│   ├── nutrition.py
│   ├── charts.py
│   ├── reports.py
│   ├── ui.py
│   └── pages/
│       ├── dashboard.py
│       ├── recognition.py
│       ├── nutrition_analysis.py
│       ├── tracker.py
│       ├── history.py
│       ├── reports.py
│       └── about.py
├── data/                 # Created at runtime; local SQLite database
├── tests/
├── requirements.txt
└── README.md
```

## Run locally

Python 3.10 or later is recommended. Install dependencies in a virtual environment:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

On the first recognition request, the app downloads the approximately 198 MB `convnext_final.pth` checkpoint from [Koustav-717/foodvision-convnext-small](https://huggingface.co/Koustav-717/foodvision-convnext-small). The model is loaded once per app process and cached. The app runs inference on CPU; a compatible PyTorch CUDA installation can use an available GPU after adapting the inference device.

## Features

- Seven navigable pages: Dashboard, Food Recognition, Nutrition Analysis, Daily Food Tracker, Food History, Reports, and About.
- FoodVision ConvNeXt Small image classification across the 101 Food-101 categories, with top-three scores.
- OpenCV/Pillow image validation, including file-size and pixel-count limits.
- Upload checks for JPG, PNG, and WEBP images with a 12 MB maximum.
- Portion-adjustable nutrition estimates and clearly stated preparation/serving limitations.
- Local SQLite storage for recognition images, diary entries, and timestamps.
- Diary deletion, history search/date filtering, weekly views, and downloadable PDF reports.

## Data and limitations

Nutrition values are approximate generic reference estimates per 100 g of a typical preparation. They are scaled to the serving size selected by the user; they are not product-label values or a substitute for a food-specific laboratory analysis. Recipe, oil, sauces, ingredients, and cooking method can materially change the result.

FoodVision recognizes visual similarity to one of 101 Food-101 categories. It does not identify ingredients, estimate portion size, or guarantee a correct label. Confidence scores are model outputs and are not calibrated probabilities. The app does not create sample diary entries or fake recognition results.

All records are stored in `data/nourish.db` on the machine running Streamlit. Uploaded photos are stored in the local database with recognition/diary records. The local database is not encrypted, synced, or intended for sensitive health information. Nutrition summaries are informational, not medical advice.
