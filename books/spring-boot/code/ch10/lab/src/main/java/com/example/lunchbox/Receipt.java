package com.example.lunchbox;

import org.springframework.data.annotation.Id;
import org.springframework.data.relational.core.mapping.Table;

@Table("ORDERS")
public record Receipt(@Id Integer id, String student, int total) {
}
