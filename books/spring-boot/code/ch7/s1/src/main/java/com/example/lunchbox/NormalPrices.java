package com.example.lunchbox;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

@Component
public class NormalPrices implements PriceList {
    private final int discount;

    public NormalPrices(@Value("${lunchbox.discount}") int discount) {
        this.discount = discount;
    }

    public int priceOf(String dish) {
        if (dish.equals("Idli")) return 30 - discount;
        if (dish.equals("Dosa")) return 40 - discount;
        if (dish.equals("Vada")) return 25 - discount;
        throw new UnknownDishException(dish);
    }
}
