package com.example.lunchbox;

import org.springframework.stereotype.Component;

@Component
public class PaymentClient {

    public PaymentClient(PaymentSettings settings) {
        System.out.println("Payment client ready with " + settings);
    }
}
