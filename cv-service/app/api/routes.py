from fastapi import APIRouter, HTTPException, UploadFile, File
from typing import List
from app.core.service import predict, predict_batch

router = APIRouter(prefix="/api/v1/cv", tags=["classification"])

ALLOWED = {"jpg", "jpeg", "png", "bmp", "webp"}


def _validate(filename: str):
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ALLOWED:
        raise HTTPException(status_code=400, detail=f"Unsupported image format: .{ext}")


@router.post("/predict")
async def predict_single(file: UploadFile = File(...)):
    _validate(file.filename)
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Empty file")
    try:
        return predict(content)
    except FileNotFoundError as e:
        raise HTTPException(status_code=503, detail=str(e))


@router.post("/predict/batch")
async def predict_batch_endpoint(files: List[UploadFile] = File(...)):
    if not files:
        raise HTTPException(status_code=400, detail="No files provided")
    images = []
    filenames = []
    for f in files:
        _validate(f.filename)
        content = await f.read()
        images.append(content)
        filenames.append(f.filename)
    try:
        results = predict_batch(images)
        return [{"filename": fn, **r} for fn, r in zip(filenames, results)]
    except FileNotFoundError as e:
        raise HTTPException(status_code=503, detail=str(e))
