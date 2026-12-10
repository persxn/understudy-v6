package com.example.lunchbox;

import java.util.HashMap;
import java.util.Map;

import org.springframework.stereotype.Component;

@Component
public class NormalPrices implements PriceList {
    private final LunchboxSettings settings;
    private final Map<String, Integer> changed = new HashMap<>();

    public NormalPrices(LunchboxSettings settings) {
        this.settings = settings;
    }

    public synchronized int priceOf(String dish) {
        Integer own = changed.get(dish);
        if (own != null) return own;
        if (dish.equals("Idli")) return 30 - settings.discount();
        if (dish.equals("Dosa")) return 40 - settings.discount();
        if (dish.equals("Vada")) return 25 - settings.discount();
        throw new UnknownDishException(dish);
    }

    public synchronized void change(String dish, int price) {
        priceOf(dish);
        changed.put(dish, price);
    }
}
