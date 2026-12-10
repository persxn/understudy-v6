package com.example.lunchbox;

import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class OrderController {

    @PostMapping("/orders")
    public String place(@RequestBody String raw) {
        return "Got " + raw.length() + " characters: " + raw;
    }
}
