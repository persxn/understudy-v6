package com.example.lunchbox;

public class UnknownDishException extends RuntimeException {

    public UnknownDishException(String dish) {
        super("No such dish: " + dish);
    }
}
