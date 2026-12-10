package com.example.lunchbox;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;

public record OrderLine(
        @NotBlank String dish,
        @Min(1) @Max(10) int quantity) {
}
