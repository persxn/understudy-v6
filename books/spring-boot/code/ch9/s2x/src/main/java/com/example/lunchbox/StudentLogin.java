package com.example.lunchbox;

import java.util.Optional;

import org.springframework.security.core.userdetails.User;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.stereotype.Service;

@Service
public class StudentLogin implements UserDetailsService {
    private final StudentStore students;

    public StudentLogin(StudentStore students) {
        this.students = students;
    }

    @Override
    public UserDetails loadUserByUsername(String name) {
        Optional<Student> found = students.find(name);
        if (found.isEmpty()) {
            throw new UsernameNotFoundException(name);
        }
        Student student = found.get();
        return User.withUsername(student.name())
                .password(student.passwordHash())
                .roles(student.role())
                .build();
    }
}
