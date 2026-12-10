package com.example.lunchbox;

import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotEmpty;

public record OrderRequest(
        @NotBlank String student,
        @NotEmpty @Valid OrderLine[] lines) {
}
