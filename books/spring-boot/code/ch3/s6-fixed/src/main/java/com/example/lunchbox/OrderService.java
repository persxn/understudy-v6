package com.example.lunchbox;

import org.springframework.stereotype.Service;

@Service
public class OrderService {
    private final PriceList prices;

    public OrderService(PriceList prices) {
        this.prices = prices;
    }

    public int total(String[] dishes) {
        int sum = 0;
        for (String d : dishes) {
            sum += prices.priceOf(d);
        }
        return sum;
    }
}
