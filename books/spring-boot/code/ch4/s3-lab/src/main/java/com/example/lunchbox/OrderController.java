package com.example.lunchbox;

import java.net.URI;

import jakarta.validation.Valid;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class OrderController {
    private final OrderService orderService;

    public OrderController(OrderService orderService) {
        this.orderService = orderService;
    }

    @PostMapping("/orders")
    public ResponseEntity<Receipt> place(@Valid @RequestBody OrderRequest request) {
        int total = orderService.total(request.lines());
        Receipt receipt = new Receipt(orderService.nextNumber(), request.student(), total);
        URI where = URI.create("/orders/" + receipt.id());
        return ResponseEntity.created(where).body(receipt);
    }
}
