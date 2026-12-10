package com.example.lunchbox;

public class NameTakenException extends RuntimeException {

    public NameTakenException(String name) {
        super("The name " + name + " is already taken.");
    }
}
