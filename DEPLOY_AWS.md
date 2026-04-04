# AWS Deployment Guide — Project CV-01 Image Classification Dashboard

---

## AWS Services for Image Classification

### 1. Ready-to-Use AI (No Model Needed)

| Service                    | What it does                                                                 | When to use                                        |
|----------------------------|------------------------------------------------------------------------------|----------------------------------------------------|
| **Amazon Rekognition**     | Classify images into 1000+ categories with confidence scores                 | Replace your OpenCV + SVM pipeline                 |
| **Amazon Bedrock**         | Claude/Titan vision for custom category classification via prompt            | When you need domain-specific categories           |
| **AWS SageMaker JumpStart**| One-click deploy of ResNet/EfficientNet for CIFAR-10 style classification    | When you need a managed inference endpoint         |

> **Amazon Rekognition** is the direct replacement for your OpenCV + SVM pipeline. One API call returns labels + confidence scores — no model training required.

### 2. Host Your Own Model (Keep Current Stack)

| Service                    | What it does                                                        | When to use                                           |
|----------------------------|---------------------------------------------------------------------|-------------------------------------------------------|
| **AWS App Runner**         | Run backend container — simplest, no VPC or cluster needed          | Quickest path to production                           |
| **Amazon ECS Fargate**     | Run backend + cv-service containers in a private VPC                | Best match for your current microservice architecture |
| **Amazon ECR**             | Store your Docker images                                            | Used with App Runner, ECS, or EKS                     |

### 3. Train and Manage Your Model

| Service                         | What it does                                                        | When to use                                           |
|---------------------------------|---------------------------------------------------------------------|-------------------------------------------------------|
| **AWS SageMaker**               | Train SVM/CNN on CIFAR-10, track experiments, deploy endpoints      | Upgrade your train.py to a full ML pipeline           |
| **SageMaker Managed Endpoints** | Serve your model.pkl as a REST endpoint                             | Replace cv-service with a managed inference endpoint  |

### 4. Frontend Hosting

| Service               | What it does                                                                  |
|-----------------------|-------------------------------------------------------------------------------|
| **Amazon S3**         | Host your React build as a static website                                     |
| **Amazon CloudFront** | CDN in front of S3 — HTTPS, low latency globally                              |

### 5. Supporting Services

| Service                  | Purpose                                                                   |
|--------------------------|---------------------------------------------------------------------------|
| **Amazon S3**            | Store uploaded images and classification results                          |
| **AWS Secrets Manager**  | Store API keys and connection strings instead of .env files               |
| **Amazon CloudWatch**    | Track classification latency, confidence scores, request volume           |

---

## Recommended Architecture

```
┌─────────────────────────────────────────────────────────────┐
│  S3 + CloudFront — React Frontend                           │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTPS
┌──────────────────────▼──────────────────────────────────────┐
│  AWS App Runner / ECS Fargate — Backend (FastAPI :8000)     │
└──────────────────────┬──────────────────────────────────────┘
                       │ Internal
        ┌──────────────┴──────────────┐
        │ Option A                    │ Option B
        ▼                             ▼
┌───────────────────┐    ┌────────────────────────────────────┐
│ ECS Fargate       │    │ Amazon Rekognition                 │
│ CV Service :8001  │    │ Managed image classification       │
│ OpenCV + SVM      │    │ No model training needed           │
└───────────────────┘    └────────────────────────────────────┘
```

---

## Prerequisites

```bash
aws configure
AWS_REGION=eu-west-2
AWS_ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
```

---

## Step 1 — Create ECR and Push Images

```bash
aws ecr create-repository --repository-name imgcls/cv-service --region $AWS_REGION
aws ecr create-repository --repository-name imgcls/backend --region $AWS_REGION
ECR=$AWS_ACCOUNT.dkr.ecr.$AWS_REGION.amazonaws.com
aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $ECR
docker build -f docker/Dockerfile.cv-service -t $ECR/imgcls/cv-service:latest ./cv-service
docker push $ECR/imgcls/cv-service:latest
docker build -f docker/Dockerfile.backend -t $ECR/imgcls/backend:latest ./backend
docker push $ECR/imgcls/backend:latest
```

---

## Step 2 — Upload Model to S3

```bash
aws s3 mb s3://imgcls-models-$AWS_ACCOUNT --region $AWS_REGION
aws s3 cp cv-service/models/model.pkl s3://imgcls-models-$AWS_ACCOUNT/models/model.pkl
```

---

## Step 3 — Deploy with App Runner

```bash
aws apprunner create-service \
  --service-name imgcls-backend \
  --source-configuration '{
    "ImageRepository": {
      "ImageIdentifier": "'$ECR'/imgcls/backend:latest",
      "ImageRepositoryType": "ECR",
      "ImageConfiguration": {
        "Port": "8000",
        "RuntimeEnvironmentVariables": {
          "CV_SERVICE_URL": "http://cv-service:8001"
        }
      }
    }
  }' \
  --instance-configuration '{"Cpu": "1 vCPU", "Memory": "2 GB"}' \
  --region $AWS_REGION
```

---

## Option B — Use Amazon Rekognition

```python
import boto3, base64

rekognition = boto3.client("rekognition", region_name="eu-west-2")

CIFAR10_MAP = {
    "Airplane": "airplane", "Car": "automobile", "Bird": "bird",
    "Cat": "cat", "Deer": "deer", "Dog": "dog", "Frog": "frog",
    "Horse": "horse", "Ship": "ship", "Truck": "truck"
}

def classify(image_bytes: bytes) -> dict:
    response = rekognition.detect_labels(
        Image={"Bytes": image_bytes},
        MaxLabels=10,
        MinConfidence=50
    )
    labels = response["Labels"]
    top = labels[0] if labels else {"Name": "unknown", "Confidence": 0}
    label = CIFAR10_MAP.get(top["Name"], top["Name"].lower())
    return {
        "label": label,
        "confidence": round(top["Confidence"], 2),
        "top3": [{"label": l["Name"].lower(), "confidence": round(l["Confidence"], 2)} for l in labels[:3]]
    }
```

Add to requirements.txt: `boto3>=1.34.0`

---

## CI/CD — GitHub Actions

```yaml
name: Deploy to AWS
on:
  push:
    branches: [main]
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: aws-actions/configure-aws-credentials@v4
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: eu-west-2
      - uses: aws-actions/amazon-ecr-login@v2
      - run: |
          docker build -f docker/Dockerfile.backend \
            -t ${{ secrets.ECR_REGISTRY }}/imgcls/backend:${{ github.sha }} ./backend
          docker push ${{ secrets.ECR_REGISTRY }}/imgcls/backend:${{ github.sha }}
```

---

## Estimated Monthly Cost

| Service                    | Tier              | Est. Cost          |
|----------------------------|-------------------|--------------------|
| App Runner (backend)       | 1 vCPU / 2 GB     | ~$20–25/month      |
| App Runner (cv-service)    | 1 vCPU / 2 GB     | ~$20–25/month      |
| ECR + S3 + CloudFront      | Standard          | ~$3–7/month        |
| Amazon Rekognition         | 1M images free    | $0 (free tier)     |
| **Total (Option A)**       |                   | **~$43–57/month**  |
| **Total (Option B)**       |                   | **~$23–32/month**  |

For exact estimates → https://calculator.aws

---

## Teardown

```bash
aws ecr delete-repository --repository-name imgcls/backend --force
aws ecr delete-repository --repository-name imgcls/cv-service --force
aws s3 rm s3://imgcls-models-$AWS_ACCOUNT --recursive
aws s3 rb s3://imgcls-models-$AWS_ACCOUNT
```
