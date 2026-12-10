package com.example.lunchbox;

import java.util.ArrayList;
import java.util.List;

import org.springframework.stereotype.Service;

@Service
public class MenuService {
    private final PriceList prices;

    public MenuService(PriceList prices) {
        this.prices = prices;
    }

    public List<Dish> menu() {
        String[] names = { "Idli", "Dosa", "Vada" };
        List<Dish> dishes = new ArrayList<>();
        for (String name : names) {
            dishes.add(new Dish(name, prices.priceOf(name)));
        }
        return dishes;
    }

    public Dish change(String dish, int price) {
        prices.change(dish, price);
        return new Dish(dish, price);
    }
}
