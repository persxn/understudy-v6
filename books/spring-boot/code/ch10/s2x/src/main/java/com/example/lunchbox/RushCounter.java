package com.example.lunchbox;

import java.util.HashMap;
import java.util.Map;

public class RushCounter {
    private final int seconds;
    private final Map<String, Window> windows = new HashMap<>();

    public RushCounter(int seconds) {
        this.seconds = seconds;
    }

    public synchronized int countOne(String client, long now) {
        Window window = windows.get(client);
        if (window == null || now - window.start() >= seconds * 1000) {
            window = new Window(now, 0);
        }
        window = new Window(window.start(), window.count() + 1);
        windows.put(client, window);
        return window.count();
    }
}
