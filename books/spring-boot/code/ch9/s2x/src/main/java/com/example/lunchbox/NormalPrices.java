package com.example.lunchbox;

import org.springframework.stereotype.Component;

@Component
public class NormalPrices implements PriceList {
    private final LunchboxSettings settings;

    public NormalPrices(LunchboxSettings settings) {
        this.settings = settings;
    }

    public int priceOf(String dish) {
        if (dish.equals("Idli")) return 30 - settings.discount();
        if (dish.equals("Dosa")) return 40 - settings.discount();
        if (dish.equals("Vada")) return 25 - settings.discount();
        throw new UnknownDishException(dish);
    }
}
