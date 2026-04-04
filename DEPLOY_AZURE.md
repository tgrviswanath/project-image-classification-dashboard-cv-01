# Azure Deployment Guide — Project CV-01 Image Classification Dashboard

---

## Azure Services for Image Classification

### 1. Ready-to-Use AI (No Model Needed)

| Service                              | What it does                                                                 | When to use                                        |
|--------------------------------------|------------------------------------------------------------------------------|----------------------------------------------------|
| **Azure AI Vision**                  | Classify images into 1000+ categories with confidence scores                 | Replace your OpenCV + SVM pipeline                 |
| **Azure Custom Vision**              | Train a custom CIFAR-10 classifier via UI — no code needed                   | When you need your exact 10 categories             |
| **Azure OpenAI Vision**              | GPT-4V for custom category classification via prompt                         | When you need domain-specific categories           |

> **Azure Custom Vision** is the direct replacement for your OpenCV + SVM pipeline. Upload CIFAR-10 images → train → deploy endpoint — no code needed.

### 2. Host Your Own Model (Keep Current Stack)

| Service                        | What it does                                                        | When to use                                           |
|--------------------------------|---------------------------------------------------------------------|-------------------------------------------------------|
| **Azure Container Apps**       | Run your 3 Docker containers (frontend, backend, cv-service)        | Best match for your current microservice architecture |
| **Azure Container Registry**   | Store your Docker images                                            | Used with Container Apps or AKS                       |

### 3. Train and Manage Your Model

| Service                        | What it does                                                              | When to use                                           |
|--------------------------------|---------------------------------------------------------------------------|-------------------------------------------------------|
| **Azure Machine Learning**     | Train SVM/CNN on CIFAR-10, track experiments, deploy endpoints            | Upgrade your train.py to a full ML pipeline           |
| **Azure Custom Vision**        | Train custom image classifier via UI — no code needed                     | Quick custom classifier without ML expertise          |

### 4. Frontend Hosting

| Service                   | What it does                                                               |
|---------------------------|----------------------------------------------------------------------------|
| **Azure Static Web Apps** | Host your React frontend — free tier available, auto CI/CD from GitHub     |

### 5. Supporting Services

| Service                       | Purpose                                                                  |
|-------------------------------|--------------------------------------------------------------------------|
| **Azure Blob Storage**        | Store uploaded images and classification results                         |
| **Azure Key Vault**           | Store API keys and connection strings instead of .env files              |
| **Azure Monitor + App Insights** | Track classification latency, confidence scores, request volume      |

---

## Recommended Architecture

```
┌─────────────────────────────────────────────────────────────┐
│  Azure Static Web Apps — React Frontend                     │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTPS
┌──────────────────────▼──────────────────────────────────────┐
│  Azure Container Apps — Backend (FastAPI :8000)             │
└──────────────────────┬──────────────────────────────────────┘
                       │ Internal
        ┌──────────────┴──────────────┐
        │ Option A                    │ Option B
        ▼                             ▼
┌───────────────────┐    ┌────────────────────────────────────┐
│ Container Apps    │    │ Azure Custom Vision                │
│ CV Service :8001  │    │ Managed image classification       │
│ OpenCV + SVM      │    │ No model training needed           │
└───────────────────┘    └────────────────────────────────────┘
```

---

## Prerequisites

```bash
az login
az group create --name rg-img-classification --location uksouth
az extension add --name containerapp --upgrade
```

---

## Step 1 — Create Container Registry and Push Images

```bash
az acr create --resource-group rg-img-classification --name imgclsacr --sku Basic --admin-enabled true
az acr login --name imgclsacr
ACR=imgclsacr.azurecr.io
docker build -f docker/Dockerfile.cv-service -t $ACR/cv-service:latest ./cv-service
docker push $ACR/cv-service:latest
docker build -f docker/Dockerfile.backend -t $ACR/backend:latest ./backend
docker push $ACR/backend:latest
```

---

## Step 2 — Upload Model to Blob Storage

```bash
az storage account create --name imgclsmodels --resource-group rg-img-classification --sku Standard_LRS
az storage container create --name models --account-name imgclsmodels
az storage blob upload --account-name imgclsmodels --container-name models --name model.pkl --file cv-service/models/model.pkl
```

---

## Step 3 — Deploy Container Apps

```bash
az containerapp env create --name imgcls-env --resource-group rg-img-classification --location uksouth

az containerapp create \
  --name cv-service --resource-group rg-img-classification \
  --environment imgcls-env --image $ACR/cv-service:latest \
  --registry-server $ACR --target-port 8001 --ingress internal \
  --min-replicas 1 --max-replicas 3 --cpu 1 --memory 2.0Gi

az containerapp create \
  --name backend --resource-group rg-img-classification \
  --environment imgcls-env --image $ACR/backend:latest \
  --registry-server $ACR --target-port 8000 --ingress external \
  --min-replicas 1 --max-replicas 5 --cpu 0.5 --memory 1.0Gi \
  --env-vars CV_SERVICE_URL=http://cv-service:8001
```

---

## Option B — Use Azure Custom Vision

```python
from azure.cognitiveservices.vision.customvision.prediction import CustomVisionPredictionClient
from msrest.authentication import ApiKeyCredentials

credentials = ApiKeyCredentials(in_headers={"Prediction-key": os.getenv("CUSTOM_VISION_KEY")})
predictor = CustomVisionPredictionClient(os.getenv("CUSTOM_VISION_ENDPOINT"), credentials)

def classify(image_bytes: bytes) -> dict:
    result = predictor.classify_image(
        project_id=os.getenv("CUSTOM_VISION_PROJECT_ID"),
        published_name="production",
        image_data=image_bytes
    )
    top = result.predictions[0]
    return {
        "label": top.tag_name,
        "confidence": round(top.probability * 100, 2),
        "top3": [{"label": p.tag_name, "confidence": round(p.probability * 100, 2)} for p in result.predictions[:3]]
    }
```

Add to requirements.txt: `azure-cognitiveservices-vision-customvision>=3.1.0`

---

## Estimated Monthly Cost

| Service                  | Tier      | Est. Cost         |
|--------------------------|-----------|-------------------|
| Container Apps (backend) | 0.5 vCPU  | ~$10–15/month     |
| Container Apps (cv-svc)  | 1 vCPU    | ~$15–20/month     |
| Container Registry       | Basic     | ~$5/month         |
| Static Web Apps          | Free      | $0                |
| Azure Custom Vision      | F0 free   | $0 (10k calls)    |
| **Total (Option A)**     |           | **~$30–40/month** |
| **Total (Option B)**     |           | **~$15–20/month** |

For exact estimates → https://calculator.azure.com

---

## Teardown

```bash
az group delete --name rg-img-classification --yes --no-wait
```
