package Ai_Legal_case.ai_legal.repository;

import Ai_Legal_case.ai_legal.entity.LegalCase;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface LegalCaseRepository extends JpaRepository<LegalCase, Long> {

    // ✅ Return ONLY valid (non-null) predictions
    @Query("""
        SELECT l FROM LegalCase l
        WHERE l.outcome IS NOT NULL
          AND l.confidence IS NOT NULL
          AND l.judgmentType IS NOT NULL
          AND l.caseDuration IS NOT NULL
          AND l.predictionSource IS NOT NULL
    """)
    List<LegalCase> findValidCases();
}
