package com.example.lunchbox;

import org.springframework.stereotype.Service;

@Service
public class OrderService {
    private final MenuService menu;

    public OrderService(MenuService menu) {
        this.menu = menu;
    }
}
