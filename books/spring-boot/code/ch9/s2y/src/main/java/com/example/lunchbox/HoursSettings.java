package com.example.lunchbox;

import jakarta.validation.constraints.NotBlank;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.validation.annotation.Validated;

@ConfigurationProperties("lunchbox.hours")
@Validated
public record HoursSettings(@NotBlank String opens, @NotBlank String closes) {
}
