package com.example.lunchbox;

import java.io.IOException;
import java.time.LocalTime;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

@Component
public class HoursFilter extends OncePerRequestFilter {

    @Override
    protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response,
            FilterChain chain) throws ServletException, IOException {
        if (request.getMethod().equals("POST")) {
            throw new CanteenClosedException(LocalTime.of(12, 40), LocalTime.of(13, 0));
        }
        chain.doFilter(request, response);
    }
}
