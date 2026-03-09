# =========================
# 1. Imports
# =========================
import os
import re
import pandas as pd
import nltk

from nltk.corpus import stopwords
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.svm import LinearSVC

import joblib

# Download stopwords (only first time it downloads)
nltk.download("stopwords")

# =========================
# 2. Text Cleaning Function
# =========================
stop_words = set(stopwords.words("english"))

def clean_text(text):
    if pd.isna(text):
        return ""

    text = str(text).lower()

    # remove URLs
    text = re.sub(r"http\S+", " ", text)

    # remove page references
    text = re.sub(r"page\s+\d+\s+of\s+\d+", " ", text)

    # remove common boilerplate
    remove_phrases = [
        "supreme court of india",
        "date of judgment",
        "citation"
    ]
    for phrase in remove_phrases:
        text = text.replace(phrase, " ")

    # keep only alphabets
    text = re.sub(r"[^a-z\s]", " ", text)

    # remove extra spaces
    text = re.sub(r"\s+", " ", text).strip()

    # remove stopwords
    text = " ".join(word for word in text.split() if word not in stop_words)

    return text


# =========================
# 3. Load Dataset (FIXED PATH)
# =========================
DATA_PATH = "data/processed/final_ml_dataset.csv"

if not os.path.exists(DATA_PATH):
    raise FileNotFoundError(
        f"Dataset not found at: {DATA_PATH}\n"
        f"Make sure the file exists inside data/processed/"
    )

df = pd.read_csv(DATA_PATH)

# Check required columns
required_cols = ["case_description", "outcome"]
for col in required_cols:
    if col not in df.columns:
        raise ValueError(f"Missing column '{col}' in dataset. Found columns: {df.columns.tolist()}")

# =========================
# 4. Apply NLP preprocessing
# =========================
df["clean_text"] = df["case_description"].apply(clean_text)

# =========================
# 5. Encode Labels
# =========================
le = LabelEncoder()
df["outcome_label"] = le.fit_transform(df["outcome"])

# =========================
# 6. Feature Extraction (TF-IDF)
# =========================
tfidf = TfidfVectorizer(
    max_features=5000,
    ngram_range=(1, 2)
)

X = tfidf.fit_transform(df["clean_text"])
y = df["outcome_label"]

# =========================
# 7. Train-Test Split
# =========================
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# =========================
# 8. Logistic Regression Model
# =========================
log_model = LogisticRegression(
    max_iter=1000,
    class_weight="balanced"
)

log_model.fit(X_train, y_train)
log_pred = log_model.predict(X_test)

print("\n========== LOGISTIC REGRESSION RESULTS ==========")
print("Accuracy:", accuracy_score(y_test, log_pred))
print(classification_report(y_test, log_pred, zero_division=0))
print("Confusion Matrix:\n", confusion_matrix(y_test, log_pred))

# =========================
# 9. SVM Model (FINAL MODEL)
# =========================
svm_model = LinearSVC(class_weight="balanced")

svm_model.fit(X_train, y_train)
svm_pred = svm_model.predict(X_test)

print("\n========== SVM RESULTS ==========")
print("Accuracy:", accuracy_score(y_test, svm_pred))
print(classification_report(y_test, svm_pred, zero_division=0))
print("Confusion Matrix:\n", confusion_matrix(y_test, svm_pred))

# =========================
# 10. Sample Prediction Demo
# =========================
sample_text = """
The appeal is allowed and the judgment of the High Court
is set aside. The respondent is acquitted of all charges.
"""

sample_text_clean = clean_text(sample_text)
sample_vector = tfidf.transform([sample_text_clean])

sample_prediction = svm_model.predict(sample_vector)[0]
predicted_label_name = le.inverse_transform([sample_prediction])[0]

print("\n========== SAMPLE PREDICTION ==========")
print("Predicted Outcome:", predicted_label_name)

# =========================
# 11. Confidence (Using Logistic Regression Probabilities)
# =========================
log_prob = log_model.predict_proba(sample_vector)[0]
confidence = max(log_prob) * 100

print("\n========== FINAL SYSTEM OUTPUT ==========")
print("Predicted Outcome:", predicted_label_name)
print("Prediction Confidence: {:.2f}%".format(confidence))

# =========================
# 12. Save Model + Vectorizer + Label Encoder
# =========================
os.makedirs("outputs/models", exist_ok=True)

joblib.dump(svm_model, "outputs/models/svm_model.pkl")
joblib.dump(tfidf, "outputs/models/tfidf.pkl")
joblib.dump(le, "outputs/models/label_encoder.pkl")

print("\n✅ Saved files:")
print(" - outputs/models/svm_model.pkl")
print(" - outputs/models/tfidf.pkl")
print(" - outputs/models/label_encoder.pkl")
