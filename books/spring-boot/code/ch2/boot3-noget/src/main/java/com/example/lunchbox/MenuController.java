package com.example.lunchbox;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class MenuController {

    @GetMapping("/")
    public String home() {
        return "Welcome to Lunchbox! Try /menu\n";
    }

    @GetMapping("/menu")
    public Dish[] menu() {
        Dish[] dishes = {
            new Dish("Idli", 30, true),
            new Dish("Dosa", 40, true),
            new Dish("Egg roll", 45, false)
        };
        return dishes;
    }
}
