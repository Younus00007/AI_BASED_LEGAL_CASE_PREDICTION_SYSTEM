package Ai_Legal_case.ai_legal.controller;

import Ai_Legal_case.ai_legal.entity.User;
import Ai_Legal_case.ai_legal.repository.UserRepository;
import org.springframework.web.bind.annotation.*;

@RestController
public class TestController {

    private final UserRepository userRepository;

    public TestController(UserRepository userRepository) {
        this.userRepository = userRepository;
    }
}
