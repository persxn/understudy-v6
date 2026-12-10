package com.example.lunchbox;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class RushCounterTest {

    @Test
    void firstRequestCountsOne() {
        RushCounter counter = new RushCounter(10);
        assertEquals(1, counter.countOne("10.0.0.7", 0));
    }

    @Test
    void sixRequestsInOneWindowCountSix() {
        RushCounter counter = new RushCounter(10);
        int count = 0;
        for (int i = 0; i < 6; i++) {
            count = counter.countOne("10.0.0.7", i * 1000);
        }
        assertEquals(6, count);
    }

    @Test
    void newWindowAfterExactlyTenSeconds() {
        RushCounter counter = new RushCounter(10);
        counter.countOne("10.0.0.7", 0);
        counter.countOne("10.0.0.7", 4000);
        assertEquals(1, counter.countOne("10.0.0.7", 10000));
    }

    @Test
    void twoPhonesAreCountedApart() {
        RushCounter counter = new RushCounter(10);
        counter.countOne("10.0.0.7", 0);
        counter.countOne("10.0.0.7", 1000);
        assertEquals(1, counter.countOne("10.0.0.8", 2000));
    }
}
