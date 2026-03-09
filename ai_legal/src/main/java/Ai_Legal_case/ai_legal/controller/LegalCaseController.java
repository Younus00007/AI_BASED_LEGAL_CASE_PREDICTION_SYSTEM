package Ai_Legal_case.ai_legal.controller;

import Ai_Legal_case.ai_legal.entity.LegalCase;
import Ai_Legal_case.ai_legal.service.LegalCaseService;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/cases")
@CrossOrigin(origins = "*")
public class LegalCaseController {

    private final LegalCaseService legalCaseService;

    public LegalCaseController(LegalCaseService legalCaseService) {
        this.legalCaseService = legalCaseService;
    }

    // ✅ Save prediction
    @PostMapping
    public LegalCase createCase(@RequestBody LegalCase legalCase) {
        return legalCaseService.saveCase(legalCase);
    }

    // ✅ Get ONLY valid history
    @GetMapping
    public List<LegalCase> getAllCases() {
        return legalCaseService.getAllCases();
    }

    // Optional: get by ID
    @GetMapping("/{id}")
    public LegalCase getCaseById(@PathVariable Long id) {
        return legalCaseService.getCaseById(id);
    }
}
