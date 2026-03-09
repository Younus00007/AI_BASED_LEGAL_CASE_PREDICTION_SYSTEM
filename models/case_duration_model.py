# =============================================================
# case_duration_model.py
# Train the CASE DURATION prediction model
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
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report, f1_score
from scipy.sparse import hstack, csr_matrix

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
# Feature Engineering
# =============================================================

def extract_features(text):
    """
    Extract hand-crafted features from case text.
    Returns a dict of numeric features.
    """
    text_lower = text.lower()
    words = text_lower.split()

    # Word count
    word_count = len(words)

    # Count distinct sections/laws mentioned
    section_mentions = len(re.findall(r"section\s+\d+", text_lower))

    # Count party/name references (rough proxy for case complexity)
    party_words = sum(1 for w in words if w in {
        "appellant", "respondent", "petitioner", "accused",
        "complainant", "plaintiff", "defendant",
    })

    # Count citations to other cases
    citations = len(re.findall(r"\(\d{4}\)\s*\d+\s*[a-z]+\s*\d+", text_lower))

    # Has criminal elements
    is_criminal = 1 if re.search(
        r"(i\.?p\.?c|cr\.?p\.?c|criminal|murder|imprisonment|fir\s+no)", text_lower
    ) else 0

    # Number of dates mentioned (proxy for timeline/duration)
    dates = len(re.findall(r"\d{1,2}[./\-]\d{1,2}[./\-]\d{2,4}", text_lower))
    dates += len(re.findall(r"\d{1,2}(st|nd|rd|th)?\s+(january|february|march|april|may|june|july|august|september|october|november|december)\s*,?\s*\d{4}", text_lower))

    return {
        "word_count": word_count,
        "section_mentions": section_mentions,
        "party_words": party_words,
        "citations": citations,
        "is_criminal": is_criminal,
        "dates_mentioned": dates,
    }


# =============================================================
# Duration Labels
# =============================================================

def duration_label(row):
    """
    Assign duration label based on multiple signals.
    Uses word count + complexity features as proxy for case duration.
    """
    word_count = row["word_count"]
    sections = row["section_mentions"]
    citations = row["citations"]

    # Complexity score combines multiple factors
    complexity = word_count + (sections * 200) + (citations * 300)

    if complexity <= 2000:
        return "Short"
    elif complexity <= 5000:
        return "Medium"
    else:
        return "Long"


# =============================================================
# Training Pipeline
# =============================================================

def train():
    print("=" * 60)
    print("CASE DURATION PREDICTION MODEL TRAINING")
    print("=" * 60)

    df = pd.read_csv(DATA_PATH)
    print(f"\nDataset loaded: {len(df)} samples")

    # Clean text
    print("Preprocessing text...")
    df["clean_text"] = df["case_description"].apply(clean_text)

    # Extract features
    print("Extracting features...")
    features_df = df["case_description"].apply(
        lambda x: pd.Series(extract_features(str(x)))
    )
    df = pd.concat([df, features_df], axis=1)

    # Create duration labels
    df["case_duration"] = df.apply(duration_label, axis=1)

    print(f"\nDuration distribution:")
    print(df["case_duration"].value_counts().to_string())

    # Encode labels
    le = LabelEncoder()
    df["duration_label"] = le.fit_transform(df["case_duration"])

    # TF-IDF on text
    tfidf = TfidfVectorizer(
        max_features=5000,
        ngram_range=(1, 2),
        sublinear_tf=True,
        min_df=2,
        max_df=0.95,
    )
    X_text = tfidf.fit_transform(df["clean_text"])

    # Numeric features
    feature_cols = ["word_count", "section_mentions", "party_words",
                    "citations", "is_criminal", "dates_mentioned"]
    X_numeric = csr_matrix(df[feature_cols].values.astype(float))

    # Combine text + numeric features
    X = hstack([X_text, X_numeric])
    y = df["duration_label"]

    print(f"Combined feature matrix shape: {X.shape}")

    # Train-Test Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=0.2,
        random_state=42,
        stratify=y,
    )

    # Model
    model = RandomForestClassifier(
        n_estimators=200,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1,
    )

    # Cross-validation
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_val_score(model, X_train, y_train, cv=cv, scoring="f1_macro")
    print(f"\nCross-Val F1 Macro: {cv_scores.mean():.4f} (±{cv_scores.std():.4f})")

    # Train final
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    print(f"\n--- Test Set Results ---")
    print(f"Accuracy:  {accuracy_score(y_test, y_pred):.4f}")
    print(f"F1 Macro:  {f1_score(y_test, y_pred, average='macro', zero_division=0):.4f}")
    print(f"\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=le.classes_, zero_division=0))

    # Sample prediction
    sample_length = 2800
    sample_features = [sample_length, 5, 10, 3, 0, 4]  # mock features
    sample_text = "appeal dismissed no merit conviction upheld"
    sample_text_vec = tfidf.transform([sample_text])
    sample_numeric = csr_matrix([sample_features])
    sample_combined = hstack([sample_text_vec, sample_numeric])

    pred_label = model.predict(sample_combined)[0]
    pred_duration = le.inverse_transform([pred_label])[0]
    print(f"\n--- Sample Prediction ---")
    print(f"Estimated Case Duration: {pred_duration}")

    # Save models
    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump(model, os.path.join(MODEL_DIR, "duration_model.pkl"))
    joblib.dump(tfidf, os.path.join(MODEL_DIR, "duration_tfidf.pkl"))
    joblib.dump(le, os.path.join(MODEL_DIR, "duration_encoder.pkl"))

    print(f"\n✅ Case Duration model saved to {MODEL_DIR}/")


if __name__ == "__main__":
    train()
