package com.example.lunchbox;

import org.springframework.stereotype.Component;
import org.springframework.web.servlet.config.annotation.InterceptorRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

@Component
public class WebConfig implements WebMvcConfigurer {
    private final HoursInterceptor hours;

    public WebConfig(HoursInterceptor hours) {
        this.hours = hours;
    }

    @Override
    public void addInterceptors(InterceptorRegistry registry) {
        registry.addInterceptor(hours).addPathPatterns("/orders/**");
    }
}
