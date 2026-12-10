# Chapter 9 reader attack (independent Sonnet reader, 2026-12-11): 6.5/10

Line numbers are approximate. The fixer verifies each finding against the text, the runs and the sources before changing anything.

## Where the reader stops
1. L215 "The table keeps two things", L221 "Only these three things are stored": WRONG. Three things: name, extra letters, fingerprint.
2. L201 (also L357) "256 bits are 32 bytes": UNDEFINED WORD. Define bit (8 bits make a byte).
3. L278 "What can the thief say for sure" (fingerprints shortened to six characters; also L251, L1521): WRONG. Six characters can match by chance; say "almost certainly".
4. L388 "How long does that take on a laptop?": QUESTION-UNFAIR. No speed is known yet; ask for a guess (seconds or days?).
5. L398-401: `long`, `args[0]`, `String.valueOf` and zero-padding in one paragraph (LONG); one idea per line. L409 `10^4` in code font is XOR in Java; write 10 × 10 × 10 × 10.
6. L476 "The first line is `$2a$`, then the cost 10, then `$`…": AMBIGUOUS. Show one sample string cut into labelled parts.
7. L538 "wide enough for a BCrypt text (100 characters)": AMBIGUOUS. A BCrypt text is 60 characters; the column is 100.
8. L545 "Chapter 8's own values come back in the school's version": UNDEFINED. What is "the school's version"? The row packs four changes; make it a list.
9. L554: two 60-character stored texts inside a sentence overflow a phone. Show the first 10 characters and "…".
10. L814 "becomes the authority `ROLE_STUDENT`": UNDEFINED. Say "authority" is Spring's word for a permission label.
11. L834, L992 CSRF, cookie, token: UNDEFINED. Two lines on what the attack does and what a token is.
12. L855 "if one logger is switched to DEBUG": JUMP. Give the exact property line.
13. L873 "The other six do jobs": check the count against the printed filter list.
14. L965 question (wrong password on `/menu`): QUESTION-UNFAIR. The rule appears only at L987; move it before the question.
15. L1114 "The first column is right": AMBIGUOUS. Callers are rows; say "the first row (nobody)".
16. L1147 "with the limit of 8.3 set to 5": JUMP. L545 raised it to 100; show how it became 5.
17. L1106 "the canteen's computer person": say "administrator", and say Meera must register first.
18. L1342 "The two mistakes… left three things behind (and a method `all()`)": WRONG count. Say "two mistakes, made by three lines".
19. L1408: broken sentence ("…Security Misconfiguration… and a password in a log."). L1419 "the table in 9.2" refers to a run, not a table. Repair both.
20. L720, L1023, L1358 (`PAYMENT_KEY=… java`, `-D…=h2,spring-…`, `| tee`) are bash-only, but L349 says "same in Git Bash and PowerShell". Say Git Bash, or give the PowerShell form.

## Number syntax (prose `{= =}` is Python: `^` is XOR there)
- L664 `answer: 6 * 2^3` is outside an example block. Check how `answer:` is evaluated; in Python it gives 15, not 48.
- `{= 512/8 =}`, `{= 256/8 =}` and `{= 256/8*2 =}` (L357-358), plus L631 and L1536: check whether they render 64.0 / 32.0 / 50000.0. If they do, use `//`.

## Security and technical claims
- L116, L78, L199, L366: "cannot be turned back" / "nobody can run it backwards". More texts than fingerprints proves only that the text is not unique. Say "no known practical way".
- L256, L283-284, L1524: "the same only if the text is the same" and "different texts give different ones": add "in practice".
- L323: "MD5 and SHA-1 are broken for security uses" is too broad. They are broken for collisions (signatures, certificates); for passwords the problem is speed.
- L429: "however good the hash recipe is" contradicts L598 (hours with BCrypt).
- L192: "ten thousand passwords a second" contradicts millions per second (L425). "Public" does not make a hash fast.
- L247: "a thief can guess them" is wrong, since salts are not secret (L210). The risk is repeated salts.
- L852, L1051: "nobody can use the login to ask 'does this student exist?'" is overstated. `POST /students` answers 409 "Name taken" (L541).
- L928, L1034, L1051: "same time" / "cannot be told apart" is overstated from six samples. The dummy check uses the current cost, so rows made at an older cost (L693) differ.
- L921: "The server holds nothing between two requests" is wrong in general (sessions; L781 shows Set-Cookie).
- L1001: a CSRF failure is expected to give 403 in Spring Security. Check the run. "Checked before the login is read" vs the 401; "phone app uses no cookies" vs L781.
- L1176: "does not make the server run hundreds of checks" holds only for one address (the limit is per address, L1446).
- L1192: "A wrong password is never a 403" is Spring's convention, not HTTP. Per RFC 9110, 401 means missing or invalid credentials; 403 means understood but refused.
- L1419: "The one thing… did not have was a salt" is wrong; there was no slow hash either. Check "about 100 million".
- L1417: 600,000 rounds applies only to PBKDF2-HMAC-SHA256.
- L451: "PasswordEncoder has two methods" contradicts `upgradeEncoding` (L693).
- L113: "nothing in common" is figurative.
- L728: "sound choice" is soft next to OWASP's "legacy systems".
- L185 vs L631: "5 for each row" and "found `idli123` in four guesses" disagree.

Confirmed correct by the reader: `$2a$`, the 22-character salt, the 72-byte limit, default cost 10, RFC 7617, order -100, FilterChainProxy, OWASP API1:2023 and API8:2023.
