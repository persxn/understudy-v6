package com.example.lunchbox;

import org.springframework.stereotype.Component;
import org.springframework.context.annotation.Primary;

@Component
@Primary
public class NormalPrices implements PriceList {

    public int priceOf(String dish) {
        if (dish.equals("Idli")) return 30;
        if (dish.equals("Dosa")) return 40;
        return 25;
    }
}
