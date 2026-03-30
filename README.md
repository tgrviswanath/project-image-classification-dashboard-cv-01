# Project 01 - Image Classification Dashboard (CV)

Classify images into 10 CIFAR-10 categories using OpenCV + scikit-learn SVM.

## Architecture

```
Frontend :3000  →  Backend :8000  →  CV Service :8001
  React/MUI        FastAPI/httpx      FastAPI/OpenCV/sklearn
```

## Categories (CIFAR-10)
airplane · automobile · bird · cat · deer · dog · frog · horse · ship · truck

## What It Does

| Feature | Method | Tools |
|---|---|---|
| Image preprocessing | Grayscale + resize + flatten | OpenCV, Pillow |
| Classification | SVM (RBF kernel) | scikit-learn |
| Training data | CIFAR-10 (200 samples/class) | auto-downloaded |
| Output | label + confidence + top-3 | — |

## Local Run

```bash
# Terminal 1 - CV Service (train model first)
cd cv-service && python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
python train.py          # downloads CIFAR-10 + trains SVM (~2 min)
uvicorn app.main:app --reload --port 8001

# Terminal 2 - Backend
cd backend && python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Terminal 3 - Frontend
cd frontend && npm install && npm start
```

- CV Service docs: http://localhost:8001/docs
- Backend docs:   http://localhost:8000/docs
- UI:             http://localhost:3000

## Docker

```bash
# Train model first (required before Docker build)
cd cv-service && python train.py
docker-compose up --build
```

## Dataset
CIFAR-10 — auto-downloaded by `train.py` into `cv-service/data/`
