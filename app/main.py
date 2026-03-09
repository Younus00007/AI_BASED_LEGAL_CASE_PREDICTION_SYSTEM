import os
import re
import json
import joblib
from dotenv import load_dotenv

from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

# ===== GEN AI =====
from langchain_google_genai import ChatGoogleGenerativeAI

# =====================================================
# LOAD ENV VARIABLES
# =====================================================
load_dotenv()

print("🔥 LOADING HYBRID ML + GENAI FASTAPI BACKEND 🔥")

# =====================================================
# BASE DIRECTORIES
# =====================================================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(BASE_DIR, "outputs", "models")

# =====================================================
# LOAD ML MODELS
# =====================================================
svm_model = joblib.load(os.path.join(MODEL_DIR, "svm_model.pkl"))
tfidf = joblib.load(os.path.join(MODEL_DIR, "tfidf.pkl"))
label_encoder = joblib.load(os.path.join(MODEL_DIR, "label_encoder.pkl"))

judgment_model = joblib.load(os.path.join(MODEL_DIR, "judgment_model.pkl"))
judgment_tfidf = joblib.load(os.path.join(MODEL_DIR, "judgment_tfidf.pkl"))
judgment_encoder = joblib.load(os.path.join(MODEL_DIR, "judgment_encoder.pkl"))

duration_model = joblib.load(os.path.join(MODEL_DIR, "duration_model.pkl"))
duration_encoder = joblib.load(os.path.join(MODEL_DIR, "duration_encoder.pkl"))

# =====================================================
# LOAD GENAI MODEL
# =====================================================
genai_model = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.3,
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

# =====================================================
# FASTAPI APP
# =====================================================
app = FastAPI(
    title="AI Legal Case Prediction System",
    description="Hybrid ML + GenAI system for legal case outcome prediction",
    version="1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =====================================================
# REQUEST MODEL
# =====================================================
class CaseRequest(BaseModel):
    case_description: str

# =====================================================
# TEXT CLEANING (FOR ML)
# =====================================================
def clean_text(text: str):
    text = text.lower()
    text = re.sub(r"http\S+", " ", text)
    text = re.sub(r"page\s+\d+\s+of\s+\d+", " ", text)
    text = re.sub(r"[^a-z\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

# =====================================================
# GENAI ANALYSIS FUNCTION
# =====================================================
def analyze_with_genai(text: str):
    prompt = f"""
You are an expert Indian legal analyst.

Analyze the following case and return STRICT JSON with:
- predicted_outcome (Win or Lose)
- prediction_confidence (Low / Medium / High)
- judgment_type (Imprisonment / Fine / Dismissal / Acquittal / Compensation)
- estimated_case_duration (Short / Medium / Long)
- legal_reasoning (2–3 lines)
- relevant_laws (IPC / CrPC / CPC or Not specified)

Case Description:
\"\"\"{text}\"\"\"

Rules:
- Return ONLY JSON
- No markdown
"""

    response = genai_model.invoke(prompt)
    raw = response.content.strip()
    raw = raw.replace("```json", "").replace("```", "").strip()

    try:
        return json.loads(raw)
    except Exception:
        return {
            "predicted_outcome": "Unknown",
            "prediction_confidence": "Low",
            "judgment_type": "Not Determined",
            "estimated_case_duration": "Unknown",
            "legal_reasoning": "Unable to generate reasoning.",
            "relevant_laws": "Not specified"
        }
def generate_ml_reasoning(case_text, outcome, judgment_type, duration):
    prompt = f"""
You are a legal expert.

A Machine Learning model predicted the following:
- Outcome: {outcome}
- Judgment Type: {judgment_type}
- Case Duration: {duration}

Based on the case description below, explain WHY this outcome is likely.

Case Description:
\"\"\"{case_text}\"\"\"

Rules:
- Explain in 2–3 simple lines
- Do not mention Machine Learning
- Use legal reasoning language
- Return plain text (no JSON, no markdown)
"""

    response = genai_model.invoke(prompt)
    return response.content.strip()


# =====================================================
# ROUTES
# =====================================================
@app.get("/")
def home():
    return {
        "message": "AI Legal Case Prediction API Running",
        "available_endpoints": {
            "ML Prediction": "/predict/ml",
            "GenAI Prediction": "/predict/genai"
        }
    }

# =====================================================
# ML BASED PREDICTION
# =====================================================
@app.post("/predict/ml")
def predict_ml(request: CaseRequest):

    clean = clean_text(request.case_description)

    # Outcome
    vector = tfidf.transform([clean])
    decision_score = svm_model.decision_function(vector)[0]

    outcome = "Win" if decision_score > 0 else "Lose"
    confidence = round(min(abs(decision_score) * 10, 100), 2)

    # Judgment Type
    j_vec = judgment_tfidf.transform([clean])
    j_label = judgment_model.predict(j_vec)[0]
    judgment_type = judgment_encoder.inverse_transform([j_label])[0]

    # Case Duration
    text_length = len(clean.split())
    d_label = duration_model.predict([[text_length]])[0]
    case_duration = duration_encoder.inverse_transform([d_label])[0] 
    legal_reasoning = generate_ml_reasoning(
    request.case_description,
    outcome,
    judgment_type,
    case_duration
)

    return {
    "mode": "ML",
    "outcome": {
        "prediction": outcome,
        "confidence": f"{confidence}%"
    },
    "judgment_type": judgment_type,
    "estimated_case_duration": case_duration,
    "legal_reasoning": legal_reasoning
    }
    

# =====================================================
# GENAI BASED PREDICTION
# =====================================================
@app.post("/predict/genai")
def predict_genai(request: CaseRequest):
    result = analyze_with_genai(request.case_description)
    result["mode"] = "GenAI"
    return result

# =====================================================
# DIRECT RUN (IMPORTANT FIX)
# =====================================================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
