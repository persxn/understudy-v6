package com.example.lunchbox;

import java.net.URI;

import jakarta.validation.Valid;
import org.springframework.http.ResponseEntity;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class StudentController {
    private final StudentStore students;
    private final PasswordEncoder encoder;

    public StudentController(StudentStore students, PasswordEncoder encoder) {
        this.students = students;
        this.encoder = encoder;
    }

    @PostMapping("/students")
    public ResponseEntity<Account> register(@Valid @RequestBody RegisterRequest request) {
        System.out.println("new student: " + request.name());
        if (students.find(request.name()).isPresent()) {
            throw new NameTakenException(request.name());
        }
        String hash = encoder.encode(request.password());
        students.add(new Student(request.name(), hash, "STUDENT"));
        Account account = new Account(request.name(), "STUDENT");
        return ResponseEntity.created(URI.create("/students/" + request.name())).body(account);
    }
}
