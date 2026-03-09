package Ai_Legal_case.ai_legal.service;

import Ai_Legal_case.ai_legal.entity.LegalCase;
import Ai_Legal_case.ai_legal.entity.User;
import Ai_Legal_case.ai_legal.repository.LegalCaseRepository;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.List;

@Service
public class LegalCaseService {

    private final LegalCaseRepository legalCaseRepository;

    public LegalCaseService(LegalCaseRepository legalCaseRepository) {
        this.legalCaseRepository = legalCaseRepository;
    }

    // ===== Save a new case (with user info) =====
    public LegalCase saveCase(LegalCase legalCase) {
        return legalCaseRepository.save(legalCase);
    }

    // ===== Get all valid cases =====
    public List<LegalCase> getAllCases() {
        return legalCaseRepository.findValidCases();
    }

    // ===== Get cases by user =====
    public List<LegalCase> getCasesByUser(Long userId) {
        return legalCaseRepository.findByUserIdOrderBySubmittedAtDesc(userId);
    }

    // ===== Get pending cases (for judge) =====
    public List<LegalCase> getPendingCases() {
        return legalCaseRepository.findByStatusOrderBySubmittedAtDesc(
                LegalCase.CaseStatus.PENDING);
    }

    // ===== Get reviewed cases =====
    public List<LegalCase> getReviewedCases() {
        return legalCaseRepository.findByStatusOrderBySubmittedAtDesc(
                LegalCase.CaseStatus.REVIEWED);
    }

    // ===== Judge submits verdict =====
    public LegalCase submitVerdict(Long caseId, String verdict, String remarks, User judge) {
        LegalCase legalCase = legalCaseRepository.findById(caseId)
                .orElseThrow(() -> new RuntimeException("Case not found"));

        legalCase.setJudgeVerdict(verdict);
        legalCase.setJudgeRemarks(remarks);
        legalCase.setJudgeId(judge.getId());
        legalCase.setJudgeName(judge.getName());
        legalCase.setStatus(LegalCase.CaseStatus.REVIEWED);
        legalCase.setReviewedAt(LocalDateTime.now());

        return legalCaseRepository.save(legalCase);
    }

    // ===== Get case by ID =====
    public LegalCase getCaseById(Long id) {
        return legalCaseRepository.findById(id).orElse(null);
    }
}
