import { useState, useEffect } from "react";
import ToggleSwitch from "./components/ToggleSwitch";
import "./App.css";

export default function App() {
  const [mode, setMode] = useState("ml");
  const [text, setText] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // Tabs
  const [activeTab, setActiveTab] = useState("predict");

  // History
  const [sessionHistory, setSessionHistory] = useState([]);
  const [dbHistory, setDbHistory] = useState([]);

  // Clear result on mode switch
  useEffect(() => {
    setResult(null);
    setError("");
  }, [mode]);

  // Load DB history
  useEffect(() => {
    fetchDbHistory();
  }, []);

  const fetchDbHistory = async () => {
    try {
      const res = await fetch("http://localhost:8081/api/cases");
      const data = await res.json();
      setDbHistory(data.reverse());
    } catch (err) {
      console.error("Failed to fetch DB history");
    }
  };

  // Normalize prediction
  const normalizeForBackend = (data) => {
    if (data.mode === "ML") {
      return {
        outcome: data.outcome.prediction,
        confidence: data.outcome.confidence,
        judgmentType: data.judgment_type,
        caseDuration: data.estimated_case_duration,
        legalReasoning: data.legal_reasoning || "",
        predictionSource: "ML",
      };
    }

    return {
      outcome: data.predicted_outcome,
      confidence: data.prediction_confidence,
      judgmentType: data.judgment_type,
      caseDuration: data.estimated_case_duration,
      legalReasoning: data.legal_reasoning,
      predictionSource: "GEN_AI",
    };
  };

  // Save to backend
  const savePrediction = async (payload) => {
    try {
      await fetch("http://localhost:8081/api/cases", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
    } catch (err) {
      console.error("Failed to save prediction");
    }
  };

  // Submit handler
  const handleSubmit = async () => {
    if (!text.trim()) {
      setError("Please enter a case description.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    const endpoint =
      mode === "ml"
        ? "http://127.0.0.1:8000/predict/ml"
        : "http://127.0.0.1:8000/predict/genai";

    try {
      const res = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ case_description: text }),
      });

      if (!res.ok) throw new Error();

      const data = await res.json();
      setResult(data);

      const normalized = normalizeForBackend(data);

      // Save to DB
      await savePrediction(normalized);

      // Save to session history (FULL DATA)
      setSessionHistory((prev) => [
        {
          id: Date.now(),
          ...normalized,
        },
        ...prev,
      ]);

      fetchDbHistory();
    } catch {
      setError("Prediction failed. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className={`app ${mode}`}>
      <div className="glass">
        <h1>AI Legal Case Prediction</h1>

        {/* Tabs */}
        <div className="tabs">
          <button
            className={activeTab === "predict" ? "active" : ""}
            onClick={() => setActiveTab("predict")}
          >
            Predict
          </button>
          <button
            className={activeTab === "history" ? "active" : ""}
            onClick={() => setActiveTab("history")}
          >
            History
          </button>
        </div>

        {/* ================= PREDICT ================= */}
        {activeTab === "predict" && (
          <>
            <ToggleSwitch mode={mode} setMode={setMode} />

            <textarea
              placeholder="Enter case description..."
              value={text}
              onChange={(e) => setText(e.target.value)}
              disabled={loading}
            />

            <button onClick={handleSubmit} disabled={loading}>
              {loading ? "Analyzing..." : "Predict"}
            </button>

            {loading && (
              <div className="spinner">
                <div className="loader"></div>
                <p>Analyzing case, please wait...</p>
              </div>
            )}

            {error && <div className="toast error">{error}</div>}

            {!loading && result && (
              <div className="result">
                <h3>Prediction Result</h3>

                {result.mode === "ML" && (
                  <>
                    <p><b>Outcome:</b> {result.outcome.prediction}</p>
                    <p><b>Confidence:</b> {result.outcome.confidence}</p>
                    <p><b>Judgment Type:</b> {result.judgment_type}</p>
                    <p><b>Case Duration:</b> {result.estimated_case_duration}</p>
                    {result.legal_reasoning && (
                      <p><b>Legal Reasoning:</b> {result.legal_reasoning}</p>
                    )}
                  </>
                )}

                {result.mode === "GenAI" && (
                  <>
                    <p><b>Outcome:</b> {result.predicted_outcome}</p>
                    <p><b>Confidence:</b> {result.prediction_confidence}</p>
                    <p><b>Judgment Type:</b> {result.judgment_type}</p>
                    <p><b>Case Duration:</b> {result.estimated_case_duration}</p>
                    <p><b>Legal Reasoning:</b> {result.legal_reasoning}</p>
                    <p><b>Relevant Laws:</b> {result.relevant_laws}</p>
                  </>
                )}
              </div>
            )}
          </>
        )}

        {/* ================= HISTORY ================= */}
        {activeTab === "history" && (
          <div className="history">

            {sessionHistory.length > 0 && (
              <>
                <h3>🕒 Current Session</h3>
                {sessionHistory.map((item) => (
                  <div key={item.id} className="history-item">
                    <p><b>Source:</b> {item.predictionSource}</p>
                    <p><b>Outcome:</b> {item.outcome}</p>
                    <p><b>Confidence:</b> {item.confidence}</p>
                    <p><b>Judgment Type:</b> {item.judgmentType}</p>
                    <p><b>Case Duration:</b> {item.caseDuration}</p>
                    {item.legalReasoning && (
                      <p><b>Legal Reasoning:</b> {item.legalReasoning}</p>
                    )}
                  </div>
                ))}
              </>
            )}

            <h3>📦 Saved History</h3>
            {dbHistory.map((item) => (
              <div key={item.id} className="history-item">
                <p><b>Source:</b> {item.predictionSource}</p>
                <p><b>Outcome:</b> {item.outcome}</p>
                <p><b>Confidence:</b> {item.confidence}</p>
                <p><b>Judgment Type:</b> {item.judgmentType}</p>
                <p><b>Case Duration:</b> {item.caseDuration}</p>
                {item.legalReasoning && (
                  <p><b>Legal Reasoning:</b> {item.legalReasoning}</p>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
