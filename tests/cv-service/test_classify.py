from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
import numpy as np
from app.main import app

client = TestClient(app)


def _make_mock_model():
    mock = MagicMock()
    mock.predict.return_value = ["cat"]
    mock.predict_proba.return_value = np.array([[0.05]*9 + [0.55]])
    mock.classes_ = np.array([
        "airplane", "automobile", "bird", "cat", "deer",
        "dog", "frog", "horse", "ship", "truck"
    ])
    return mock


def _sample_image() -> bytes:
    from PIL import Image
    import io
    img = Image.new("RGB", (32, 32), color=(128, 64, 32))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


@patch("app.core.service.get_model", return_value=_make_mock_model())
def test_predict_single(mock_model):
    r = client.post(
        "/api/v1/cv/predict",
        files={"file": ("test.jpg", _sample_image(), "image/jpeg")},
    )
    assert r.status_code == 200
    data = r.json()
    assert "label" in data
    assert "confidence" in data
    assert "top3" in data
    assert len(data["top3"]) == 3


@patch("app.core.service.get_model", return_value=_make_mock_model())
def test_predict_batch(mock_model):
    img = _sample_image()
    r = client.post(
        "/api/v1/cv/predict/batch",
        files=[
            ("files", ("a.jpg", img, "image/jpeg")),
            ("files", ("b.jpg", img, "image/jpeg")),
        ],
    )
    assert r.status_code == 200
    data = r.json()
    assert len(data) == 2
    assert data[0]["filename"] == "a.jpg"


def test_predict_unsupported_format():
    r = client.post(
        "/api/v1/cv/predict",
        files={"file": ("test.gif", b"GIF89a", "image/gif")},
    )
    assert r.status_code == 400


def test_predict_empty_file():
    r = client.post(
        "/api/v1/cv/predict",
        files={"file": ("test.jpg", b"", "image/jpeg")},
    )
    assert r.status_code == 400
