import httpx
from app.core.config import settings

CV_URL = settings.CV_SERVICE_URL


async def predict_image(filename: str, content: bytes, content_type: str) -> dict:
    async with httpx.AsyncClient() as client:
        r = await client.post(
            f"{CV_URL}/api/v1/cv/predict",
            files={"file": (filename, content, content_type)},
            timeout=30.0,
        )
        r.raise_for_status()
        return r.json()


async def predict_batch(files: list[tuple]) -> list[dict]:
    """files: list of (filename, content, content_type)"""
    async with httpx.AsyncClient() as client:
        r = await client.post(
            f"{CV_URL}/api/v1/cv/predict/batch",
            files=[("files", (fn, ct, ctype)) for fn, ct, ctype in files],
            timeout=60.0,
        )
        r.raise_for_status()
        return r.json()
