package com.example.lunchbox;

import java.util.List;
import java.util.Optional;

import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Component;

@Component
public class StudentStore {
    private final JdbcClient jdbc;

    public StudentStore(JdbcClient jdbc) {
        this.jdbc = jdbc;
    }

    public void add(Student student) {
        jdbc.sql("INSERT INTO students (name, password_hash, role) VALUES (:name, :hash, :role)")
                .param("name", student.name())
                .param("hash", student.passwordHash())
                .param("role", student.role())
                .update();
    }

    public Optional<Student> find(String name) {
        return jdbc.sql("SELECT name, password_hash, role FROM students WHERE name = :name")
                .param("name", name)
                .query(Student.class)
                .optional();
    }

    public List<Student> all() {
        return jdbc.sql("SELECT name, password_hash, role FROM students")
                .query(Student.class)
                .list();
    }
}
