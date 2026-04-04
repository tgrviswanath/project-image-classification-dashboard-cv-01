# Project CV-01 - Image Classification Dashboard

Microservice CV system that classifies images into 10 CIFAR-10 categories using OpenCV preprocessing + scikit-learn SVM.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│  FRONTEND  (React - Port 3000)                              │
│  axios POST /api/v1/classify                                │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTP JSON
┌──────────────────────▼──────────────────────────────────────┐
│  BACKEND  (FastAPI - Port 8000)                             │
│  httpx POST /api/v1/cv/classify  →  calls cv-service        │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTP JSON
┌──────────────────────▼──────────────────────────────────────┐
│  CV SERVICE  (FastAPI - Port 8001)                          │
│  Loads model.pkl                                            │
│  OpenCV preprocess → TF-IDF flatten → SVM                   │
│  Returns { label, confidence, top3 }                        │
└─────────────────────────────────────────────────────────────┘
```

---

## Categories (CIFAR-10)

airplane · automobile · bird · cat · deer · dog · frog · horse · ship · truck

---

## Model Performance

Trained on CIFAR-10 (200 samples/class, 80/20 split):

```
Accuracy: ~60–65% (SVM on flattened grayscale — baseline)
```

---

## Tech Stack

| Layer | Tools |
|-------|-------|
| Frontend | React, MUI, Recharts |
| Backend | FastAPI, httpx |
| CV | OpenCV, scikit-learn (SVM RBF), Pillow |
| Dataset | CIFAR-10 (auto-downloaded) |
| Deployment | Docker, docker-compose |

---

## Prerequisites

- Python 3.12+
- Node.js — run `nvs use 20.14.0` before starting the frontend

---

## Local Run

### Step 1 — Train the CV model (run once)

```bash
cd cv-service
python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
python train.py
# Output: models/model.pkl
# Accuracy: ~60-65%
```

### Step 2 — Start CV Service (Terminal 1)

```bash
cd cv-service
venv\Scripts\activate
uvicorn app.main:app --reload --port 8001
```

Verify: http://localhost:8001/health → `{"status":"ok"}`

### Step 3 — Start Backend (Terminal 2)

```bash
cd backend
python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Verify: http://localhost:8000/health → `{"status":"ok"}`

### Step 4 — Start Frontend (Terminal 3)

```bash
cd frontend
npm install && npm start
```

Opens at: http://localhost:3000

---

## Environment Files

### `backend/.env`

```
APP_NAME=Image Classification API
APP_VERSION=1.0.0
ALLOWED_ORIGINS=["http://localhost:3000"]
CV_SERVICE_URL=http://localhost:8001
```

### `frontend/.env`

```
REACT_APP_API_URL=http://localhost:8000
```

---

## Docker Run

```bash
# Train model first
cd cv-service && python train.py
cd ..
docker-compose up --build
```

| Service | URL |
|---------|-----|
| Frontend | http://localhost:3000 |
| Backend API docs | http://localhost:8000/docs |
| CV Service docs | http://localhost:8001/docs |

---

## Run Tests

```bash
cd cv-service && venv\Scripts\activate
pytest ../tests/cv-service/ -v

cd backend && venv\Scripts\activate
pytest ../tests/backend/ -v
```

---

## Project Structure

```
project-image-classification-dashboard-cv-01/
├── frontend/                    ← React (Port 3000)
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   │   ├── SingleClassifyPage.jsx
│   │   │   └── BatchClassifyPage.jsx
│   │   ├── services/classifyApi.js
│   │   └── App.jsx
│   └── package.json
│
├── backend/                     ← FastAPI (Port 8000)
│   ├── app/
│   │   ├── api/routes.py
│   │   ├── core/service.py      ← httpx → cv-service
│   │   ├── core/config.py
│   │   └── main.py
│   └── requirements.txt
│
├── cv-service/                  ← FastAPI CV (Port 8001)
│   ├── app/
│   │   ├── api/routes.py
│   │   ├── core/preprocess.py   ← OpenCV preprocessing
│   │   ├── core/service.py      ← loads model, runs inference
│   │   └── main.py
│   ├── models/                  ← model.pkl (after train.py)
│   ├── train.py                 ← run once to generate model
│   └── requirements.txt
│
├── samples/                     ← ready-to-use test images
├── tests/
│   ├── backend/
│   └── cv-service/
├── docker/
├── docker-compose.yml
└── .github/workflows/ci.yml
```

---

## API Reference

```
POST /api/v1/classify
Body:     { "image": "<base64>" }
Response: { "label": "cat", "confidence": 72.4, "top3": [...] }

POST /api/v1/classify/batch
Body:     { "images": ["<base64>", ...] }
Response: [{ "label": "...", "confidence": ..., "top3": [...] }]
```
