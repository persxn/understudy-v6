package com.example.lunchbox;

import org.springframework.stereotype.Component;

@Component
public class ExamWeekPrices implements PriceList {

    public int priceOf(String dish) {
        if (dish.equals("Idli")) return 25;
        if (dish.equals("Dosa")) return 35;
        return 20;
    }
}
