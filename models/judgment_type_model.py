# =============================================================
# judgment_type_model.py
# Train the JUDGMENT TYPE prediction model
# =============================================================

import os
import sys
import re
import pandas as pd
import nltk
import joblib

from nltk.corpus import stopwords
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report, f1_score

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
stop_words.update({
    "court", "honourable", "hon", "justice", "bench", "shri",
    "smt", "versus", "appellant", "respondent", "petitioner",
    "page", "date", "judgment", "order", "para", "paragraph",
    "supreme", "india", "high", "learned", "counsel", "advocate",
})


def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"http\S+", " ", text)
    text = re.sub(r"page\s+\d+\s+of\s+\d+", " ", text)
    text = re.sub(r"\(\d{4}\)\s*\d+\s*[a-z]+\s*\d+", " ", text)
    text = re.sub(r"[^a-z\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    text = " ".join(w for w in text.split() if w not in stop_words)
    return text


# =============================================================
# Training Pipeline
# =============================================================

def train():
    print("=" * 60)
    print("JUDGMENT TYPE PREDICTION MODEL TRAINING")
    print("=" * 60)

    df = pd.read_csv(DATA_PATH)
    print(f"\nDataset loaded: {len(df)} samples")

    # Drop missing
    df = df.dropna(subset=["judgment_type"])

    # Merge rare classes (< 5 samples) into "Other"
    MIN_SAMPLES = 5
    class_counts = df["judgment_type"].value_counts()
    rare_classes = class_counts[class_counts < MIN_SAMPLES].index.tolist()

    if rare_classes:
        print(f"Merging rare classes into 'Other': {rare_classes}")
        df["judgment_type"] = df["judgment_type"].apply(
            lambda x: "Other" if x in rare_classes else x
        )

    # Remove classes that still have < 2 samples (needed for stratify)
    class_counts = df["judgment_type"].value_counts()
    valid_classes = class_counts[class_counts >= 2].index
    df = df[df["judgment_type"].isin(valid_classes)].reset_index(drop=True)

    print(f"\nJudgment Type distribution:")
    print(df["judgment_type"].value_counts().to_string())

    # Clean text
    print("\nPreprocessing text...")
    df["clean_text"] = df["case_description"].apply(clean_text)
    df = df[df["clean_text"].str.len() > 50].reset_index(drop=True)

    # Encode labels
    le = LabelEncoder()
    df["judgment_label"] = le.fit_transform(df["judgment_type"])

    # TF-IDF
    tfidf = TfidfVectorizer(
        max_features=8000,
        ngram_range=(1, 2),
        sublinear_tf=True,
        min_df=2,
        max_df=0.95,
    )

    X = tfidf.fit_transform(df["clean_text"])
    y = df["judgment_label"]

    print(f"TF-IDF matrix shape: {X.shape}")

    # Train-Test Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=0.2,
        random_state=42,
        stratify=y,
    )

    # Cross-Validation
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    model = LogisticRegression(
        max_iter=2000,
        class_weight="balanced",
        C=1.0,
        solver="lbfgs",
        multi_class="multinomial",
    )

    cv_scores = cross_val_score(model, X_train, y_train, cv=cv, scoring="f1_macro")
    print(f"\nCross-Val F1 Macro: {cv_scores.mean():.4f} (±{cv_scores.std():.4f})")

    # Train final model
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    print(f"\n--- Test Set Results ---")
    print(f"Accuracy:  {accuracy_score(y_test, y_pred):.4f}")
    print(f"F1 Macro:  {f1_score(y_test, y_pred, average='macro', zero_division=0):.4f}")
    print(f"\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=le.classes_, zero_division=0))

    # Sample prediction
    sample_case = """
    The appeal is dismissed. The petitioner failed to
    establish sufficient grounds for interference.
    """
    sample_clean = clean_text(sample_case)
    sample_vec = tfidf.transform([sample_clean])
    pred_label = model.predict(sample_vec)[0]
    pred_judgment = le.inverse_transform([pred_label])[0]
    print(f"\n--- Sample Prediction ---")
    print(f"Predicted Judgment Type: {pred_judgment}")

    # Save
    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump(model, os.path.join(MODEL_DIR, "judgment_model.pkl"))
    joblib.dump(tfidf, os.path.join(MODEL_DIR, "judgment_tfidf.pkl"))
    joblib.dump(le, os.path.join(MODEL_DIR, "judgment_encoder.pkl"))

    print(f"\n✅ Judgment Type model saved to {MODEL_DIR}/")


if __name__ == "__main__":
    train()
