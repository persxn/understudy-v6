package com.example.lunchbox;

import java.util.List;

import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class MenuController {
    private final MenuService menuService;

    public MenuController(MenuService menuService) {
        this.menuService = menuService;
    }

    @GetMapping("/menu")
    public List<Dish> menu() {
        return menuService.menu();
    }

    @PutMapping("/menu/{dish}")
    public Dish change(@PathVariable String dish, @Valid @RequestBody PriceChange change) {
        return menuService.change(dish, change.price());
    }
}
