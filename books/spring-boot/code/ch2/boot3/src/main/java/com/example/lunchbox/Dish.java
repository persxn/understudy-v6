package com.example.lunchbox;

public class Dish {
    private String name;
    private int price;
    private boolean veg;

    public Dish(String name, int price, boolean veg) {
        this.name = name;
        this.price = price;
        this.veg = veg;
    }

    public String getName() {
        return name;
    }

    public int getPrice() {
        return price;
    }

    public boolean isVeg() {
        return veg;
    }
}
