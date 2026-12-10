"""Fixes from the reader review of chapter 4 (2026-12-10): inheritance preface, generics note, AtomicInteger picture,
gate-order note, idioms, brackets, lanes, wording that blamed Spring for our own ApiErrors, cheat sheet.
Each pair must match exactly once; the script refuses to write if any does not."""
from pathlib import Path

BOOK = Path(__file__).resolve().parent.parent
EDITS = {
"ch4.md": [
# D: gate order
(r"""Every section of this chapter is about one gate: what it checks, what it does when the check fails, and what the
phone sees.
""",
 r"""Every section of this chapter is about one gate: what it checks, what it does when the check fails, and what the
phone sees.

The gates are numbered in the order a request meets them. The sections are not. We teach gate 1 (4.1), then gate 3
(4.2), then gate 2 (4.3), because the error replies of gate 2 are made with exceptions, and 4.2 is where exceptions
are taught.
"""),
# idiom: cope with
(r"""cope with a name that
contains a comma.""",
 r"""still be right when a name
contains a comma."""),
# brackets
(r"""The names in the brackets are the **components**.""",
 r"""The names inside the round brackets ( ) are the **components**."""),
(r"""components in brackets, constructor""",
 r"""components in round brackets, constructor"""),
# identity
(r"""compares the *contents*, not the identity.""",
 r"""compares the *contents*, not whether the two names point to the same object."""),
# 200 vs created
(r"""- The status line says `200`. Something was created, but 200 does not say so. 4.2 fixes that.""",
 r"""- The status line says `200`, which only means "it worked". A more exact code exists for a new order; 4.2 uses it."""),
# Jackson first use
(r"""  We wrote no code to read the JSON. Spring built an `OrderRequest` first.""",
 r"""  We wrote no code to read the JSON. Spring did it with Jackson, the library that reads and writes JSON (2.1, 2.5),
  and built an `OrderRequest` first."""),
# lanes of the 4.1 sequence picture
(r"""::: watch
::: seq title="One order, step by step"
""",
 r"""::: watch
Who is who: **Router** is Spring's `DispatcherServlet` from 2.3, the part that finds the handler method for each
request. **Jackson** is the library that reads and writes JSON. The other lanes are `curl` and our own classes.

::: seq title="One order, step by step"
"""),
# logs, idiom
(r"""And addresses are written into logs, where an order has no business being.""",
 r"""And addresses are written into the server's log, the text it prints about every request. An order should not be
copied there."""),
# Content-Type paragraph
(r"""No header, or one it has no reader for, and Spring cannot know how to read the bytes.
It refuses with **415 Unsupported Media Type**""",
 r"""With no header, or with a header that has no reader, Spring cannot know how to read the bytes.
So it refuses with **415 Unsupported Media Type**"""),
# distractor
(r"""choice: 0, because `price` comes before `name` in the record but after it in the JSON""",
 r"""choice: 0, because `price` is the second component in the record but the first key in the JSON"""),
# cut-off JSON
(r"""**The JSON is cut off** (a bracket never closes).""",
 r"""**The JSON is cut off** (the closing `]` and `}` never arrive)."""),
# Accept header
(r"""`415 Unsupported Media Type`. The `Accept` line says which types *would* have worked.""",
 r"""`415 Unsupported Media Type`. In the reply, the `Accept` header (a reply header here) lists which types *would*
have worked."""),
# Boot 3 vs 4
(r"""::: run ch4-s1-wrong show=server from="Cannot map" cut=2
:::
""",
 r"""::: run ch4-s1-wrong show=server from="Cannot map" cut=2
:::

This is Spring Boot 4, with Jackson 3: a missing `int` is refused. Spring Boot 3, with Jackson 2, silently used 0
instead.
"""),
# loop over null
(r"""but `OrderService` then loops over nothing:""",
 r"""but `OrderService` then tries to loop over `null`, and that crashes:"""),
# <local3>
(r"""(`<local3>` is the compiler's hidden
copy of `lines`, made for the `for` loop: the message says that copy is `null`.) 4.2 explains the log lines, and 4.3
stops this at the door.""",
 r"""(The odd name `<local3>` in the
message stands for `lines`: see "Under the hood" below.) 4.2 explains the log lines, and 4.3 stops this at the door."""),
(r"""that is why `Receipt` came out as `{"student":…,"total":…}`.""",
 r"""that is why `Receipt` came out as `{"student":…,"total":…}`.

One odd name from the 500 trap above: `<local3>`. For a `for` loop over an array, the compiler makes a hidden copy of
the array. The copy has no name of its own, so Java's error message can only call it `<local3>`. The message says
that copy, which is `lines`, is `null`."""),
# curl @ file, Git Bash
(r"""Windows' command windows treat quotes
differently from Git Bash, so let `curl` read the body from the file with `@`:""",
 r"""Quotes inside a command work differently in
the Windows Command Prompt than in other terminals, so let `curl` read the body from the file with `@`. Here `@` means
"read the body from this file"; it is not an annotation like `@PostMapping`:"""),
(r""" (All three are accepted or crash until
4.3.)""",
 r""""""),
# 4.2: stack trace consistency
(r"""the **stack trace**: the methods that were running, most recent call first.""",
 r"""the **stack trace**: the methods that were running when it was thrown, most recent call first."""),
# 4.2: inheritance preface, before the checked / unchecked paragraph
(r"""Java sorts exceptions into two groups. `IllegalArgumentException` is **unchecked**: you may throw it from anywhere.""",
 r"""**A small idea first: kinds of kinds.** Every `Dosa` is a `Dish`. In Java we write `class Dosa extends Dish`, and
`extends` means "is a kind of". Whatever a `Dish` can do, a `Dosa` can do too, and a `Dosa` fits wherever a `Dish` is
asked for. We say `Dosa` is *below* `Dish` (Java calls this *inheritance*). Exceptions are arranged the same way:
`IllegalArgumentException` is a kind of `RuntimeException`, and `RuntimeException` is a kind of `Exception`. A `catch`
for a kind also catches every kind below it, so `catch (Exception e)` catches nearly everything. That is all of this
idea that the chapter needs.

Java sorts exceptions into two groups. `IllegalArgumentException` is **unchecked**, like every kind below
`RuntimeException`: you may throw it from anywhere."""),
# main
(r"""In chapter 1, `main` made network calls that can throw checked exceptions, and nobody calls `main`, so it passed the
problem on to the program as a whole: `main` said `throws Exception`, and the program stopped if something failed.""",
 r"""In chapter 1, `main` made network calls that can throw checked exceptions. No method of ours calls `main`: Java itself
does. So `main` passed the problem on to Java with `throws Exception`. An exception that leaves `main` goes to Java,
which stops the program and prints the exception."""),
# Tomcat
(r"""up into Spring and Tomcat, and they answered 500.""",
 r"""up into Spring and Tomcat (the web server inside our app, 2.3), and they answered 500."""),
# generics
(r"""A response we build ourselves: status, headers and body in one object. The `?` means "any kind of body": a `Receipt` when it works, an `ErrorReply` when it does not.""",
 r"""A response we build ourselves: status, headers and body in one object. Write it exactly like this for now. The `<?>` lets the body be either record: a `Receipt` when it works, an `ErrorReply` when it does not. The angle brackets are explained in chapter 5."""),
(r"""An `AtomicInteger` is a counter that stays correct when many requests add to it at the same moment.""",
 r"""An `AtomicInteger` is a counter that stays correct when many requests add to it at the same moment. (Why a plain `int` is not enough: see "Why it is what it is" below.)"""),
# exception card
(r"""plain: An object that means "something went wrong". `throw` sends it up the chain of method calls; its stack trace lists the methods it passed through.""",
 r"""plain: An object that means "something went wrong". `throw` sends it up the chain of method calls. Its stack trace lists the methods that were running when it was thrown."""),
(r"""*Stack trace*: the list of method calls that were active when the exception was made.""",
 r"""*Stack trace*: the list of method calls that were running when the exception was thrown."""),
(r"""where a plain return value always means status 200 with that value as the body.""",
 r"""where a plain return value normally means status 200 with that value as the body (an annotation such as `@ResponseStatus` can change that)."""),
# -1 vs -3
(r"""is silent: the -1 would be added into a total, just as -3 Idli gave a total of -90 in 4.1.""",
 r"""is silent: the -1 would be added into a total as if it were a price, and the total would be wrong with no
warning. (In 4.1 the quantity -3 did the same kind of harm: a total of -90, and nobody complained.)"""),
# 201 and RFC
(r"""201 means "worked, and *something new now
exists*". The HTTP standard (RFC 9110, section 15.3.2, read on 10 December 2026) says that the new thing is
identified by the `Location` header, or, when there is none, by the address of the request. So a good `POST` that
creates something sends 201 and says where to find it.""",
 r"""201 means "worked, and *something new was
made*"; in Lunchbox that is a new order number. The HTTP standard says that the new thing is identified by the
`Location` header, or, when there is none, by the address of the request. (The standard is RFC 9110, section 15.3.2,
read on 10 December 2026. An RFC is one of the numbered documents that define internet standards.) So a good `POST`
that creates something sends 201 and says where to find it."""),
# AtomicInteger picture
(r"""**Why `AtomicInteger` and not a plain `int`?** The bean is shared: many requests may ask for the next number at the
same moment, and a plain `int` could hand two students the same number. In chapter 3 you learned never to keep
*per-request* data in a bean; a counter is shared data on purpose, so it must be safe to share. Chapter 13 shows how,
and chapter 6 replaces it with numbers from a database.""",
 r"""**Why `AtomicInteger` and not a plain `int`?** The bean is shared, and Tomcat runs each request on its own worker, a
thread (2.4, "Which thread runs your method?"). So two requests can ask for the next number at the same instant. Say
the counter is at 101. A plain `int` takes three small steps: read the number, add 1, write it back. Now two students
order at the same instant:

1. Both threads read the counter, and both see 101.
2. Both add 1, and both get 102.
3. Both write 102 back, and both students are given order number 102.

An `AtomicInteger` does the read, the add and the write as one step that cannot be cut in half, so the second student
gets 103. In chapter 3 you learned never to keep *per-request* data in a bean; a counter is shared data on purpose, so
it must be safe to share. Chapter 13 teaches threads properly, and chapter 6 replaces this counter with numbers from a
database."""),
(r"""(a) Worked, and a new order exists → **201**.""",
 r"""(a) Worked, and a new order number was given out → **201**."""),
# database not yet taught
(r"""q: A student sends a perfectly good order, but the canteen's database (chapter 6) is switched off, so Lunchbox cannot save it. Which kind of status should the phone get?""",
 r"""q: A student sends a perfectly good order, but the kitchen computer that stores orders is switched off, so Lunchbox cannot save the order. Which kind of status should the phone get?"""),
(r"""choice: 4xx, because the phone could not find the database""",
 r"""choice: 4xx, because the phone asked for something that is not available"""),
(r"""How many of the program's own lines print before it crashes?""",
 r"""How many `println` lines print before the error message?"""),
# idioms
(r"""so it sails past the `catch`:""",
 r"""so the `catch` does not take it:"""),
(r"""and 4.3 shuts this particular door properly.""",
 r"""and 4.3 fixes this case properly."""),
(r"""It is tempting to write `catch (Exception e)` and answer""",
 r"""It is tempting to write `catch (Exception e)`, which catches almost every kind of exception, and answer"""),
(r"""Exceptions of that kind (and kinds below it). Other kinds pass through.""",
 r"""Exceptions of that kind, and of every kind that `extends` it (the kinds below it). Other kinds pass through."""),
(r"""What is a stack trace? || The list of method calls that were running when the exception was made, most recent call first, with file and line.""",
 r"""What is a stack trace? || The list of method calls that were running when the exception was thrown, most recent call first, with file and line."""),
# 4.3 opening: layouts, short sentences
(r"""Gate 2, the rules, does not exist yet, so a quantity of -3 gives a total of -90 and a 201, and a missing `lines` gives a
500 and a stack trace. And gate 3's replies are a mess: Lunchbox now speaks in two shapes: Spring's own `{"timestamp":…,"status":…,"error":…,"path":…}` and our
`{"error":…}`. Every new controller with its own `try`/`catch` would invent a third.

How do we refuse bad data *before* our code runs, giving every reason at once, and how do we give every error the
same shape from one place?""",
 r"""Gate 2, the rules, does not exist yet. So a quantity of -3 gives a total of -90 and a 201. A missing `lines` gives a
500 and a stack trace.

The replies of gate 3 are a mess too. Lunchbox now has two layouts for an error. One is Spring's own:
`{"timestamp":…,"status":…,"error":…,"path":…}`. The other is ours: `{"error":…}`. Every new controller with its own
`try`/`catch` would invent a third layout.

How do we refuse bad data *before* our code runs, giving every reason at once, and how do we give every error the
same layout from one place?"""),
# who lists the broken rules
(r"""before your method runs and refuses the request itself, listing every rule that is broken. Then put all error replies
in one `@RestControllerAdvice` class, in a standard shape called a problem detail.""",
 r"""before your method runs, and throws an exception if any rule is broken. Then put all error replies in one
`@RestControllerAdvice` class of ours, `ApiErrors`: it answers that exception with a 400 that lists every broken rule,
in a standard shape called a problem detail."""),
(r"""One new line in `pom.xml` brings the checking library (a *starter*,
as in 2.3):""",
 r"""One new `<dependency>` block in `pom.xml` brings the checking library
(a *starter*, as in 2.3):"""),
(r"""The 1 is plain sense (we saw -90).""",
 r"""Fewer than 1 plate makes no sense (we saw a total of -90)."""),
# inheritance in the 4.3 steps
(r"""`extends` means "is a kind of". Ours is a kind of `RuntimeException`""",
 r"""`extends` means "is a kind of" (see "kinds of kinds" in 4.2). Ours is a kind of `RuntimeException`"""),
(r"""| Hand the message up to `RuntimeException`, so that `getMessage()` returns it.""",
 r"""| `super(…)` calls the constructor of the kind above (here `RuntimeException`) and hands it the message, so that `getMessage()` returns it."""),
# 4.3 Validator, ApiErrors lanes
(r"""::: watch
::: seq title="An order with a broken rule"
""",
 r"""::: watch
New lanes: **Validator** is the checking code that `spring-boot-starter-validation` brings. `ApiErrors` is our own class
from Piece 23. `Router` is the same as in 4.1.

::: seq title="An order with a broken rule"
"""),
# school gate -> guard at the entrance
(r"""Think of the school gate. The guard has a list (the rules) and checks every bag at the gate *before* anyone enters
(the `@Valid`). A refusal slip is never written by the guard: it comes from one office with one form, the same for
every gate (the advice).""",
 r"""Think of the guard at the school entrance. The guard has a list (the rules) and checks every bag *before* anyone goes
in (the `@Valid`). A refusal slip is never written by the guard: it comes from one office with one form, the same for
every entrance (the advice)."""),
(r"""because the body sometimes travels without the status line.""",
 r"""because sometimes a program keeps only the body, for example in a log."""),
(r"""(Compare with the earlier run: the **order of the list is not promised**. The rules are checked in no fixed order,
so do not write code that depends on it.)""",
 r"""(Look at the order of this `broken` list: `lines[1].dish` is first, and `student`, the first field in the JSON, is
second. In the earlier reply for three broken rules (the second request of the first run in this section) the list
happened to follow the JSON. The **order of the list is not promised**: the checker reports the rules in no fixed
order, so do not write code that depends on it.)"""),
# HV000271 and angle brackets
(r"""The server log of the real run above carries this line:""",
 r"""The server log of the real run above carries this warning. (`HV000271` is only its code: HV stands for Hibernate
Validator, the checking library that the starter brings.)"""),
(r"""*inside* a container's brackets,
as in `List<@Valid OrderLine>`. Arrays have no brackets of that kind,""",
 r"""*inside* a container's angle brackets `< >`,
as in `List<@Valid OrderLine>`. Arrays have no angle brackets,"""),
(r"""Spring then answers 400 itself and lists every broken rule.""",
 r"""Spring then checks them and throws before your method runs; `ApiErrors` answers 400 and builds the list of every broken rule."""),
(r"""Runs the record's constraints after Jackson built it and before the method runs; broken rules give 400.""",
 r"""Runs the record's constraints after Jackson built it and before the method runs; a broken rule makes Spring throw, and our advice answers 400."""),
(r"""before the method runs, refusing the request with a list of every broken rule. The second part is a **controller advice**:""",
 r"""before the method runs, and throws an exception when a rule is broken. The second part is a **controller advice**:"""),
(r"""returning a **problem detail**, the standard error shape of RFC 9457, with the members `title`, `status` and `detail`,
served as `application/problem+json`.""",
 r"""returning a **problem detail**, the standard error shape of RFC 9457, with the members `title`, `status` and `detail`,
served as `application/problem+json`. The advice also builds the list of every broken rule."""),
# reference table and practice paper
(r"""| HV000271 … @Valid on a container … | `@Valid` on an array or list is old style: it still works, but is discouraged |""",
 r"""| `HV000271` … @Valid on a container … | a warning code (HV: Hibernate Validator, the checking library): `@Valid` on an array or list is old style; it still works, but is discouraged |"""),
(r"""(`RuntimeException` and its kinds) need not be,""",
 r"""(`RuntimeException` and the kinds below it) need not be,"""),
# cheat sheet
(r"""a missing `int` is a 400; a missing text or array is `null`.""",
 r"""a missing `int` is a 400 (Spring Boot 4); a missing text or array is `null`, which our rules (4.3) turn into a 400,
and which crashes our code with a 500 if no rule checks it."""),
(r"""`catch (X e)` of the same kind (or a parent kind). Checked (`Exception`) need `throws` or a `catch`; unchecked
(`RuntimeException` and kids) do not.""",
 r"""`catch (X e)` of the same kind (or a kind above it). Checked (`Exception`) need `throws` or a `catch`; unchecked
(`RuntimeException` and the kinds below it) do not."""),
(r"""`@Min(1)` `@Max(10)` `@Size(max=30)` on record components;""",
 r"""`@Min(1)` `@Max(10)` on record components (and `@Size(max = 5)`, from the lab);"""),
(r"""-90 total from quantity -3 · `HV000271` warning for `@Valid` on an array.""",
 r"""-90 total from quantity -3 · a log warning (code `HV000271`) for `@Valid` on an array."""),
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
