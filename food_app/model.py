from __future__ import annotations

from typing import Any

import cv2
import numpy as np
import streamlit as st
import torch
from PIL import Image, UnidentifiedImageError
from torchvision import models
from huggingface_hub import hf_hub_download

from food_app.config import FOOD_CLASSES, MODEL_FILENAME, MODEL_REPO

MAX_IMAGE_BYTES = 12 * 1024 * 1024
MAX_IMAGE_PIXELS = 25_000_000
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}


def validate_image(image_bytes: bytes) -> Image.Image:
    if not image_bytes:
        raise ValueError("The uploaded file is empty.")
    if len(image_bytes) > MAX_IMAGE_BYTES:
        raise ValueError("Please upload an image smaller than 12 MB.")
    try:
        import io

        with Image.open(io.BytesIO(image_bytes)) as image:
            image_format = image.format
            width, height = image.size
            image.verify()
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError("This file is not a valid image. Try a JPG, PNG, or WEBP.") from exc
    if image_format not in ALLOWED_FORMATS:
        raise ValueError("Supported image types are JPG, PNG, and WEBP.")
    if width * height > MAX_IMAGE_PIXELS:
        raise ValueError("This image has too many pixels. Please upload a smaller image.")
    decoded = cv2.imdecode(np.frombuffer(image_bytes, dtype=np.uint8), cv2.IMREAD_COLOR)
    if decoded is None:
        raise ValueError("This file is not a valid image. Try a JPG, PNG, or WEBP.")
    return Image.open(io.BytesIO(image_bytes)).convert("RGB")


@st.cache_resource(show_spinner="Loading FoodVision ConvNeXt Small…")
def load_model() -> tuple[torch.nn.Module, Any]:
    checkpoint_path = hf_hub_download(repo_id=MODEL_REPO, filename=MODEL_FILENAME)
    try:
        checkpoint: Any = torch.load(checkpoint_path, map_location="cpu", weights_only=True)
    except TypeError:
        checkpoint = torch.load(checkpoint_path, map_location="cpu")
    if isinstance(checkpoint, dict) and "state_dict" in checkpoint:
        checkpoint = checkpoint["state_dict"]
    if not isinstance(checkpoint, dict):
        raise RuntimeError("The FoodVision checkpoint does not contain a PyTorch state dict.")
    state_dict = {}
    for key, value in checkpoint.items():
        while key.startswith(("module.", "_orig_mod.")):
            key = key.split(".", 1)[1]
        state_dict[key] = value
    model = models.convnext_small(weights=None)
    if "classifier.1.weight" in state_dict:
        model.classifier = torch.nn.Sequential(
            torch.nn.Flatten(start_dim=1),
            torch.nn.Linear(model.classifier[2].in_features, len(FOOD_CLASSES)),
        )
    elif "classifier.2.weight" in state_dict:
        model.classifier[2] = torch.nn.Linear(model.classifier[2].in_features, len(FOOD_CLASSES))
    else:
        raise RuntimeError("The FoodVision checkpoint is missing its expected 101-class classifier.")
    model.load_state_dict(state_dict, strict=True)
    model.eval()
    preprocess = models.ConvNeXt_Small_Weights.DEFAULT.transforms()
    return model, preprocess


def classify_image(image: Image.Image) -> list[dict[str, float | str]]:
    model, preprocess = load_model()
    tensor = preprocess(image.convert("RGB")).unsqueeze(0)
    with torch.inference_mode():
        probabilities = torch.softmax(model(tensor), dim=1)[0]
        scores, indexes = torch.topk(probabilities, k=3)
    return [
        {"name": FOOD_CLASSES[int(index)], "confidence": float(score)}
        for score, index in zip(scores, indexes)
    ]
