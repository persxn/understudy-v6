package com.example.lunchbox;

import org.springframework.stereotype.Service;

@Service
public class MenuService {
    private final PriceList prices;
    private final OrderService orders;

    public MenuService(PriceList prices, OrderService orders) {
        this.prices = prices;
        this.orders = orders;
    }

    public Dish[] menu() {
        String[] names = { "Idli", "Dosa", "Vada" };
        Dish[] dishes = new Dish[names.length];
        for (int i = 0; i < names.length; i++) {
            dishes[i] = new Dish(names[i], prices.priceOf(names[i]));
        }
        return dishes;
    }
}
