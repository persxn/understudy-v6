package com.example.lunchbox;

public interface PriceList {
    int priceOf(String dish);

    void change(String dish, int price);
}
