"""
Train image classifier on CIFAR-10 (subset for speed).
Uses HOG-like flattened pixel features + SVM.

Run:
    cd cv-service
    python train.py
"""
import pickle
import os
import numpy as np
from sklearn.svm import SVC
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
from PIL import Image
import urllib.request
import tarfile
import io

MODEL_DIR = "models"
MODEL_PATH = os.path.join(MODEL_DIR, "classifier.pkl")
os.makedirs(MODEL_DIR, exist_ok=True)

CIFAR10_LABELS = [
    "airplane", "automobile", "bird", "cat", "deer",
    "dog", "frog", "horse", "ship", "truck"
]
IMAGE_SIZE = 64
SAMPLES_PER_CLASS = 200   # 200 x 10 = 2000 total — fast training


def _load_cifar10_batch(path: str):
    import pickle as cpickle
    with open(path, "rb") as f:
        d = cpickle.load(f, encoding="bytes")
    images = d[b"data"].reshape(-1, 3, 32, 32).transpose(0, 2, 3, 1)
    labels = d[b"labels"]
    return images, labels


def _download_cifar10():
    url = "https://www.cs.toronto.edu/~kriz/cifar-10-python.tar.gz"
    dest = "data/cifar-10-python.tar.gz"
    os.makedirs("data", exist_ok=True)
    if not os.path.exists("data/cifar-10-batches-py"):
        print("Downloading CIFAR-10...")
        urllib.request.urlretrieve(url, dest)
        with tarfile.open(dest, "r:gz") as tar:
            tar.extractall("data/")
        print("Done.")


def _prepare_data():
    _download_cifar10()
    all_images, all_labels = [], []
    for i in range(1, 6):
        imgs, lbls = _load_cifar10_batch(f"data/cifar-10-batches-py/data_batch_{i}")
        all_images.append(imgs)
        all_labels.extend(lbls)
    images = np.concatenate(all_images)
    labels = np.array(all_labels)

    # Sample SAMPLES_PER_CLASS per class
    X, y = [], []
    for cls in range(10):
        idx = np.where(labels == cls)[0][:SAMPLES_PER_CLASS]
        for i in idx:
            img = Image.fromarray(images[i]).convert("L").resize((IMAGE_SIZE, IMAGE_SIZE))
            X.append(np.array(img, dtype=np.float32).flatten() / 255.0)
            y.append(CIFAR10_LABELS[cls])
    return np.array(X), np.array(y)


print("Preparing data...")
X, y = _prepare_data()
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

print(f"Training on {len(X_train)} samples, testing on {len(X_test)}...")
pipeline = Pipeline([
    ("scaler", StandardScaler()),
    ("svm", SVC(kernel="rbf", C=10, gamma="scale", probability=True, random_state=42)),
])
pipeline.fit(X_train, y_train)

print("\nEvaluation:")
y_pred = pipeline.predict(X_test)
print(classification_report(y_test, y_pred))

with open(MODEL_PATH, "wb") as f:
    pickle.dump(pipeline, f)
print(f"\nModel saved to {MODEL_PATH}")
