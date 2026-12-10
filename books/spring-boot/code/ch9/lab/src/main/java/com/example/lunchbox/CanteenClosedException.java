package com.example.lunchbox;

import java.time.LocalTime;

public class CanteenClosedException extends RuntimeException {

    public CanteenClosedException(LocalTime opens, LocalTime closes) {
        super("Orders are taken from " + opens + " to " + closes + ".");
    }
}
