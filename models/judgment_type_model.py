# =========================
# Judgment Type Prediction
# =========================

import pandas as pd
import re
import nltk
import os
import joblib

from nltk.corpus import stopwords
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report

# -------------------------
# Download NLTK resources
# -------------------------
nltk.download("stopwords")

# -------------------------
# Text Cleaning
# -------------------------
stop_words = set(stopwords.words("english"))

def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"http\S+", " ", text)
    text = re.sub(r"page\s+\d+\s+of\s+\d+", " ", text)
    text = re.sub(r"[^a-z\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    text = " ".join(word for word in text.split() if word not in stop_words)
    return text

# -------------------------
# Load Dataset (CORRECT PATH)
# -------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "processed", "final_ml_dataset.csv")

df = pd.read_csv(DATA_PATH)

# -------------------------
# Remove missing judgment_type
# -------------------------
df = df.dropna(subset=["judgment_type"])

# -------------------------
# REMOVE RARE CLASSES (CRITICAL FIX)
# -------------------------
class_counts = df["judgment_type"].value_counts()
valid_classes = class_counts[class_counts >= 2].index
df = df[df["judgment_type"].isin(valid_classes)]

# -------------------------
# Text Preprocessing
# -------------------------
df["clean_text"] = df["case_description"].apply(clean_text)

# -------------------------
# Encode Labels
# -------------------------
le = LabelEncoder()
df["judgment_label"] = le.fit_transform(df["judgment_type"])

# -------------------------
# TF-IDF Vectorization
# -------------------------
tfidf = TfidfVectorizer(
    max_features=6000,
    ngram_range=(1, 2)
)

X = tfidf.fit_transform(df["clean_text"])
y = df["judgment_label"]

# -------------------------
# Train-Test Split (STRATIFIED)
# -------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# -------------------------
# Train Model
# -------------------------
model = LogisticRegression(
    max_iter=2000,
    class_weight="balanced"
)

model.fit(X_train, y_train)

# -------------------------
# Evaluation
# -------------------------
y_pred = model.predict(X_test)

print("\n========== JUDGMENT TYPE RESULTS ==========")
print("Accuracy:", accuracy_score(y_test, y_pred))
print(classification_report(y_test, y_pred, zero_division=0))

# -------------------------
# Sample Prediction
# -------------------------
sample_case = """
The appeal is dismissed. The petitioner failed to
establish sufficient grounds for interference.
"""

sample_clean = clean_text(sample_case)
sample_vec = tfidf.transform([sample_clean])

pred_label = model.predict(sample_vec)[0]
pred_judgment = le.inverse_transform([pred_label])[0]

print("\n========== SAMPLE JUDGMENT TYPE ==========")
print("Predicted Judgment Type:", pred_judgment)

# -------------------------
# SAVE MODEL FILES (FOR FASTAPI)
# -------------------------
MODEL_DIR = os.path.join(BASE_DIR, "outputs", "models")
os.makedirs(MODEL_DIR, exist_ok=True)

joblib.dump(model, os.path.join(MODEL_DIR, "judgment_model.pkl"))
joblib.dump(tfidf, os.path.join(MODEL_DIR, "judgment_tfidf.pkl"))
joblib.dump(le, os.path.join(MODEL_DIR, "judgment_encoder.pkl"))

print("\n✅ Judgment Type model files saved successfully")
