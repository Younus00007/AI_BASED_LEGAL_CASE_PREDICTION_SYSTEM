package Ai_Legal_case.ai_legal.repository;

import Ai_Legal_case.ai_legal.entity.User;
import org.springframework.data.jpa.repository.JpaRepository;

public interface UserRepository extends JpaRepository<User, Long> {
}