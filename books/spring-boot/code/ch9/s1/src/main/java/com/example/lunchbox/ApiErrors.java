package com.example.lunchbox;

import org.springframework.http.HttpStatus;
import org.springframework.http.ProblemDetail;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.validation.FieldError;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

@RestControllerAdvice
public class ApiErrors {

    @ExceptionHandler(UnknownDishException.class)
    public ProblemDetail unknownDish(UnknownDishException e) {
        ProblemDetail problem = ProblemDetail.forStatusAndDetail(HttpStatus.BAD_REQUEST, e.getMessage());
        problem.setTitle("Unknown dish");
        return problem;
    }

    @ExceptionHandler(OrderNotFoundException.class)
    public ProblemDetail orderNotFound(OrderNotFoundException e) {
        ProblemDetail problem = ProblemDetail.forStatusAndDetail(HttpStatus.NOT_FOUND, e.getMessage());
        problem.setTitle("No such order");
        return problem;
    }

    @ExceptionHandler(CanteenClosedException.class)
    public ProblemDetail canteenClosed(CanteenClosedException e) {
        ProblemDetail problem = ProblemDetail.forStatusAndDetail(HttpStatus.SERVICE_UNAVAILABLE, e.getMessage());
        problem.setTitle("Canteen closed");
        return problem;
    }

    @ExceptionHandler(NameTakenException.class)
    public ProblemDetail nameTaken(NameTakenException e) {
        ProblemDetail problem = ProblemDetail.forStatusAndDetail(HttpStatus.CONFLICT, e.getMessage());
        problem.setTitle("Name taken");
        return problem;
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ProblemDetail invalidRequest(MethodArgumentNotValidException e) {
        ProblemDetail problem = ProblemDetail.forStatusAndDetail(HttpStatus.BAD_REQUEST,
                "The request breaks " + e.getFieldErrorCount() + " rule(s).");
        problem.setTitle("Invalid request");
        String[] broken = new String[e.getFieldErrorCount()];
        int i = 0;
        for (FieldError error : e.getFieldErrors()) {
            broken[i] = error.getField() + ": " + error.getDefaultMessage();
            i++;
        }
        problem.setProperty("broken", broken);
        return problem;
    }

    @ExceptionHandler(HttpMessageNotReadableException.class)
    public ProblemDetail unreadable(HttpMessageNotReadableException e) {
        ProblemDetail problem = ProblemDetail.forStatusAndDetail(HttpStatus.BAD_REQUEST,
                "The body is missing or is not JSON in the shape of an order.");
        problem.setTitle("Unreadable order");
        return problem;
    }
}
