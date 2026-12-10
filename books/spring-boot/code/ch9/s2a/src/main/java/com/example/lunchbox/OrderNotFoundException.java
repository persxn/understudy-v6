package com.example.lunchbox;

public class OrderNotFoundException extends RuntimeException {

    public OrderNotFoundException(int id) {
        super("No such order: " + id);
    }
}
