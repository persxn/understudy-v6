package com.example.lunchbox;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

// @RestController   <- removed on purpose
public class MenuController {

    @GetMapping("/")
    public String home() {
        return "Welcome to Lunchbox! Try /menu\n";
    }

    @GetMapping("/menu")
    public String menu() {
        return "Idli ₹30\nDosa ₹40\nVada ₹25\n";
    }
}
