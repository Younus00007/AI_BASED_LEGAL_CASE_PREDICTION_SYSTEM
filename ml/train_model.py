# =============================================================
# train_model.py
# Train the OUTCOME prediction model (Win / Lose)
# =============================================================

import os
import sys
import re
import pandas as pd
import numpy as np
import nltk
import joblib

from nltk.corpus import stopwords
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)

# Download NLTK resources
nltk.download("stopwords", quiet=True)

# =============================================================
# Paths
# =============================================================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "processed", "final_ml_dataset.csv")
MODEL_DIR = os.path.join(BASE_DIR, "outputs", "models")

# =============================================================
# Text Cleaning
# =============================================================
stop_words = set(stopwords.words("english"))

# Add legal-specific stop words that don't help classification
legal_stopwords = {
    "court", "honourable", "hon", "justice", "bench", "shri",
    "smt", "versus", "appellant", "respondent", "petitioner",
    "page", "date", "judgment", "order", "para", "paragraph",
    "supreme", "india", "high", "learned", "counsel", "advocate",
}
stop_words.update(legal_stopwords)


def clean_text(text):
    """Clean and preprocess text for ML training."""
    if pd.isna(text):
        return ""

    text = str(text).lower()

    # Remove URLs
    text = re.sub(r"http\S+", " ", text)

    # Remove page references
    text = re.sub(r"page\s+\d+\s+of\s+\d+", " ", text)

    # Remove case citations like "(2005) 3 SCC 241"
    text = re.sub(r"\(\d{4}\)\s*\d+\s*[a-z]+\s*\d+", " ", text)

    # Remove section references for a cleaner general text
    # (but keep the surrounding context)
    text = re.sub(r"section\s+\d+[a-z]?", "section", text)

    # Keep only alphabets
    text = re.sub(r"[^a-z\s]", " ", text)

    # Remove extra spaces
    text = re.sub(r"\s+", " ", text).strip()

    # Remove stopwords
    text = " ".join(word for word in text.split() if word not in stop_words)

    return text


# =============================================================
# Main Training Pipeline
# =============================================================

def train():
    print("=" * 60)
    print("OUTCOME PREDICTION MODEL TRAINING")
    print("=" * 60)

    # --- Load Data ---
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(
            f"Dataset not found at: {DATA_PATH}\n"
            f"Run 'python -m ml.final_dataset' first."
        )

    df = pd.read_csv(DATA_PATH)
    print(f"\nDataset loaded: {len(df)} samples")

    # --- Check required columns ---
    for col in ["case_description", "outcome"]:
        if col not in df.columns:
            raise ValueError(f"Missing column '{col}'. Found: {df.columns.tolist()}")

    # --- Clean text ---
    print("Preprocessing text...")
    df["clean_text"] = df["case_description"].apply(clean_text)

    # Remove empty rows after cleaning
    df = df[df["clean_text"].str.len() > 50].reset_index(drop=True)
    print(f"After filtering: {len(df)} samples")

    # --- Encode Labels ---
    le = LabelEncoder()
    df["outcome_label"] = le.fit_transform(df["outcome"])
    print(f"Classes: {le.classes_}")
    print(f"Distribution:\n{df['outcome'].value_counts().to_string()}\n")

    # --- TF-IDF Feature Extraction ---
    tfidf = TfidfVectorizer(
        max_features=10000,
        ngram_range=(1, 2),
        sublinear_tf=True,       # Apply log normalization
        min_df=2,                # Ignore terms in < 2 docs
        max_df=0.95,             # Ignore terms in > 95% of docs
    )

    X = tfidf.fit_transform(df["clean_text"])
    y = df["outcome_label"]

    print(f"TF-IDF matrix shape: {X.shape}")

    # --- Train-Test Split ---
    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=0.2,
        random_state=42,
        stratify=y,
    )

    # --- Cross-Validation with Multiple Models ---
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    models = {
        "Logistic Regression": LogisticRegression(
            max_iter=2000,
            class_weight="balanced",
            C=1.0,
            solver="lbfgs",
        ),
        "LinearSVC": LinearSVC(
            class_weight="balanced",
            max_iter=3000,
            C=1.0,
        ),
        "Random Forest": RandomForestClassifier(
            n_estimators=200,
            class_weight="balanced",
            random_state=42,
            n_jobs=-1,
        ),
    }

    print("\n--- Cross-Validation Results (5-fold) ---")
    best_model_name = None
    best_cv_score = 0
    best_model = None

    for name, model in models.items():
        scores = cross_val_score(model, X_train, y_train, cv=cv, scoring="f1_macro")
        mean_score = scores.mean()
        print(f"  {name}: F1={mean_score:.4f} (±{scores.std():.4f})")

        if mean_score > best_cv_score:
            best_cv_score = mean_score
            best_model_name = name
            best_model = model

    print(f"\n✅ Best model: {best_model_name} (F1={best_cv_score:.4f})")

    # --- Train Best Model on Full Training Data ---
    best_model.fit(X_train, y_train)
    y_pred = best_model.predict(X_test)

    print(f"\n--- Test Set Results ({best_model_name}) ---")
    print(f"Accuracy:  {accuracy_score(y_test, y_pred):.4f}")
    print(f"F1 Macro:  {f1_score(y_test, y_pred, average='macro'):.4f}")
    print(f"\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=le.classes_, zero_division=0))
    print(f"Confusion Matrix:\n{confusion_matrix(y_test, y_pred)}")

    # --- Also train Logistic Regression for probability/confidence ---
    lr_model = LogisticRegression(
        max_iter=2000,
        class_weight="balanced",
        C=1.0,
        solver="lbfgs",
    )
    lr_model.fit(X_train, y_train)

    # --- Sample Prediction ---
    sample_text = """
    The appeal is allowed and the judgment of the High Court
    is set aside. The respondent is acquitted of all charges.
    """
    sample_clean = clean_text(sample_text)
    sample_vec = tfidf.transform([sample_clean])

    if hasattr(best_model, "predict"):
        sample_pred = best_model.predict(sample_vec)[0]
        predicted_label = le.inverse_transform([sample_pred])[0]

        # Use LR for confidence
        lr_prob = lr_model.predict_proba(sample_vec)[0]
        confidence = max(lr_prob) * 100

        print(f"\n--- Sample Prediction ---")
        print(f"Predicted Outcome: {predicted_label}")
        print(f"Confidence: {confidence:.2f}%")

    # --- Save Models ---
    os.makedirs(MODEL_DIR, exist_ok=True)

    joblib.dump(best_model, os.path.join(MODEL_DIR, "svm_model.pkl"))
    joblib.dump(lr_model, os.path.join(MODEL_DIR, "lr_model.pkl"))
    joblib.dump(tfidf, os.path.join(MODEL_DIR, "tfidf.pkl"))
    joblib.dump(le, os.path.join(MODEL_DIR, "label_encoder.pkl"))

    print(f"\n✅ Models saved to {MODEL_DIR}/")
    print("   - svm_model.pkl  (best outcome model)")
    print("   - lr_model.pkl   (for confidence scores)")
    print("   - tfidf.pkl      (vectorizer)")
    print("   - label_encoder.pkl")


if __name__ == "__main__":
    train()
