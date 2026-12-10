package com.example.lunchbox;

import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.Size;

public record OrderRequest(
        @NotBlank String student,
        @NotEmpty @Size(max = 5) @Valid OrderLine[] lines) {
}
