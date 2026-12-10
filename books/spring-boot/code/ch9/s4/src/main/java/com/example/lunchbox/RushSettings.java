package com.example.lunchbox;

import jakarta.validation.constraints.Min;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.validation.annotation.Validated;

@ConfigurationProperties("lunchbox.rush")
@Validated
public record RushSettings(@Min(1) int limit, @Min(1) int seconds) {
}
