package com.example.lunchbox;

import java.io.IOException;
import java.util.HashMap;
import java.util.Map;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.core.annotation.Order;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

@Component
@Order(1)
public class RushLimitFilter extends OncePerRequestFilter {
    private final int limit;
    private final int seconds;
    private final Map<String, Window> windows = new HashMap<>();

    public RushLimitFilter(RushSettings settings) {
        this.limit = settings.limit();
        this.seconds = settings.seconds();
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response,
            FilterChain chain) throws ServletException, IOException {
        String client = request.getRemoteAddr();
        int count = countOne(client);
        System.out.println("   rush limit: " + client + " request " + count + " of " + limit);
        if (count > limit) {
            response.setStatus(HttpStatus.TOO_MANY_REQUESTS.value());
            response.setContentType("text/plain;charset=UTF-8");
            response.getWriter().write("Too many requests: at most " + limit + " in " + seconds + " seconds.\n");
            return;
        }
        chain.doFilter(request, response);
    }

    private synchronized int countOne(String client) {
        long now = System.currentTimeMillis();
        Window window = windows.get(client);
        if (window == null || now - window.start() >= seconds * 1000) {
            window = new Window(now, 0);
        }
        window = new Window(window.start(), window.count() + 1);
        windows.put(client, window);
        return window.count();
    }
}
