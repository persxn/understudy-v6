"""Fixes from the first Class X reader-attack pass on chapter 1 (2026-12-10), plus plain-word findings.
Each pair must match exactly once; the script refuses to write if any does not."""
from pathlib import Path

BOOK = Path(__file__).resolve().parent.parent
EDITS = {
"ch1.md": [
# 1: the opening picture arrives before any vocabulary
("**The one picture of this chapter.** Every message on the web, in both directions, has the same four parts:",
 "**The one picture of this chapter.** Every message on the web, in both directions, has the same four parts.\n"
 "A *request* is what a phone sends to Lunchbox; a *response* is what Lunchbox sends back. You do not need the\n"
 "words inside the boxes yet: just notice that there are four boxes."),
# 3: connect / network
("Let us build the waiting part first, and name it afterwards.",
 "First, two plain words. A **network** is computers joined together (by Wi-Fi or cables). To **connect** means\n"
 "two programs open a line to each other, like a phone call, so they can send text back and forth; the two\n"
 "programs can be on two computers or on the same one.\n\nLet us build the waiting part first, and name it afterwards."),
# 4: exceptions
("`throws Exception` on `main` | Network calls can fail (the door may already be taken). Java makes us admit that. For now we let any failure stop the program; chapter 4 handles failures properly.",
 "`throws Exception` on `main` | Network calls can fail (the door may already be taken). When something fails, Java stops with an *exception*: the red error text you have seen for a wrong array index. `throws Exception` says \"this method may stop like that\"; chapter 4 handles failures properly."),
# 6: localhost and the URL used before they are taught
("2** be the visitor with `curl`, a program that connects to a server and prints whatever comes back.",
 "2** be the visitor with `curl`, a program that connects to a server and prints whatever comes back.\n"
 "`http://localhost:8080/` means: talk the web's language (HTTP, section 1.2) to *this same computer*\n"
 "(`localhost`), door 8080."),
# 7: bit before 16-bit
("**Why 0 to 65535?** The port is stored in a 16-bit field of the TCP header, the label every connection carries\n(TCP is the delivery system under the web; RFC 793, 1981).",
 "**Why 0 to 65535?** A **bit** is one digit that is either 0 or 1. The port number is stored in 16 bits, inside\n"
 "the label every connection carries (that label belongs to TCP, the delivery system under the web, and was fixed\n"
 "in 1981 in the document RFC 793)."),
# 8: "empty line" means something else later
("if both dialled at once, they would both find an empty line.",
 "if both dialled at once, nobody would be there to pick up."),
# 9: binary counting
("The patterns are the numbers 0, 1, 2, … in order. | Binary counting starts at 0.",
 "The patterns are the numbers 0, 1, 2, … in order: 00 is 0, 01 is 1, 10 is 2, 11 is 3. | This is counting in base 2 (binary), which starts at 0."),
# 10: netstat refers to piece 6 and to addresses not yet taught
("your own computer is waiting on. Start piece 6 (or any of the servers) and, in the other terminal, ask the",
 "your own computer is waiting on. Start any server from this chapter and, in the other terminal, ask the"),
("`LISTENING` means \"a program is waiting here\". `0.0.0.0:8080` means \"port 8080, on every network address this\ncomputer has\"; `[::]:8080` is the same for the newer IPv6 addresses.",
 "`LISTENING` means \"a program is waiting here\": find the lines ending in `:8080`. The numbers before the colon\n"
 "are network addresses; you can ignore them for now (`0.0.0.0` and `[::]` both mean \"every address this computer\n"
 "has\")."),
# 11: stream
("the stream of text arriving from the visitor.",
 "the stream of text arriving from the visitor (a *stream* is like a pipe: data flows through it one piece after\nanother)."),
# 12: HTTP method vs Java method
("curl -> Lunchbox: GET /menu HTTP/1.1 // The **request line**: method `GET` (\"give me\"), path `/menu`, version `HTTP/1.1`.",
 "curl -> Lunchbox: GET /menu HTTP/1.1 // The **request line**: `GET` (what to do: \"give me\"; called the HTTP *method*, a word in the message, not a Java method), `/menu` (the *path*: which thing), `HTTP/1.1` (the version)."),
# 14: count from five lines
("line. Name the method, the path and the version, and say how many headers the whole request had.",
 "line. Name the method, the path and the version, and say how many headers the whole request had. (Lunchbox\nprinted 15 numbered lines before the empty line.)"),
# 15-16: \r\n before the task, plainer typewriter words
("**Why `\\r\\n` and not `println`?** HTTP says every line ends with two characters: `\\r` (carriage return) and\n`\\n` (line feed). The names come from typewriters: return the carriage to the left, feed the paper up one line.",
 "**Why `\\r\\n` and not `println`?** HTTP says every line ends with two characters: `\\r` moves to the start of the\nline and `\\n` moves down one line (their names, carriage return and line feed, come from old typewriters)."),
("hint: After the last `print`, call `out.flush();` so nothing stays waiting in memory before you close.",
 "hint: After the last `print`, call `out.flush();`. Java may hold printed text back in memory (a *buffer*) to send it in bigger pieces; `flush()` sends it now."),
("goal: After the reading loop, send the four parts of a reply: the line `HTTP/1.1 200 OK`, a header `Content-Length` with the number of characters in the content, an empty line, and the content `Hello from Lunchbox!`. End every line with `\\r\\n`.",
 "goal: After the reading loop, send the four parts of a reply: the line `HTTP/1.1 200 OK`, a header `Content-Length` with the number of characters in the content, an empty line, and the content `Hello from Lunchbox!`. End every line with `\\r\\n` (the two characters HTTP uses to end a line: explained just below)."),
# 17-18
("The HTTP rules say a client that receives an unknown code must treat it as the `x00` of its class: an unknown\n`429` is handled like `400`.",
 "The HTTP rules say a client that receives an unknown code must keep its first digit and treat the rest as 00:\nan unknown `429` is handled like `400`."),
("hanging up. That works once, but it rules out keeping the connection open for the next request (which browsers\nlike to do, as `Connection: keep-alive` in Edge's request asked).",
 "hanging up. That works once, but a browser may send several requests one after another down the same\nconnection (called *keep-alive*: Edge's request asked for it with `Connection: keep-alive`), and then nobody hangs\nup between them."),
# 19: 405 is taught in 1.6, so use a 5xx case here
("(c) Lunchbox crashed while reading the price list;\n(d) a visitor tried to *change* the menu at a path that only allows reading.",
 "(c) Lunchbox crashed while reading the price list;\n(d) Lunchbox is restarting and cannot answer anyone for a minute."),
("(d) A request kind this path does not allow: client asked wrongly → 4xx → **405 Method Not Allowed**. | 405 is specific: \"this path exists, but not for that kind of request\" (section 1.6).",
 "(d) The server cannot answer for now: the server's side → 5xx → **503 Service Unavailable**. | Not a crash (500) but a temporary state; clients may try again later."),
("**Final:** (a) 200, (b) 404, (c) 500, (d) 405. |",
 "**Final:** (a) 200, (b) 404, (c) 500, (d) 503. |"),
# 20: "code" means status code here
("`Content-Length` counts **bytes**, not characters, and the rupee sign `₹` takes **three bytes**. Count with\n`body.getBytes(\"UTF-8\").length`, and say which code you used in a `Content-Type` header.",
 "`Content-Length` counts **bytes** (the small numbers, 0 to 255, that really travel), not characters, and the\nrupee sign `₹` takes **three bytes**. Count with `body.getBytes(\"UTF-8\").length`, and say which *encoding* (the\nrule for turning letters into bytes) you used, in a `Content-Type` header."),
# 21
("`Idli ₹30\\n` is 8 characters: I, d, l, i, space, ₹, 3, 0, plus the newline `\\n` = 9 characters. | Count characters first, as `length()` does.",
 "`Idli ₹30\\n` is 9 characters: I, d, l, i, space, ₹, 3, 0 and the newline `\\n`. | Count characters first, as `length()` does."),
# 22
("`new PrintStream(..., true, \"UTF-8\")` | Make the `PrintStream` itself write UTF-8, so the bytes sent match the bytes counted.",
 "`new PrintStream(..., true, \"UTF-8\")` | Make the `PrintStream` itself write UTF-8, so the bytes sent match the bytes counted (`true` means: send each `print` straight away)."),
# 23-24: the wrong number, and hexadecimal
("**Frame 2. Bytes.** UTF-8 turns each character into bytes. Seventeen characters become 1 byte each; each `₹`\nbecomes three: `E2 82 B9`.",
 "**Frame 2. Bytes.** UTF-8 turns each character into bytes. {= len(\"Idli ₹30\\nDosa ₹40\\n\") - 2 =} characters\nbecome 1 byte each; each of the two `₹` becomes three: `E2 82 B9` (three byte values written in base 16,\n*hexadecimal*; you do not need to read them)."),
# 25: the query
("Three visitors, one program that never ended. Terminal 1 shows each request line's method and path as it\narrived. Notice the third: the `?veg=yes` part arrived **inside the path**.",
 "Three visitors, one program that never ended. Terminal 1 shows each request line's method and path as it\narrived. Notice the third: the `?veg=yes` part arrived **inside the path**. (`?veg=yes` is an extra note after\nthe path, called the *query*; chapter 4 uses it. For now it is simply part of the path.)"),
# 26: the empty-bodied loop
("`while (in.hasNextLine() && !in.nextLine().isEmpty()) { }` | Read and discard headers up to the empty line. We must still read them, or they would sit unread.",
 "`while (in.hasNextLine() && !in.nextLine().isEmpty()) { }` | Read the next line and throw it away, until the empty line. The reading happens *inside the condition* (`in.nextLine()`), so the loop body is empty. We must still read the headers, or they would sit unread."),
# 13: how a name reaches a computer
("**Why `localhost` at all?**",
 "**How does a name like `lunchbox.school.example` reach a computer?** It is looked up, like a name in a phone\nbook, to get the computer's number, its *IP address* (chapter 11 shows the look-up). Then the connection is made\nto that number and the port.\n\n**Why `localhost` at all?**"),
# 27
("Look at the method and the path, and pick the code that answers with an `if`–`else` chain:",
 "Look at the method and the path, and pick which block of Java answers, with an `if`–`else` chain:"),
# 28: piece 6 simplifies 405
("Three requests, three different status codes, all from the same `if`–`else` chain. `-X POST` asked curl to\nuse the method **POST** (\"here is something for you to take\") instead of GET, and Lunchbox refused with 405.",
 "Three requests, three different status codes, all from the same `if`–`else` chain. `-X POST` asked curl to\nuse the method **POST** (\"here is something for you to take\") instead of GET, and Lunchbox refused with 405.\n(Piece 6 simplifies: it checks the method first, so even `POST /pizza` gets 405, though `/pizza` does not exist.\nA careful server, like Spring in chapter 2, answers 404 for a path that exists for no method at all.)"),
# 29
("**Status classes:** 2 ok · 3 look elsewhere · 4 your fault (404, 405) · 5 my fault (500). Unknown → x00 of its class.",
 "**Status classes:** 2 ok · 3 look elsewhere · 4 the client's fault (404, 405) · 5 the server's fault (500, 503).\nUnknown code → keep the first digit, rest 00 (429 → 400)."),
("emoji 4. Always `Content-Type: text/plain; charset=UTF-8`.",
 "emoji 4. For text, send `Content-Type: text/plain; charset=UTF-8`."),
# plain words
("a human reader forgives a smudge; a program does not.", "a human reader can guess past a blot of ink; a program cannot."),
("In the request builder above, untick \"end with an empty line\".", "In the request builder above, clear the tick on \"end with an empty line\"."),
("Nobody memorises the table:", "You do not need to learn the table by heart:"),
("Counting characters truncates any body containing such", "Counting characters cuts short any body containing such"),
("a malformed request crashes it;", "a badly formed request crashes it;"),
],
"ch2.md": [
("means fiddly quotes, commas and special characters,", "means tricky quotes, commas and special characters,"),
("a malformed request crashes it;", "a badly formed request crashes it;"),
("a recipe forgives \"roughly\"; Java does not.", "a cook can work with \"roughly\"; Java cannot."),
],
}


def main():
    for name, pairs in EDITS.items():
        p = BOOK / name
        s = p.read_text(encoding="utf-8")
        for old, new in pairs:
            n = s.count(old)
            if n != 1:
                raise SystemExit(f"{name}: expected 1 match, found {n}: {old[:70]!r}")
            s = s.replace(old, new)
        p.write_text(s, encoding="utf-8", newline="\n")
        print(f"{name}: {len(pairs)} edits")


if __name__ == "__main__":
    main()
