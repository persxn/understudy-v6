package com.example.lunchbox;

import java.util.List;

import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.jdbc.support.GeneratedKeyHolder;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

@Component
public class OrderStore {
    private final JdbcClient jdbc;

    public OrderStore(JdbcClient jdbc) {
        this.jdbc = jdbc;
    }

    @Transactional
    public Receipt save(String student, int total, List<OrderLine> lines) {
        GeneratedKeyHolder keys = new GeneratedKeyHolder();
        jdbc.sql("INSERT INTO orders (student, total) VALUES (:student, :total)")
                .param("student", student)
                .param("total", total)
                .update(keys);
        int id = keys.getKey().intValue();
        for (OrderLine line : lines) {
            jdbc.sql("INSERT INTO order_lines (order_id, dish, quantity) VALUES (:orderId, :dish, :quantity)")
                    .param("orderId", id)
                    .param("dish", line.dish())
                    .param("quantity", line.quantity())
                    .update();
        }
        return new Receipt(id, student, total);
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

    @Transactional
    public void remove(int id) {
        jdbc.sql("DELETE FROM order_lines WHERE order_id = :id")
                .param("id", id)
                .update();
        int rows = jdbc.sql("DELETE FROM orders WHERE id = :id")
                .param("id", id)
                .update();
        if (rows == 0) {
            throw new OrderNotFoundException(id);
        }
    }
}
