package com.example.lunchbox;

import java.util.List;

import org.springframework.stereotype.Service;

@Service
public class OrderService {
    private final PriceList prices;

    public OrderService(PriceList prices) {
        this.prices = prices;
    }

    public int total(List<OrderLine> lines) {
        int sum = 0;
        for (OrderLine line : lines) {
            sum += prices.priceOf(line.dish()) * line.quantity();
        }
        return sum;
    }
}
