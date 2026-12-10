package com.example.lunchbox;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

public record RegisterRequest(@NotBlank String name, @NotBlank @Size(max = 72) String password) {

    @Override
    public String toString() {
        return "RegisterRequest[name=" + name + ", password=****]";
    }
}
