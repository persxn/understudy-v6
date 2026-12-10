package com.example.lunchbox;

import jakarta.validation.constraints.NotBlank;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.validation.annotation.Validated;

@ConfigurationProperties("payment")
@Validated
public record PaymentSettings(@NotBlank String key) {

    @Override
    public String toString() {
        return "PaymentSettings[key=****]";
    }
}
