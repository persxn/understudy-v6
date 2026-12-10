package com.example.lunchbox;

import java.util.List;
import java.util.Optional;

import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

@Component
public class OrderStore {
    private final OrderRepository orders;
    private final JdbcClient jdbc;

    public OrderStore(OrderRepository orders, JdbcClient jdbc) {
        this.orders = orders;
        this.jdbc = jdbc;
    }

    @Transactional
    public Receipt save(String student, int total, List<OrderLine> lines) {
        Receipt saved = orders.save(new Receipt(null, student, total));
        for (OrderLine line : lines) {
            jdbc.sql("INSERT INTO order_lines (order_id, dish, quantity) VALUES (:orderId, :dish, :quantity)")
                    .param("orderId", saved.id())
                    .param("dish", line.dish())
                    .param("quantity", line.quantity())
                    .update();
        }
        return saved;
    }

    public List<Receipt> all() {
        return orders.findAll();
    }

    public Receipt find(int id) {
        Optional<Receipt> found = orders.findById(id);
        if (found.isEmpty()) {
            throw new OrderNotFoundException(id);
        }
        return found.get();
    }

    public List<Receipt> ofStudent(String student) {
        return orders.findByStudent(student);
    }

    @Transactional
    public void remove(int id) {
        if (!orders.existsById(id)) {
            throw new OrderNotFoundException(id);
        }
        jdbc.sql("DELETE FROM order_lines WHERE order_id = :id")
                .param("id", id)
                .update();
        orders.deleteById(id);
    }
}
