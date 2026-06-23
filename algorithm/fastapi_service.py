# -*- coding: utf-8 -*-
import base64
import io
import os
import tempfile
from pathlib import Path

import cv2
import torch
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import PlainTextResponse
from PIL import Image

try:
    from .yolo import YOLO
except ImportError:
    from yolo import YOLO

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = Path(
    os.getenv(
        "PEST_MODEL_PATH",
        BASE_DIR / "weights" / "Epoch200-Total_Loss8.7340.pth",
    )
)
CLASSES_PATH = Path(os.getenv("PEST_CLASSES_PATH", BASE_DIR / "model_data" / "pests_classes.txt"))
ANCHORS_PATH = Path(os.getenv("PEST_ANCHORS_PATH", BASE_DIR / "model_data" / "yolo_anchors.txt"))
BACKBONE = os.getenv("PEST_BACKBONE", "effnetv2s_nose_dhead")
DETECTION_CONFIDENCE = float(os.getenv("PEST_DETECTION_CONFIDENCE", "0.01"))
DETECTION_IOU = float(os.getenv("PEST_DETECTION_IOU", "0.5"))

app = FastAPI(
    title="Pest Detection FastAPI Service",
    description="Provide prediction and preprocessing endpoints for the Spring Boot backend.",
    version="1.0.0",
)

_detector = None
_detector_error = None


def build_detector():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "Model weight file not found. Put it under algorithm/weights/ or set PEST_MODEL_PATH."
        )

    return YOLO(
        model_path=str(MODEL_PATH),
        classes_path=str(CLASSES_PATH),
        anchors_path=str(ANCHORS_PATH),
        confidence=DETECTION_CONFIDENCE,
        iou=DETECTION_IOU,
        backbone=BACKBONE,
        cuda=torch.cuda.is_available(),
    )


def load_detector():
    global _detector, _detector_error
    if _detector is not None:
        return _detector

    try:
        _detector = build_detector()
        _detector_error = None
    except Exception as exc:
        _detector = None
        _detector_error = str(exc)

    return _detector


def get_detector():
    detector = load_detector()
    if detector is None:
        raise HTTPException(status_code=503, detail=_detector_error or "Model is not ready")
    return detector


def format_detections(detections):
    results = []
    for left, top, right, bottom, conf, class_name in detections:
        results.append(
            {
                "category": class_name,
                "confidence": float(conf),
                "bbox": [int(left), int(top), int(right), int(bottom)],
            }
        )
    return results


def preprocess_to_base64(input_path):
    try:
        from .image_pre import (
            enhance_scan_effect,
            four_point_transform,
            get_precise_document_corners,
            shrink_corners_inward,
        )
    except ImportError:
        from image_pre import (
            enhance_scan_effect,
            four_point_transform,
            get_precise_document_corners,
            shrink_corners_inward,
        )

    original, corners = get_precise_document_corners(input_path)
    if original is None or corners is None:
        raise ValueError("Unable to locate the four corners of the yellow board")

    corners_inset_float = shrink_corners_inward(corners, inset_ratio=0.04)
    warped = four_point_transform(original, corners_inset_float)
    result = enhance_scan_effect(warped)
    success, encoded = cv2.imencode(".jpg", result)
    if not success:
        raise ValueError("Failed to encode the preprocessed image")

    return "data:image/jpeg;base64," + base64.b64encode(encoded.tobytes()).decode("utf-8")


@app.on_event("startup")
def warmup_detector():
    load_detector()


@app.get("/health")
def health():
    load_detector()
    return {
        "status": "ok",
        "model_loaded": _detector is not None,
        "model_path": str(MODEL_PATH),
        "model_exists": MODEL_PATH.exists(),
        "model_error": _detector_error,
        "backbone": BACKBONE,
        "classes_path": str(CLASSES_PATH),
        "anchors_path": str(ANCHORS_PATH),
        "confidence": DETECTION_CONFIDENCE,
        "iou": DETECTION_IOU,
        "cuda_available": torch.cuda.is_available(),
    }


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    try:
        content = await file.read()
        image = Image.open(io.BytesIO(content)).convert("RGB")
        detections = get_detector().detect_image(image)
        return format_detections(detections)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/preprocess", response_class=PlainTextResponse)
async def preprocess(file: UploadFile = File(...)):
    suffix = Path(file.filename or "upload.jpg").suffix or ".jpg"
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
            temp_file.write(await file.read())
            temp_path = temp_file.name

        return preprocess_to_base64(temp_path)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
