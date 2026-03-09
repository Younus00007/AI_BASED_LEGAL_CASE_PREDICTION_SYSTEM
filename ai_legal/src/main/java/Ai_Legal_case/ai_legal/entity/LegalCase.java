package Ai_Legal_case.ai_legal.entity;

import jakarta.persistence.*;
import java.time.LocalDateTime;

@Entity
@Table(name = "legal_cases")
public class LegalCase {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    // ===== Who submitted this case =====
    private Long userId;
    private String userName;

    @Column(length = 5000)
    private String caseText;

    // ===== AI Prediction =====
    private String outcome; // Win / Lose
    private String confidence; // e.g. "75.5%"
    private String judgmentType; // Imprisonment, Dismissal, etc.
    private String caseDuration; // Short / Medium / Long
    private String predictionSource; // ML / GEN_AI

    @Column(length = 3000)
    private String legalReasoning;

    // ===== Judge Verdict =====
    @Enumerated(EnumType.STRING)
    private CaseStatus status = CaseStatus.PENDING;

    private String judgeVerdict; // Win / Lose (judge's final call)

    @Column(length = 3000)
    private String judgeRemarks; // Judge's explanation

    private Long judgeId;
    private String judgeName;

    private LocalDateTime submittedAt;
    private LocalDateTime reviewedAt;

    public enum CaseStatus {
        PENDING, REVIEWED
    }

    // ===== Lifecycle =====
    @PrePersist
    protected void onCreate() {
        this.submittedAt = LocalDateTime.now();
        if (this.status == null) {
            this.status = CaseStatus.PENDING;
        }
    }

    // ===== Getters & Setters =====
    public Long getId() {
        return id;
    }

    public Long getUserId() {
        return userId;
    }

    public void setUserId(Long userId) {
        this.userId = userId;
    }

    public String getUserName() {
        return userName;
    }

    public void setUserName(String userName) {
        this.userName = userName;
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

    public CaseStatus getStatus() {
        return status;
    }

    public void setStatus(CaseStatus status) {
        this.status = status;
    }

    public String getJudgeVerdict() {
        return judgeVerdict;
    }

    public void setJudgeVerdict(String judgeVerdict) {
        this.judgeVerdict = judgeVerdict;
    }

    public String getJudgeRemarks() {
        return judgeRemarks;
    }

    public void setJudgeRemarks(String judgeRemarks) {
        this.judgeRemarks = judgeRemarks;
    }

    public Long getJudgeId() {
        return judgeId;
    }

    public void setJudgeId(Long judgeId) {
        this.judgeId = judgeId;
    }

    public String getJudgeName() {
        return judgeName;
    }

    public void setJudgeName(String judgeName) {
        this.judgeName = judgeName;
    }

    public LocalDateTime getSubmittedAt() {
        return submittedAt;
    }

    public void setSubmittedAt(LocalDateTime submittedAt) {
        this.submittedAt = submittedAt;
    }

    public LocalDateTime getReviewedAt() {
        return reviewedAt;
    }

    public void setReviewedAt(LocalDateTime reviewedAt) {
        this.reviewedAt = reviewedAt;
    }
}
