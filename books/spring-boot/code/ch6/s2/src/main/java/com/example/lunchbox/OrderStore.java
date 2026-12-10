package com.example.lunchbox;

import java.util.List;

import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Component;

@Component
public class OrderStore {
    private final JdbcClient jdbc;

    public OrderStore(JdbcClient jdbc) {
        this.jdbc = jdbc;
    }

    public void save(Receipt receipt) {
        jdbc.sql("INSERT INTO orders (id, student, total) VALUES (:id, :student, :total)")
                .param("id", receipt.id())
                .param("student", receipt.student())
                .param("total", receipt.total())
                .update();
    }

    public List<Receipt> all() {
        return jdbc.sql("SELECT id, student, total FROM orders ORDER BY id")
                .query(Receipt.class)
                .list();
    }

    public Receipt find(int id) {
        List<Receipt> found = jdbc.sql("SELECT id, student, total FROM orders WHERE id = :id")
                .param("id", id)
                .query(Receipt.class)
                .list();
        if (found.isEmpty()) {
            throw new OrderNotFoundException(id);
        }
        return found.get(0);
    }

    public void remove(int id) {
        int rows = jdbc.sql("DELETE FROM orders WHERE id = :id")
                .param("id", id)
                .update();
        if (rows == 0) {
            throw new OrderNotFoundException(id);
        }
    }
}
