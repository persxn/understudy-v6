package com.example.lunchbox;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import org.springframework.stereotype.Component;

@Component
public class OrderStore {
    private final Map<Integer, Receipt> orders = new LinkedHashMap<>();

    public synchronized void save(Receipt receipt) {
        orders.put(receipt.id(), receipt);
    }

    public synchronized List<Receipt> all() {
        return new ArrayList<>(orders.values());
    }

    public synchronized Receipt find(int id) {
        Receipt found = orders.get(id);
        if (found == null) {
            throw new OrderNotFoundException(id);
        }
        return found;
    }

    public synchronized void remove(int id) {
        if (orders.remove(id) == null) {
            throw new OrderNotFoundException(id);
        }
    }
}
