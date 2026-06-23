# -*- coding: utf-8 -*-
import json
import os
import sys
from pathlib import Path

import torch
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


def error_response(message):
    print(json.dumps({"error": message}, ensure_ascii=False))


def main():
    if len(sys.argv) < 2:
        error_response("未接收到图片路径")
        return

    image_path = Path(sys.argv[1])
    if not image_path.exists():
        error_response(f"图片文件不存在: {image_path}")
        return

    if not MODEL_PATH.exists():
        error_response(
            "模型权重不存在。请将权重文件放到 algorithm/weights/ 下，"
            "或设置环境变量 PEST_MODEL_PATH。"
        )
        return

    try:
        yolo = YOLO(
            model_path=str(MODEL_PATH),
            classes_path=str(CLASSES_PATH),
            anchors_path=str(ANCHORS_PATH),
            confidence=DETECTION_CONFIDENCE,
            iou=DETECTION_IOU,
            backbone=BACKBONE,
            cuda=torch.cuda.is_available(),
        )

        image = Image.open(image_path)
        detections = yolo.detect_image(image)

        results = []
        for left, top, right, bottom, conf, class_name in detections:
            results.append(
                {
                    "category": class_name,
                    "confidence": float(conf),
                    "bbox": [int(left), int(top), int(right), int(bottom)],
                }
            )

        print(json.dumps(results, ensure_ascii=False))
    except Exception as exc:
        error_response(str(exc))


if __name__ == "__main__":
    main()
