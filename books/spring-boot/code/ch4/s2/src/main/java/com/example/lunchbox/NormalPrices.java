package com.example.lunchbox;

import org.springframework.stereotype.Component;

@Component
public class NormalPrices implements PriceList {

    public int priceOf(String dish) {
        if (dish.equals("Idli")) return 30;
        if (dish.equals("Dosa")) return 40;
        if (dish.equals("Vada")) return 25;
        throw new IllegalArgumentException("No such dish: " + dish);
    }
}
