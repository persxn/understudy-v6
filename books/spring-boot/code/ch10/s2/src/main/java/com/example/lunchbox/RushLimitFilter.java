package com.example.lunchbox;

import java.io.IOException;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.core.annotation.Order;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

@Component
@Order(2)
public class RushLimitFilter extends OncePerRequestFilter {
    private final int limit;
    private final int seconds;
    private final RushCounter counter;

    public RushLimitFilter(RushSettings settings) {
        this.limit = settings.limit();
        this.seconds = settings.seconds();
        this.counter = new RushCounter(settings.seconds());
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response,
            FilterChain chain) throws ServletException, IOException {
        String client = request.getRemoteAddr();
        int count = counter.countOne(client, System.currentTimeMillis());
        System.out.println("   rush limit: " + client + " request " + count + " of " + limit);
        if (count > limit) {
            response.setStatus(HttpStatus.TOO_MANY_REQUESTS.value());
            response.setContentType("text/plain;charset=UTF-8");
            response.getWriter().write("Too many requests: at most " + limit + " in " + seconds + " seconds.\n");
            return;
        }
        chain.doFilter(request, response);
    }
}
