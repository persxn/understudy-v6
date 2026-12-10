package com.example.lunchbox;

import jakarta.validation.constraints.Min;

public record PriceChange(@Min(1) int price) {
}
