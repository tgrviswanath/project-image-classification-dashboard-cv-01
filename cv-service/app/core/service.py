import pickle
import os
from app.core.preprocess import preprocess, preprocess_batch
from app.core.config import settings

_model = None


def get_model():
    global _model
    if _model is None:
        if not os.path.exists(settings.MODEL_PATH):
            raise FileNotFoundError(
                "Model not found. Run: python train.py inside cv-service/"
            )
        with open(settings.MODEL_PATH, "rb") as f:
            _model = pickle.load(f)
    return _model


def predict(image_bytes: bytes) -> dict:
    model = get_model()
    features = preprocess(image_bytes)
    label = model.predict(features)[0]
    proba = model.predict_proba(features)[0]
    confidence = round(float(max(proba)) * 100, 2)
    classes = model.classes_.tolist()
    top3 = sorted(
        [{"label": c, "confidence": round(float(p) * 100, 2)} for c, p in zip(classes, proba)],
        key=lambda x: x["confidence"], reverse=True
    )[:3]
    return {"label": label, "confidence": confidence, "top3": top3}


def predict_batch(images: list[bytes]) -> list[dict]:
    model = get_model()
    features = preprocess_batch(images)
    labels = model.predict(features)
    probas = model.predict_proba(features)
    classes = model.classes_.tolist()
    results = []
    for label, proba in zip(labels, probas):
        confidence = round(float(max(proba)) * 100, 2)
        top3 = sorted(
            [{"label": c, "confidence": round(float(p) * 100, 2)} for c, p in zip(classes, proba)],
            key=lambda x: x["confidence"], reverse=True
        )[:3]
        results.append({"label": label, "confidence": confidence, "top3": top3})
    return results
