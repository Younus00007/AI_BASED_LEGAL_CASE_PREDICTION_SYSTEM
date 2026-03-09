package Ai_Legal_case.ai_legal.repository;

import Ai_Legal_case.ai_legal.entity.LegalCase;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface LegalCaseRepository extends JpaRepository<LegalCase, Long> {

    // Cases by a specific user
    List<LegalCase> findByUserIdOrderBySubmittedAtDesc(Long userId);

    // Pending cases (for judge dashboard)
    List<LegalCase> findByStatusOrderBySubmittedAtDesc(LegalCase.CaseStatus status);

    // All valid predictions (non-null outcome)
    @Query("""
                SELECT l FROM LegalCase l
                WHERE l.outcome IS NOT NULL
                  AND l.confidence IS NOT NULL
                  AND l.judgmentType IS NOT NULL
                  AND l.caseDuration IS NOT NULL
                  AND l.predictionSource IS NOT NULL
                ORDER BY l.submittedAt DESC
            """)
    List<LegalCase> findValidCases();
}
