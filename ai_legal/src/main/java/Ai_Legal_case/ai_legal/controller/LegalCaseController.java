package Ai_Legal_case.ai_legal.controller;

import Ai_Legal_case.ai_legal.entity.LegalCase;
import Ai_Legal_case.ai_legal.entity.User;
import Ai_Legal_case.ai_legal.service.LegalCaseService;
import Ai_Legal_case.ai_legal.service.UserService;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/cases")
@CrossOrigin(origins = "*")
public class LegalCaseController {

    private final LegalCaseService legalCaseService;
    private final UserService userService;

    public LegalCaseController(LegalCaseService legalCaseService, UserService userService) {
        this.legalCaseService = legalCaseService;
        this.userService = userService;
    }

    // ===== Save a new case prediction =====
    @PostMapping
    public LegalCase createCase(@RequestBody LegalCase legalCase) {
        return legalCaseService.saveCase(legalCase);
    }

    // ===== Get ALL valid cases =====
    @GetMapping
    public List<LegalCase> getAllCases() {
        return legalCaseService.getAllCases();
    }

    // ===== Get cases by user ID =====
    @GetMapping("/my/{userId}")
    public List<LegalCase> getMyCases(@PathVariable Long userId) {
        return legalCaseService.getCasesByUser(userId);
    }

    // ===== Get PENDING cases (for judge dashboard) =====
    @GetMapping("/pending")
    public ResponseEntity<?> getPendingCases(@RequestHeader("X-User-Role") String role) {
        if (!"JUDGE".equals(role) && !"ADMIN".equals(role)) {
            return ResponseEntity.status(403).body(Map.of("error", "Judge access required"));
        }
        return ResponseEntity.ok(legalCaseService.getPendingCases());
    }

    // ===== Get REVIEWED cases =====
    @GetMapping("/reviewed")
    public List<LegalCase> getReviewedCases() {
        return legalCaseService.getReviewedCases();
    }

    // ===== Judge submits verdict =====
    @PostMapping("/{id}/verdict")
    public ResponseEntity<?> submitVerdict(
            @PathVariable Long id,
            @RequestHeader("X-User-Id") Long judgeId,
            @RequestHeader("X-User-Role") String role,
            @RequestBody Map<String, String> body) {

        if (!"JUDGE".equals(role)) {
            return ResponseEntity.status(403).body(Map.of("error", "Only judges can submit verdicts"));
        }

        String verdict = body.get("verdict");
        String remarks = body.get("remarks");

        if (verdict == null) {
            return ResponseEntity.badRequest().body(Map.of("error", "Verdict is required"));
        }

        User judge = userService.getUserById(judgeId);
        if (judge == null) {
            return ResponseEntity.badRequest().body(Map.of("error", "Judge not found"));
        }

        LegalCase updated = legalCaseService.submitVerdict(id, verdict, remarks, judge);
        return ResponseEntity.ok(updated);
    }

    // ===== Get case by ID =====
    @GetMapping("/{id}")
    public LegalCase getCaseById(@PathVariable Long id) {
        return legalCaseService.getCaseById(id);
    }
}
