package Ai_Legal_case.ai_legal.controller;

import Ai_Legal_case.ai_legal.entity.User;
import Ai_Legal_case.ai_legal.service.UserService;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.*;
import java.util.stream.Collectors;

@RestController
@RequestMapping("/api/admin")
@CrossOrigin(origins = "*")
public class AdminController {

    private final UserService userService;

    public AdminController(UserService userService) {
        this.userService = userService;
    }

    // ===== Create Judge Account (Admin only) =====
    @PostMapping("/create-judge")
    public ResponseEntity<?> createJudge(
            @RequestHeader("X-User-Role") String role,
            @RequestBody Map<String, String> body) {

        if (!"ADMIN".equals(role)) {
            return ResponseEntity.status(403).body(Map.of("error", "Only admins can create judges"));
        }

        try {
            String name = body.get("name");
            String email = body.get("email");
            String password = body.get("password");

            if (name == null || email == null || password == null) {
                return ResponseEntity.badRequest().body(Map.of("error", "Name, email and password are required"));
            }

            User judge = userService.registerJudge(name, email, password);

            Map<String, Object> response = new HashMap<>();
            response.put("id", judge.getId());
            response.put("name", judge.getName());
            response.put("email", judge.getEmail());
            response.put("role", judge.getRole().name());
            return ResponseEntity.ok(response);
        } catch (RuntimeException e) {
            return ResponseEntity.badRequest().body(Map.of("error", e.getMessage()));
        }
    }

    // ===== Get all users =====
    @GetMapping("/users")
    public ResponseEntity<?> getAllUsers(@RequestHeader("X-User-Role") String role) {
        if (!"ADMIN".equals(role)) {
            return ResponseEntity.status(403).body(Map.of("error", "Admin access required"));
        }

        List<Map<String, Object>> users = userService.getAllUsers().stream()
                .map(u -> {
                    Map<String, Object> m = new HashMap<>();
                    m.put("id", u.getId());
                    m.put("name", u.getName());
                    m.put("email", u.getEmail());
                    m.put("role", u.getRole().name());
                    return m;
                })
                .collect(Collectors.toList());

        return ResponseEntity.ok(users);
    }

    // ===== Delete user =====
    @DeleteMapping("/users/{id}")
    public ResponseEntity<?> deleteUser(
            @RequestHeader("X-User-Role") String role,
            @PathVariable Long id) {

        if (!"ADMIN".equals(role)) {
            return ResponseEntity.status(403).body(Map.of("error", "Admin access required"));
        }

        userService.deleteUser(id);
        return ResponseEntity.ok(Map.of("message", "User deleted"));
    }
}
