package Ai_Legal_case.ai_legal.service;

import Ai_Legal_case.ai_legal.entity.LegalCase;
import Ai_Legal_case.ai_legal.repository.LegalCaseRepository;
import org.springframework.stereotype.Service;

import java.util.List;

@Service
public class LegalCaseService {

    private final LegalCaseRepository legalCaseRepository;

    public LegalCaseService(LegalCaseRepository legalCaseRepository) {
        this.legalCaseRepository = legalCaseRepository;
    }

    public LegalCase saveCase(LegalCase legalCase) {
        return legalCaseRepository.save(legalCase);
    }

    // ✅ ONLY non-null records
    public List<LegalCase> getAllCases() {
        return legalCaseRepository.findValidCases();
    }

    public LegalCase getCaseById(Long id) {
        return legalCaseRepository.findById(id).orElse(null);
    }
}
