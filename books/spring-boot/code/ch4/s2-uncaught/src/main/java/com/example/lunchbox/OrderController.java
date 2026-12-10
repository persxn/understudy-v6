package com.example.lunchbox;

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
    public Receipt place(@RequestBody OrderRequest request) {
        int total = orderService.total(request.lines());
        return new Receipt(request.student(), total);
    }
}
