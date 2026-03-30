"""
Image preprocessor for classification.
- Accepts raw image bytes (JPEG/PNG/BMP/WEBP)
- Resizes to IMAGE_SIZE x IMAGE_SIZE
- Converts to grayscale for simpler features
- Flattens to 1D feature vector for scikit-learn
"""
import numpy as np
from PIL import Image
import io
from app.core.config import settings


def preprocess(image_bytes: bytes) -> np.ndarray:
    img = Image.open(io.BytesIO(image_bytes)).convert("L")  # grayscale
    img = img.resize((settings.IMAGE_SIZE, settings.IMAGE_SIZE))
    arr = np.array(img, dtype=np.float32) / 255.0            # normalize 0-1
    return arr.flatten().reshape(1, -1)                       # (1, 64*64)


def preprocess_batch(images: list[bytes]) -> np.ndarray:
    return np.vstack([preprocess(b) for b in images])
