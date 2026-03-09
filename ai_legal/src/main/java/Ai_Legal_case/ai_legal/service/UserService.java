package Ai_Legal_case.ai_legal.service;

import Ai_Legal_case.ai_legal.entity.User;
import Ai_Legal_case.ai_legal.repository.UserRepository;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.Optional;

@Service
public class UserService {

    private final UserRepository userRepository;
    private final BCryptPasswordEncoder passwordEncoder = new BCryptPasswordEncoder();

    public UserService(UserRepository userRepository) {
        this.userRepository = userRepository;
        seedAdmin();
    }

    // ===== Seed default admin on startup =====
    private void seedAdmin() {
        if (!userRepository.existsByEmail("admin@verdictvision.com")) {
            User admin = new User();
            admin.setName("Admin");
            admin.setEmail("admin@verdictvision.com");
            admin.setPassword(passwordEncoder.encode("admin123"));
            admin.setRole(User.Role.ADMIN);
            userRepository.save(admin);
        }
    }

    // ===== Register (USER only — self-registration) =====
    public User registerUser(String name, String email, String password) {
        if (userRepository.existsByEmail(email)) {
            throw new RuntimeException("Email already registered");
        }

        User user = new User();
        user.setName(name);
        user.setEmail(email);
        user.setPassword(passwordEncoder.encode(password));
        user.setRole(User.Role.USER);
        return userRepository.save(user);
    }

    // ===== Register JUDGE (Admin-only) =====
    public User registerJudge(String name, String email, String password) {
        if (userRepository.existsByEmail(email)) {
            throw new RuntimeException("Email already registered");
        }

        User judge = new User();
        judge.setName(name);
        judge.setEmail(email);
        judge.setPassword(passwordEncoder.encode(password));
        judge.setRole(User.Role.JUDGE);
        return userRepository.save(judge);
    }

    // ===== Login =====
    public User login(String email, String password) {
        Optional<User> userOpt = userRepository.findByEmail(email);
        if (userOpt.isEmpty()) {
            throw new RuntimeException("User not found");
        }

        User user = userOpt.get();
        if (!passwordEncoder.matches(password, user.getPassword())) {
            throw new RuntimeException("Invalid password");
        }

        return user;
    }

    // ===== Get all users =====
    public List<User> getAllUsers() {
        return userRepository.findAll();
    }

    // ===== Get users by role =====
    public List<User> getUsersByRole(User.Role role) {
        return userRepository.findByRole(role);
    }

    // ===== Get user by ID =====
    public User getUserById(Long id) {
        return userRepository.findById(id).orElse(null);
    }

    // ===== Delete user =====
    public void deleteUser(Long id) {
        userRepository.deleteById(id);
    }
}
