"""YOLO 检测核心"""

from ultralytics import YOLO
from config import MODEL_NAME


_model = None


def get_model():
    global _model
    if _model is None:
        _model = YOLO(MODEL_NAME)
    return _model


def detect(image_path, supported_fruits):
    """对图片进行推理，返回各水果的数量统计"""
    model = get_model()
    results = model(image_path)[0]

    counts = {}
    if results.boxes is None:
        return counts

    for box in results.boxes:
        cls_id = int(box.cls[0])
        name = model.names[cls_id]
        if name in supported_fruits:
            counts[name] = counts.get(name, 0) + 1

    return counts
