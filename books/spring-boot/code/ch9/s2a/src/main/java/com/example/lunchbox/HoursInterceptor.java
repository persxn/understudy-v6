package com.example.lunchbox;

import java.time.LocalTime;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.stereotype.Component;
import org.springframework.web.servlet.HandlerInterceptor;

@Component
public class HoursInterceptor implements HandlerInterceptor {
    private final LocalTime opens;
    private final LocalTime closes;

    public HoursInterceptor(HoursSettings settings) {
        this.opens = LocalTime.parse(settings.opens());
        this.closes = LocalTime.parse(settings.closes());
    }

    @Override
    public boolean preHandle(HttpServletRequest request, HttpServletResponse response, Object handler) {
        System.out.println("      hours check for " + handler);
        if (!request.getMethod().equals("POST")) {
            return true;
        }
        LocalTime now = LocalTime.now();
        if (now.isBefore(opens) || !now.isBefore(closes)) {
            throw new CanteenClosedException(opens, closes);
        }
        return true;
    }
}
