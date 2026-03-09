import { useState, useEffect } from "react";
import "./App.css";

// =============================================
// Confidence Ring Component
// =============================================
function ConfidenceRing({ value, isWin }) {
  const numVal = parseFloat(value) || 0;
  const radius = 30;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (numVal / 100) * circumference;

  return (
    <div className="confidence-ring">
      <svg viewBox="0 0 72 72">
        <circle className="ring-bg" cx="36" cy="36" r={radius} />
        <circle
          className="ring-fill"
          cx="36"
          cy="36"
          r={radius}
          strokeDasharray={circumference}
          strokeDashoffset={offset}
        />
      </svg>
      <div className="confidence-number">{Math.round(numVal)}%</div>
    </div>
  );
}

// =============================================
// Main App
// =============================================
export default function App() {
  const [mode, setMode] = useState("ml");
  const [text, setText] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [activeTab, setActiveTab] = useState("predict");
  const [sessionHistory, setSessionHistory] = useState([]);
  const [dbHistory, setDbHistory] = useState([]);

  useEffect(() => {
    setResult(null);
    setError("");
  }, [mode]);

  useEffect(() => {
    fetchDbHistory();
  }, []);

  const fetchDbHistory = async () => {
    try {
      const res = await fetch("http://localhost:8081/api/cases");
      const data = await res.json();
      setDbHistory(data.reverse());
    } catch {
      // DB might not be running
    }
  };

  const normalizeForBackend = (data) => ({
    outcome: data.outcome.prediction,
    confidence: data.outcome.confidence,
    judgmentType: data.judgment_type,
    caseDuration: data.estimated_case_duration,
    legalReasoning: data.legal_reasoning || "",
    predictionSource: data.mode === "ML" ? "ML" : "GEN_AI",
  });

  const savePrediction = async (payload) => {
    try {
      await fetch("http://localhost:8081/api/cases", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
    } catch {
      // silent
    }
  };

  const handleSubmit = async () => {
    if (!text.trim()) {
      setError("Please enter a case description to analyze.");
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
      await savePrediction(normalized);

      setSessionHistory((prev) => [
        { id: Date.now(), ...normalized },
        ...prev,
      ]);

      fetchDbHistory();
    } catch {
      setError("Prediction failed. Make sure the backend server is running.");
    } finally {
      setLoading(false);
    }
  };

  const getConfidenceNum = (conf) => parseFloat(String(conf).replace("%", "")) || 0;

  return (
    <div className="app-wrapper">
      {/* Floating Particles */}
      <div className="particles">
        {[...Array(8)].map((_, i) => (
          <div key={i} className="particle" />
        ))}
      </div>

      {/* ===== NAVBAR ===== */}
      <nav className="navbar">
        <div className="brand">
          <span className="brand-icon">⚖️</span>
          <div>
            <h1>YUKTI</h1>
            <div className="brand-subtitle">AI Legal Case Prediction</div>
          </div>
        </div>

        <div className="nav-tabs">
          <button
            className={`nav-tab ${activeTab === "predict" ? "active" : ""}`}
            onClick={() => setActiveTab("predict")}
          >
            ⚡ Predict
          </button>
          <button
            className={`nav-tab ${activeTab === "history" ? "active" : ""}`}
            onClick={() => setActiveTab("history")}
          >
            📜 History
          </button>
        </div>
      </nav>

      {/* ===== MAIN CONTENT ===== */}
      <main className="main-content">
        {/* ===== PREDICT TAB ===== */}
        {activeTab === "predict" && (
          <>
            {/* Mode Toggle */}
            <div className="mode-section">
              <span className={`mode-label ${mode === "ml" ? "ml-active" : "inactive"}`}>
                ML Engine
              </span>
              <div
                className={`toggle-track ${mode}`}
                onClick={() => setMode(mode === "ml" ? "genai" : "ml")}
              >
                <div className={`toggle-thumb ${mode}`} />
              </div>
              <span className={`mode-label ${mode === "genai" ? "genai-active" : "inactive"}`}>
                Gen AI
              </span>
            </div>

            {/* Input */}
            <div className="input-section">
              <div className="input-label">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
                  <polyline points="14 2 14 8 20 8" />
                  <line x1="16" y1="13" x2="8" y2="13" />
                  <line x1="16" y1="17" x2="8" y2="17" />
                  <polyline points="10 9 9 9 8 9" />
                </svg>
                Case Description
              </div>
              <textarea
                className="case-textarea"
                placeholder="Paste or type your legal case description here... Include details about the parties, facts, charges, and any relevant legal provisions for the most accurate prediction."
                value={text}
                onChange={(e) => setText(e.target.value)}
                disabled={loading}
              />
              <span className="char-count">{text.length} characters</span>
            </div>

            {/* Predict Button */}
            <button
              className="predict-btn"
              onClick={handleSubmit}
              disabled={loading}
            >
              <span className="btn-content">
                {loading ? (
                  "⏳ Analyzing..."
                ) : (
                  <>⚖️ Analyze Case</>
                )}
              </span>
            </button>

            {/* Loading */}
            {loading && (
              <div className="loading-overlay">
                <div className="scale-loader">
                  <div className="scale-bar" />
                  <div className="scale-bar" />
                  <div className="scale-bar" />
                  <div className="scale-bar" />
                  <div className="scale-bar" />
                </div>
                <span className="loading-text">
                  {mode === "ml"
                    ? "Running ML models on your case..."
                    : "AI is analyzing legal precedents..."
                  }
                </span>
              </div>
            )}

            {/* Error */}
            {error && <div className="error-toast">⚠️ {error}</div>}

            {/* ===== RESULTS ===== */}
            {!loading && result && (
              <div className="result-section">
                {/* Header */}
                <div className="result-header">
                  <h3>📋 Analysis Report</h3>
                  <span className={`result-mode-badge ${result.mode === "ML" ? "ml" : "genai"}`}>
                    {result.mode === "ML" ? "Machine Learning" : "Generative AI"}
                  </span>
                </div>

                {/* Outcome Hero */}
                <div className={`outcome-hero ${result.outcome.prediction === "Win" ? "win" : "lose"}`}>
                  <div className="outcome-icon">
                    {result.outcome.prediction === "Win" ? "✅" : "❌"}
                  </div>
                  <div className="outcome-details">
                    <div className="outcome-label">Predicted Outcome</div>
                    <div className="outcome-value">
                      {result.outcome.prediction === "Win"
                        ? "Case Likely to Succeed"
                        : "Case Likely to Fail"
                      }
                    </div>
                  </div>
                  <div className="confidence-section">
                    <ConfidenceRing
                      value={getConfidenceNum(result.outcome.confidence)}
                      isWin={result.outcome.prediction === "Win"}
                    />
                  </div>
                </div>

                {/* Detail Cards */}
                <div className="details-grid">
                  <div className="detail-card">
                    <div className="detail-icon">🔨</div>
                    <div className="detail-label">Judgment Type</div>
                    <div className="detail-value">{result.judgment_type}</div>
                  </div>

                  <div className="detail-card">
                    <div className="detail-icon">⏱️</div>
                    <div className="detail-label">Estimated Duration</div>
                    <div className="detail-value">{result.estimated_case_duration}</div>
                  </div>

                  <div className="detail-card">
                    <div className="detail-icon">📊</div>
                    <div className="detail-label">Confidence</div>
                    <div className="detail-value">{result.outcome.confidence}</div>
                  </div>
                </div>

                {/* Legal Reasoning */}
                {result.legal_reasoning && (
                  <div className="reasoning-card">
                    <div className="detail-icon">📝</div>
                    <div className="detail-label">Legal Reasoning</div>
                    <div className="reasoning-text">
                      {result.legal_reasoning}
                    </div>
                  </div>
                )}

                {/* Relevant Laws (GenAI only) */}
                {result.relevant_laws && (
                  <div className="laws-card">
                    <div className="detail-icon">📖</div>
                    <div className="detail-label">Relevant Laws</div>
                    <div className="detail-value">{result.relevant_laws}</div>
                  </div>
                )}
              </div>
            )}
          </>
        )}

        {/* ===== HISTORY TAB ===== */}
        {activeTab === "history" && (
          <div className="history-section">
            {/* Session History */}
            {sessionHistory.length > 0 && (
              <div className="history-group">
                <div className="history-group-title">
                  🕒 Current Session
                </div>
                {sessionHistory.map((item) => (
                  <div key={item.id} className="history-card">
                    <div className="history-card-header">
                      <span className={`history-outcome ${item.outcome?.toLowerCase()}`}>
                        {item.outcome === "Win" ? "✅" : "❌"} {item.outcome}
                      </span>
                      <span className={`history-source-badge ${item.predictionSource === "ML" ? "ml" : "genai"}`}>
                        {item.predictionSource}
                      </span>
                    </div>
                    <div className="history-details">
                      <div className="history-detail">
                        <span>Confidence</span>
                        {item.confidence}
                      </div>
                      <div className="history-detail">
                        <span>Judgment</span>
                        {item.judgmentType}
                      </div>
                      <div className="history-detail">
                        <span>Duration</span>
                        {item.caseDuration}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}

            {/* DB History */}
            <div className="history-group">
              <div className="history-group-title">
                📦 Saved Predictions
              </div>
              {dbHistory.length === 0 && sessionHistory.length === 0 && (
                <div className="empty-history">
                  <div className="empty-icon">📂</div>
                  <p>No predictions yet. Start analyzing cases!</p>
                </div>
              )}
              {dbHistory.map((item) => (
                <div key={item.id} className="history-card">
                  <div className="history-card-header">
                    <span className={`history-outcome ${item.outcome?.toLowerCase()}`}>
                      {item.outcome === "Win" ? "✅" : "❌"} {item.outcome}
                    </span>
                    <span className={`history-source-badge ${item.predictionSource === "ML" ? "ml" : "genai"}`}>
                      {item.predictionSource}
                    </span>
                  </div>
                  <div className="history-details">
                    <div className="history-detail">
                      <span>Confidence</span>
                      {item.confidence}
                    </div>
                    <div className="history-detail">
                      <span>Judgment</span>
                      {item.judgmentType}
                    </div>
                    <div className="history-detail">
                      <span>Duration</span>
                      {item.caseDuration}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </main>

      {/* ===== FOOTER ===== */}
      <footer className="app-footer">
        <p>
          <span className="gold">YUKTI</span> — AI Legal Case Prediction System
          &nbsp;•&nbsp; Powered by ML & Generative AI
        </p>
      </footer>
    </div>
  );
}
