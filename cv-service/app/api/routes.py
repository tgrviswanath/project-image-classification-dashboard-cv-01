import asyncio
from fastapi import APIRouter, HTTPException, UploadFile, File
from typing import List
from app.core.service import predict, predict_batch
from app.core.validate import validate_image

router = APIRouter(prefix="/api/v1/cv", tags=["classification"])


@router.post("/predict")
async def predict_single(file: UploadFile = File(...)):
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Empty file")
    validate_image(file, content)
    try:
        return await asyncio.get_running_loop().run_in_executor(None, predict, content)
    except FileNotFoundError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Inference error: {e}")


@router.post("/predict/batch")
async def predict_batch_endpoint(files: List[UploadFile] = File(...)):
    if not files:
        raise HTTPException(status_code=400, detail="No files provided")
    images, filenames = [], []
    for f in files:
        content = await f.read()
        validate_image(f, content)
        images.append(content)
        filenames.append(f.filename)
    try:
        results = await asyncio.get_running_loop().run_in_executor(None, predict_batch, images)
        return [{"filename": fn, **r} for fn, r in zip(filenames, results)]
    except FileNotFoundError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Inference error: {e}")
