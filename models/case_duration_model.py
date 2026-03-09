# =========================
# Case Duration Prediction
# =========================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
import joblib

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

# -------------------------
# Load Dataset (CORRECT PATH)
# -------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "processed", "final_ml_dataset.csv")

df = pd.read_csv(DATA_PATH)

# -------------------------
# Feature: Text Length
# -------------------------
df["text_length"] = df["case_description"].apply(
    lambda x: len(str(x).split())
)

# -------------------------
# Create Duration Labels
# -------------------------
def duration_label(length):
    if length <= 1500:
        return "Short"
    elif length <= 3500:
        return "Medium"
    else:
        return "Long"

df["case_duration"] = df["text_length"].apply(duration_label)

# -------------------------
# Encode Labels
# -------------------------
le = LabelEncoder()
df["duration_label"] = le.fit_transform(df["case_duration"])

X = df[["text_length"]]
y = df["duration_label"]

# -------------------------
# Train-Test Split
# -------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

# -------------------------
# Train Model
# -------------------------
model = LogisticRegression(max_iter=1000)
model.fit(X_train, y_train)

# -------------------------
# Predictions
# -------------------------
y_pred = model.predict(X_test)

# -------------------------
# Evaluation
# -------------------------
accuracy = accuracy_score(y_test, y_pred)
cm = confusion_matrix(y_test, y_pred)

print("\n========== CASE DURATION RESULTS ==========")
print(f"Accuracy: {accuracy * 100:.2f}%\n")
print("Classification Report:\n", classification_report(y_test, y_pred))
print("Confusion Matrix:\n", cm)

# -------------------------
# Accuracy Visualization
# -------------------------
plt.figure(figsize=(6, 4))
plt.bar(["Case Duration Model"], [accuracy])
plt.ylim(0, 1)
plt.ylabel("Accuracy")
plt.title("Case Duration Prediction Accuracy")
plt.text(0, accuracy + 0.02, f"{accuracy*100:.2f}%", ha='center')
plt.show()

# -------------------------
# Confusion Matrix Visualization
# -------------------------
plt.figure(figsize=(6, 5))
plt.imshow(cm)
plt.title("Confusion Matrix - Case Duration Prediction")
plt.colorbar()

classes = le.classes_
plt.xticks(range(len(classes)), classes)
plt.yticks(range(len(classes)), classes)

for i in range(len(cm)):
    for j in range(len(cm)):
        plt.text(j, i, cm[i, j], ha="center", va="center")

plt.xlabel("Predicted Label")
plt.ylabel("True Label")
plt.tight_layout()
plt.show()

# -------------------------
# Sample Prediction
# -------------------------
sample_length = 2800  # words
pred_label = model.predict([[sample_length]])[0]
pred_duration = le.inverse_transform([pred_label])[0]

print("\n========== SAMPLE CASE DURATION ==========")
print("Estimated Case Duration:", pred_duration)

# -------------------------
# SAVE MODEL FILES (FOR FASTAPI)
# -------------------------
MODEL_DIR = os.path.join(BASE_DIR, "outputs", "models")
os.makedirs(MODEL_DIR, exist_ok=True)

joblib.dump(model, os.path.join(MODEL_DIR, "duration_model.pkl"))
joblib.dump(le, os.path.join(MODEL_DIR, "duration_encoder.pkl"))

print("\n✅ Case Duration model files saved successfully")
