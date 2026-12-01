# inference.py

import joblib
import numpy as np
from pathlib import Path
from scipy.sparse import hstack, csr_matrix
from stylometry import extract_stylometric_features


# ==========================================================
# 🔹 Load Model + Vectorizer (Correct Project Path)
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = BASE_DIR / "text_origin_classifier.pkl"
VECTORIZER_PATH = BASE_DIR / "tfidf_vectorizer.pkl"

model = joblib.load(MODEL_PATH)
vectorizer = joblib.load(VECTORIZER_PATH)
STYLO_KEYS = joblib.load(BASE_DIR / "stylometry_keys.pkl")


# ==========================================================
# 🔹 Label Mapping (Read directly from trained model)

LABEL_NAMES = ["Human", "AI Generated", "Humanized AI"]

LABEL_MAP = {
    int(cls): LABEL_NAMES[i]
    for i, cls in enumerate(model.classes_)
}


# ==========================================================
# 🔹 Prediction Function
# ==========================================================

def predict_text_origin(text: str):

    # Basic validation
    if not text or len(text.strip()) < 50:
        return {
            "status": "error",
            "message": "Text too short or invalid"
        }

    # ----------------------------
    # TF-IDF Features
    # ----------------------------
    X_tfidf = vectorizer.transform([text])

    # ----------------------------
    # Stylometric Features
    # ----------------------------
    style_dict = extract_stylometric_features(text)

    # Ensure numeric float values only
    style_features = np.array(
          [[float(style_dict[k]) for k in STYLO_KEYS]],
          dtype=np.float32
)

    style_sparse = csr_matrix(style_features)

    # ----------------------------
    # Combine Features
    # ----------------------------
    X_combined = hstack([X_tfidf, style_sparse])

    # ----------------------------
    # Model Prediction
    # ----------------------------
    prediction = int(model.predict(X_combined)[0])
    probabilities = model.predict_proba(X_combined)[0]

    labels = model.classes_

    # ----------------------------
    # Convert distribution safely
    # ----------------------------
    distribution = {
        LABEL_MAP[int(labels[i])]: round(float(probabilities[i]) * 100, 2)
        for i in range(len(labels))
    }

    confidence = round(float(max(probabilities)) * 100, 2)

    return {
        "status": "success",
        "predicted_label": LABEL_MAP[prediction],
        "confidence": confidence,
        "distribution": distribution
    }
