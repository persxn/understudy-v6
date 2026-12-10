---
title: The plan of this guide
---

# Spring Boot, from your first server to production

**The promise.** You know Java the way Class X teaches it: classes, objects, methods, loops, arrays and strings.
By the end of this guide you can build, test, secure, deploy and debug a real web service with Spring Boot, the
way a professional backend developer does, and you can explain why every piece is there.

**The running story: Lunchbox.** Your school canteen has one counter, about 600 students and a 20-minute break.
Half the break is spent in the queue. You decide to fix it: classmates will order from their phones before the
bell, and the canteen will see a list of orders ready to pack. Every chapter adds one real piece to Lunchbox,
and every new idea arrives because Lunchbox needs it.

## The chapters

| # | Chapter | After it, you can… |
|---|---|---|
| 1 | A server is a program that answers | write a web server in plain Java, read every line of an HTTP request and response, and test it with a browser and `curl` |
| 2 | Spring Boot: the same server, done properly | build and run a Spring Boot app with Maven, map web addresses to methods with annotations, and return JSON |
| 3 | Objects that build objects | split an app into parts, let Spring create and connect them (dependency injection), and fix the errors when wiring fails |
| 4 | Data in, data out | accept orders as JSON, validate them, answer with the right status codes, and turn exceptions into clean error replies |
| 5 | Designing the API | design resources, methods and URLs the way public APIs do; use lists, maps and streams with confidence |
| 6 | Remembering things | store orders in a database: SQL by hand first, then Spring Data; transactions, and what goes wrong without them |
| 7 | Configuration | run the same app on your laptop and on a server with different settings; profiles; keeping secrets out of code |
| 8 | The middle of a request | build a filter chain by hand, then use filters, interceptors and aspects for logging, timing and rate limits |
| 9 | Security | hash passwords, log users in, give the canteen staff powers students do not have, then attack your own app and fix it |
| 10 | Testing | unit tests, web-layer tests, tests against a real database; write the test that would have caught each earlier bug |
| 11 | Shipping it | package a jar and a container image, deploy it, add health checks, and roll back a bad release |
| 12 | Watching it run | logs, metrics and traces; survive a simulated lunch rush and write the postmortem |
| 13 | Many requests at once | threads, virtual threads, connection pools and load tests; find the bottleneck with a profiler |
| 14 | Talking to other services | HTTP clients, timeouts, retries, circuit breakers and messages between services |
| 15 | Capstone | Lunchbox for a whole city's schools: a design review, a failure drill, and the architecture defended |

## How it reaches professional depth

- **Build it by hand first, then use the real tool.** A server from a raw socket before Spring; a tiny
  dependency-injection container before Spring's; a filter chain in 30 lines before Spring Security's.
- **Break it and fix it in every chapter.** Port already in use, a missing bean, a circular dependency, a
  slow query, a leaked password, a thread pool that runs dry: caused on purpose, read in the real log, repaired.
- **Systems you can't build yet.** From chapter 1, field studies read real production systems with real tools:
  the headers a large website sends back, how big companies' engineering blogs describe their services, and
  public postmortems of real outages, retold in our own words with links and dates.
- **Exams and interviews.** Every chapter ends with a practice paper with model answers, and the questions
  interviewers ask about Spring (bean scopes, proxies, transactions, the filter chain) are answered from the
  inside, not memorised.

**Versions used:** Java 25 (LTS) and Spring Boot 4.2.0, checked on start.spring.io on 10 December 2026.
