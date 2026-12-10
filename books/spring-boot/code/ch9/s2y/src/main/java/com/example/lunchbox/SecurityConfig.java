package com.example.lunchbox;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpMethod;
import org.springframework.security.config.Customizer;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.web.SecurityFilterChain;

@Configuration
public class SecurityConfig {

    @Bean
    public SecurityFilterChain chain(HttpSecurity http) throws Exception {
        http.authorizeHttpRequests(rules -> rules
                .requestMatchers(HttpMethod.GET, "/menu").permitAll()
                .anyRequest().authenticated()
                .requestMatchers(HttpMethod.POST, "/students").permitAll());
        http.httpBasic(Customizer.withDefaults());
        return http.build();
    }
}
