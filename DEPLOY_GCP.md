# GCP Deployment Guide — Project CV-01 Image Classification Dashboard

---

## GCP Services for Image Classification

### 1. Ready-to-Use AI (No Model Needed)

| Service                              | What it does                                                                 | When to use                                        |
|--------------------------------------|------------------------------------------------------------------------------|----------------------------------------------------|
| **Cloud Vision API**                 | Classify images into 1000+ categories with confidence scores                 | Replace your OpenCV + SVM pipeline                 |
| **Vertex AI AutoML Vision**          | Train a custom CIFAR-10 classifier — no code needed                          | When you need your exact 10 categories             |
| **Vertex AI Gemini Vision**          | Gemini Pro Vision for custom category classification via prompt              | When you need domain-specific categories           |

> **Cloud Vision API** is the direct replacement for your OpenCV + SVM pipeline. One API call returns labels + confidence scores — no model training required.

### 2. Host Your Own Model (Keep Current Stack)

| Service                    | What it does                                                        | When to use                                           |
|----------------------------|---------------------------------------------------------------------|-------------------------------------------------------|
| **Cloud Run**              | Run backend + cv-service containers — serverless, scales to zero    | Best match for your current microservice architecture |
| **Artifact Registry**      | Store your Docker images                                            | Used with Cloud Run or GKE                            |

### 3. Frontend Hosting

| Service                    | What it does                                                              |
|----------------------------|---------------------------------------------------------------------------| 
| **Firebase Hosting**       | Host your React frontend — free tier, auto CI/CD from GitHub              |

### 4. Supporting Services

| Service                        | Purpose                                                                   |
|--------------------------------|---------------------------------------------------------------------------|
| **Cloud Storage**              | Store uploaded images and classification results                          |
| **Secret Manager**             | Store API keys and connection strings instead of .env files               |
| **Cloud Monitoring + Logging** | Track classification latency, confidence scores, request volume           |

---

## Recommended Architecture

```
┌─────────────────────────────────────────────────────────────┐
│  Firebase Hosting — React Frontend                          │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTPS
┌──────────────────────▼──────────────────────────────────────┐
│  Cloud Run — Backend (FastAPI :8000)                        │
└──────────────────────┬──────────────────────────────────────┘
                       │ Internal HTTPS
        ┌──────────────┴──────────────┐
        │ Option A                    │ Option B
        ▼                             ▼
┌───────────────────┐    ┌────────────────────────────────────┐
│ Cloud Run         │    │ Cloud Vision API                   │
│ CV Service :8001  │    │ Managed image classification       │
│ OpenCV + SVM      │    │ No model training needed           │
└───────────────────┘    └────────────────────────────────────┘
```

---

## Prerequisites

```bash
gcloud auth login
gcloud projects create imgcls-project --name="Image Classification"
gcloud config set project imgcls-project
gcloud services enable run.googleapis.com artifactregistry.googleapis.com \
  secretmanager.googleapis.com vision.googleapis.com \
  storage.googleapis.com cloudbuild.googleapis.com
```

---

## Step 1 — Create Artifact Registry and Push Images

```bash
GCP_REGION=europe-west2
gcloud artifacts repositories create imgcls-repo \
  --repository-format=docker --location=$GCP_REGION
gcloud auth configure-docker $GCP_REGION-docker.pkg.dev
AR=$GCP_REGION-docker.pkg.dev/imgcls-project/imgcls-repo
docker build -f docker/Dockerfile.cv-service -t $AR/cv-service:latest ./cv-service
docker push $AR/cv-service:latest
docker build -f docker/Dockerfile.backend -t $AR/backend:latest ./backend
docker push $AR/backend:latest
```

---

## Step 2 — Deploy to Cloud Run

```bash
gcloud run deploy cv-service \
  --image $AR/cv-service:latest --region $GCP_REGION \
  --port 8001 --no-allow-unauthenticated \
  --min-instances 1 --max-instances 3 --memory 2Gi --cpu 1

CV_URL=$(gcloud run services describe cv-service --region $GCP_REGION --format "value(status.url)")

gcloud run deploy backend \
  --image $AR/backend:latest --region $GCP_REGION \
  --port 8000 --allow-unauthenticated \
  --min-instances 1 --max-instances 5 --memory 1Gi --cpu 1 \
  --set-env-vars CV_SERVICE_URL=$CV_URL
```

---

## Option B — Use Cloud Vision API

```python
from google.cloud import vision

client = vision.ImageAnnotatorClient()

CIFAR10_MAP = {
    "airplane": "airplane", "car": "automobile", "bird": "bird",
    "cat": "cat", "deer": "deer", "dog": "dog", "frog": "frog",
    "horse": "horse", "ship": "ship", "truck": "truck"
}

def classify(image_bytes: bytes) -> dict:
    image = vision.Image(content=image_bytes)
    response = client.label_detection(image=image, max_results=10)
    labels = response.label_annotations
    top = labels[0] if labels else type("L", (), {"description": "unknown", "score": 0})()
    label = CIFAR10_MAP.get(top.description.lower(), top.description.lower())
    return {
        "label": label,
        "confidence": round(top.score * 100, 2),
        "top3": [{"label": l.description.lower(), "confidence": round(l.score * 100, 2)} for l in labels[:3]]
    }
```

Add to requirements.txt: `google-cloud-vision>=3.7.0`

---

## Estimated Monthly Cost

| Service                    | Tier                  | Est. Cost          |
|----------------------------|-----------------------|--------------------|
| Cloud Run (backend)        | 1 vCPU / 1 GB         | ~$10–15/month      |
| Cloud Run (cv-service)     | 1 vCPU / 2 GB         | ~$12–18/month      |
| Artifact Registry          | Storage               | ~$1–2/month        |
| Firebase Hosting           | Free tier             | $0                 |
| Cloud Vision API           | 1k units free/month   | $0 (free tier)     |
| **Total (Option A)**       |                       | **~$23–35/month**  |
| **Total (Option B)**       |                       | **~$11–17/month**  |

For exact estimates → https://cloud.google.com/products/calculator

---

## Teardown

```bash
gcloud run services delete backend --region $GCP_REGION --quiet
gcloud run services delete cv-service --region $GCP_REGION --quiet
gcloud artifacts repositories delete imgcls-repo --location=$GCP_REGION --quiet
gcloud projects delete imgcls-project
```
