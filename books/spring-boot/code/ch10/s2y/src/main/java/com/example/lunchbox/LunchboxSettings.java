package com.example.lunchbox;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.validation.annotation.Validated;

@ConfigurationProperties("lunchbox")
@Validated
public record LunchboxSettings(@Min(0) @Max(20) int discount) {
}
