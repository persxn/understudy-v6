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
                .requestMatchers(HttpMethod.POST, "/students").permitAll()
                .requestMatchers("/debug/**").permitAll()
                .requestMatchers(HttpMethod.PUT, "/menu/**").hasRole("STAFF")
                .requestMatchers(HttpMethod.GET, "/orders").hasRole("STAFF")
                .requestMatchers(HttpMethod.DELETE, "/orders/**").hasRole("STAFF")
                .anyRequest().authenticated());
        http.httpBasic(Customizer.withDefaults());
        http.csrf(csrf -> csrf.disable());
        return http.build();
    }
}
