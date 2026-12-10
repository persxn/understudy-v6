package com.example.lunchbox;

public record OrderRequest(String student, OrderLine[] lines) {
}
