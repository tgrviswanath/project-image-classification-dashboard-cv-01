from fastapi import APIRouter, HTTPException, UploadFile, File
from typing import List
from app.core.service import predict_image, predict_batch
import httpx

router = APIRouter(prefix="/api/v1", tags=["classification"])


def _handle(e: Exception):
    if isinstance(e, httpx.ConnectError):
        raise HTTPException(status_code=503, detail="CV service unavailable")
    if isinstance(e, httpx.HTTPStatusError):
        raise HTTPException(status_code=e.response.status_code, detail=e.response.text)
    raise HTTPException(status_code=500, detail=str(e))


@router.post("/predict")
async def predict(file: UploadFile = File(...)):
    try:
        content = await file.read()
        return await predict_image(file.filename, content, file.content_type or "image/jpeg")
    except Exception as e:
        _handle(e)


@router.post("/predict/batch")
async def batch(files: List[UploadFile] = File(...)):
    try:
        file_tuples = []
        for f in files:
            content = await f.read()
            file_tuples.append((f.filename, content, f.content_type or "image/jpeg"))
        return await predict_batch(file_tuples)
    except Exception as e:
        _handle(e)
