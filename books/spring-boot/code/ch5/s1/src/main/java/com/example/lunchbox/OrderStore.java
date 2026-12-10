package com.example.lunchbox;

import java.util.ArrayList;
import java.util.List;

import org.springframework.stereotype.Component;

@Component
public class OrderStore {
    private final List<Receipt> orders = new ArrayList<>();

    public synchronized void save(Receipt receipt) {
        orders.add(receipt);
    }

    public synchronized List<Receipt> all() {
        return new ArrayList<>(orders);
    }
}
