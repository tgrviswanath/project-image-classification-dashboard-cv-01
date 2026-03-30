from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch
from app.main import app

client = TestClient(app)

MOCK_RESULT = {
    "label": "cat",
    "confidence": 72.5,
    "top3": [
        {"label": "cat", "confidence": 72.5},
        {"label": "dog", "confidence": 15.3},
        {"label": "deer", "confidence": 8.1},
    ],
}
MOCK_BATCH = [
    {"filename": "a.jpg", **MOCK_RESULT},
    {"filename": "b.jpg", **MOCK_RESULT},
]


def test_health():
    r = client.get("/health")
    assert r.status_code == 200


@patch("app.core.service.predict_image", new_callable=AsyncMock, return_value=MOCK_RESULT)
def test_predict_endpoint(mock_pred):
    r = client.post(
        "/api/v1/predict",
        files={"file": ("test.jpg", b"fake", "image/jpeg")},
    )
    assert r.status_code == 200
    assert r.json()["label"] == "cat"
    assert r.json()["confidence"] == 72.5


@patch("app.core.service.predict_batch", new_callable=AsyncMock, return_value=MOCK_BATCH)
def test_batch_endpoint(mock_batch):
    r = client.post(
        "/api/v1/predict/batch",
        files=[
            ("files", ("a.jpg", b"fake", "image/jpeg")),
            ("files", ("b.jpg", b"fake", "image/jpeg")),
        ],
    )
    assert r.status_code == 200
    assert len(r.json()) == 2
