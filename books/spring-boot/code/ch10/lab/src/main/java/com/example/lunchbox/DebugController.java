package com.example.lunchbox;

import java.util.List;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class DebugController {
    private final StudentStore students;

    public DebugController(StudentStore students) {
        this.students = students;
    }

    @GetMapping("/debug/students")
    public List<Student> all() {
        return students.all();
    }
}
