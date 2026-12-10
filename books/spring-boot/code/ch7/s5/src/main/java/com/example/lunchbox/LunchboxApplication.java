package com.example.lunchbox;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.context.properties.ConfigurationPropertiesScan;

@SpringBootApplication
@ConfigurationPropertiesScan
public class LunchboxApplication {

    public static void main(String[] args) {
        SpringApplication.run(LunchboxApplication.class, args);
    }
}
