package com.example.lunchbox;

import java.net.URI;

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
    public ResponseEntity<?> place(@RequestBody OrderRequest request) {
        try {
            int total = orderService.total(request.lines());
            Receipt receipt = new Receipt(orderService.nextNumber(), request.student(), total);
            URI where = URI.create("/orders/" + receipt.id());
            return ResponseEntity.created(where).body(receipt);
        } catch (IllegalArgumentException e) {
            return ResponseEntity.badRequest().body(new ErrorReply(e.getMessage()));
        }
    }
}
