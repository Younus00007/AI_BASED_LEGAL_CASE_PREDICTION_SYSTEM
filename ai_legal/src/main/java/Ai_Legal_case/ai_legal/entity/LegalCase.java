package Ai_Legal_case.ai_legal.entity;

import jakarta.persistence.*;

@Entity
@Table(name = "legal_cases")
public class LegalCase {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(length = 2000)
    private String caseText;

    private String outcome;              // Win / Lose
    private String confidence;            // High / Medium / %
    private String judgmentType;           // Dismissal, Other
    private String caseDuration;           // Short / Medium / Long
    private String predictionSource;       // ML / GEN_AI

    @Column(length = 3000)
    private String legalReasoning;

    // 🔹 Getters & Setters
    public Long getId() {
        return id;
    }

    public String getCaseText() {
        return caseText;
    }

    public void setCaseText(String caseText) {
        this.caseText = caseText;
    }

    public String getOutcome() {
        return outcome;
    }

    public void setOutcome(String outcome) {
        this.outcome = outcome;
    }

    public String getConfidence() {
        return confidence;
    }

    public void setConfidence(String confidence) {
        this.confidence = confidence;
    }

    public String getJudgmentType() {
        return judgmentType;
    }

    public void setJudgmentType(String judgmentType) {
        this.judgmentType = judgmentType;
    }

    public String getCaseDuration() {
        return caseDuration;
    }

    public void setCaseDuration(String caseDuration) {
        this.caseDuration = caseDuration;
    }

    public String getPredictionSource() {
        return predictionSource;
    }

    public void setPredictionSource(String predictionSource) {
        this.predictionSource = predictionSource;
    }

    public String getLegalReasoning() {
        return legalReasoning;
    }

    public void setLegalReasoning(String legalReasoning) {
        this.legalReasoning = legalReasoning;
    }
}
