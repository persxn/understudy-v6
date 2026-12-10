package com.example.lunchbox;

import java.io.IOException;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.core.annotation.Order;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

@Component
@Order(2)
public class TimingFilter extends OncePerRequestFilter {

    @Override
    protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response,
            FilterChain chain) throws ServletException, IOException {
        long start = System.currentTimeMillis();
        System.out.println(">> " + request.getMethod() + " " + request.getRequestURI());
        chain.doFilter(request, response);
        long took = System.currentTimeMillis() - start;
        System.out.println("<< " + request.getMethod() + " " + request.getRequestURI()
                + " " + response.getStatus() + " in " + took + " ms");
    }
}
