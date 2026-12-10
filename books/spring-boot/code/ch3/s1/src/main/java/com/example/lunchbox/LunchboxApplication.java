package com.example.lunchbox;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.context.ConfigurableApplicationContext;

@SpringBootApplication
public class LunchboxApplication {

    public static void main(String[] args) {
        ConfigurableApplicationContext context = SpringApplication.run(LunchboxApplication.class, args);
        System.out.println("Beans in the container: " + context.getBeanDefinitionCount());
        MenuService a = context.getBean(MenuService.class);
        MenuService b = context.getBean(MenuService.class);
        System.out.println("Same MenuService both times? " + (a == b));
    }
}
