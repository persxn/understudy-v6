package com.example.lunchbox;

import java.net.URI;
import java.util.List;

import jakarta.validation.Valid;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class OrderController {
    private final OrderService orderService;
    private final OrderStore orderStore;

    public OrderController(OrderService orderService, OrderStore orderStore) {
        this.orderService = orderService;
        this.orderStore = orderStore;
    }

    @GetMapping("/orders")
    public List<Receipt> all() {
        return orderStore.all();
    }

    @GetMapping("/orders/{id}")
    public Receipt one(@PathVariable int id) {
        return orderStore.find(id);
    }

    @GetMapping("/students/{name}/orders")
    public List<Receipt> ofStudent(@PathVariable String name) {
        return orderStore.ofStudent(name);
    }

    @PostMapping("/orders")
    public ResponseEntity<Receipt> place(@Valid @RequestBody OrderRequest request) {
        int total = orderService.total(request.lines());
        Receipt receipt = orderStore.save(request.student(), total, request.lines());
        URI where = URI.create("/orders/" + receipt.id());
        return ResponseEntity.created(where).body(receipt);
    }

    @DeleteMapping("/orders/{id}")
    public ResponseEntity<Void> cancel(@PathVariable int id) {
        orderStore.remove(id);
        return ResponseEntity.noContent().build();
    }
}
