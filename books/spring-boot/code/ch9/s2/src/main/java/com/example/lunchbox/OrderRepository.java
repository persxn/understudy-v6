package com.example.lunchbox;

import java.util.List;

import org.springframework.data.repository.ListCrudRepository;

public interface OrderRepository extends ListCrudRepository<Receipt, Integer> {

    List<Receipt> findByStudent(String student);
}
