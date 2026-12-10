# Subject pack: Java, HTTP, Spring Boot, web security

Exact-claim traps found by independent readers in chapters 4–10 of the Spring Boot book. Read with `traps.md`.

## Java
- `protected` = the class, its subclasses and the same package (not "the parent can call it").
- `final` stops reassignment of the variable; it does not make the object unchangeable (`List.of` does).
- `^` is XOR (in Java and in prose `{= =}`); powers are `Math.pow` / `**` in `{= =}`.
- `static` needs a plain sentence at first use: one copy that belongs to the class, not one per object.
- Running `java File.java` with a second file beside it needs Java 22 or newer: name the version.
- Reflection, generics, lambdas, `var`, records: each needs its own plain sentence the first time (rule 12).

## HTTP
- 401 = missing or invalid credentials; 403 = understood and refused. "A wrong password is never 403" is Spring's
  choice, not HTTP's: say whose rule it is (RFC 9110).
- A server can keep state between requests (sessions, cookies): "the server remembers nothing" is only true of the
  design you chose.
- IPv6 `0:0:0:0:0:0:0:1` / `::1` is "this computer", like 127.0.0.1: one sentence at first sight.

## Spring Boot
- `@Order(1)` is an order value, not "position 1": Boot's own filters can stand outside yours.
- A filter sees the whole request (headers, parameters); what it lacks is the chosen handler method.
- Config files are read from the folder you run the command in, not the jar's folder.
- `OncePerRequestFilter` skips error dispatches by default; the request mark stops a second run in the same request.
- Spring Boot 4.2 brings JUnit 6 (Jupiter API); say "JUnit" and name the version the run shows.
- Test classes can use constructor injection (`SpringExtension`); field injection is a habit, not a rule.
- The test context is cached across test classes with the same configuration, not "once per class".

## Security
- "Cannot be reversed" → "no known practical way". MD5/SHA-1 are broken for collisions (signatures); for passwords
  the problem is speed. Salts are not secret. Timing "cannot be told apart" from a few samples is an overclaim.
- 600,000 rounds is OWASP's figure for PBKDF2-HMAC-SHA256 only; BCrypt's cost is a different number.
- A failed CSRF check can surface as 401 after the error dispatch in Spring Security: show the run, do not assume 403.
