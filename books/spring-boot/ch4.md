+++
num = 4
title = "Data in, data out"
promise = "After this chapter you can accept an order as JSON, check it against rules, answer with the right status code (201 when something was created, 400 when the request is wrong), and turn every failure into a clean, readable error reply instead of a crash."
time = "2 hours"
+++

::: open
**The story so far.** Lunchbox 0.3 can show the menu and total a list of dishes, but only a list typed into the
code. A classmate cannot send *her* order. And when something is wrong, Lunchbox has no way to say what.

This chapter opens the door in both directions: orders come **in** as JSON, and answers, good or bad, go **out** in
a form a phone app can read.

**The one picture of this chapter: three gates.** An order passes three gates on its way in. At each one it can be
turned away with an error reply.

::: svg caption="Three gates. Gate 1: can the JSON be read as an order (4.1)? Gate 2: do the values obey the rules (4.3)? Gate 3: did our own code manage it, or did it throw (4.2)? Every exit on the right is an error reply; 4.3 makes them all look alike."
<svg viewBox="0 0 360 330" role="img" aria-label="A request passes gate 1 (readable), gate 2 (allowed) and gate 3 (did it work) and ends as 201 Created; each gate has an exit to an error reply">
<g font-size="13">
<rect x="14" y="8" width="210" height="42" rx="8" fill="#63e6be" stroke="#141414" stroke-width="3"/>
<text x="119" y="26" text-anchor="middle" font-weight="800" style="fill:#141414">Request</text>
<text x="119" y="43" text-anchor="middle" font-size="11.5" class="mono" style="fill:#141414">POST /orders + JSON text</text>
<path d="M119 50 V70" class="stroke" stroke-width="3" fill="none"/><path d="M113 64 l6 8 l6 -8" class="stroke" stroke-width="3" fill="none"/>
<rect x="14" y="72" width="210" height="50" rx="8" fill="#ffe066" stroke="#141414" stroke-width="3"/>
<text x="119" y="91" text-anchor="middle" font-weight="800" style="fill:#141414">Gate 1: readable?</text>
<text x="119" y="108" text-anchor="middle" font-size="11.5" style="fill:#141414">text becomes an OrderRequest</text>
<path d="M224 97 H252" class="stroke" stroke-width="3" fill="none"/><path d="M246 91 l8 6 l-8 6" class="stroke" stroke-width="3" fill="none"/>
<rect x="256" y="80" width="90" height="34" rx="8" fill="#ff8787" stroke="#141414" stroke-width="3"/>
<text x="301" y="102" text-anchor="middle" font-weight="800" style="fill:#141414">400</text>
<path d="M119 122 V142" class="stroke" stroke-width="3" fill="none"/><path d="M113 136 l6 8 l6 -8" class="stroke" stroke-width="3" fill="none"/>
<rect x="14" y="144" width="210" height="50" rx="8" fill="#ffe066" stroke="#141414" stroke-width="3"/>
<text x="119" y="163" text-anchor="middle" font-weight="800" style="fill:#141414">Gate 2: allowed?</text>
<text x="119" y="180" text-anchor="middle" font-size="11.5" style="fill:#141414">rules on the values</text>
<path d="M224 169 H252" class="stroke" stroke-width="3" fill="none"/><path d="M246 163 l8 6 l-8 6" class="stroke" stroke-width="3" fill="none"/>
<rect x="256" y="152" width="90" height="34" rx="8" fill="#ff8787" stroke="#141414" stroke-width="3"/>
<text x="301" y="174" text-anchor="middle" font-weight="800" style="fill:#141414">400</text>
<path d="M119 194 V214" class="stroke" stroke-width="3" fill="none"/><path d="M113 208 l6 8 l6 -8" class="stroke" stroke-width="3" fill="none"/>
<rect x="14" y="216" width="210" height="50" rx="8" fill="#ffe066" stroke="#141414" stroke-width="3"/>
<text x="119" y="235" text-anchor="middle" font-weight="800" style="fill:#141414">Gate 3: did it work?</text>
<text x="119" y="252" text-anchor="middle" font-size="11.5" style="fill:#141414">our code may throw</text>
<path d="M224 241 H252" class="stroke" stroke-width="3" fill="none"/><path d="M246 235 l8 6 l-8 6" class="stroke" stroke-width="3" fill="none"/>
<rect x="256" y="224" width="90" height="34" rx="8" fill="#ff8787" stroke="#141414" stroke-width="3"/>
<text x="301" y="246" text-anchor="middle" font-weight="800" style="fill:#141414">4xx or 500</text>
<path d="M119 266 V286" class="stroke" stroke-width="3" fill="none"/><path d="M113 280 l6 8 l6 -8" class="stroke" stroke-width="3" fill="none"/>
<rect x="14" y="288" width="210" height="36" rx="8" fill="#63e6be" stroke="#141414" stroke-width="3"/>
<text x="119" y="311" text-anchor="middle" font-weight="800" style="fill:#141414">201 Created + receipt</text>
</g>
</svg>
:::

Every section of this chapter is about one gate: what it checks, what it does when the check fails, and what the
phone sees.

The gates are numbered in the order a request meets them. The sections are not. We teach gate 1 (4.1), then gate 3
(4.2), then gate 2 (4.3), because the error replies of gate 2 are made with exceptions, and 4.2 is where exceptions
are taught.

::: readiness
Can you read a `@GetMapping` method and say which request it answers, and what it returns? || `@GetMapping("/menu") public Dish[] menu()` answers `GET /menu` and returns the menu, which Spring turns into JSON. If not, revise 2.4 and 2.5. || order-in
Do you know what a status code is, and why 404 and 405 differ? || The three-digit number in a response's first line. 404: no such address. 405: the address exists but not for that method. || order-in
Can you say what `throws Exception` on `main` meant in chapter 1? || Not yet? Good: 4.2 explains it from zero. || failing
Do you know what a constructor is and what `final` does to a field? || A constructor runs when the object is made; a `final` field is set once and never changed (3.1). || order-in
:::
:::

## 4.1 An order arrives
{id=order-in teaches=request-body,record,deserialization needs=json,serialization,http-method,body,content-type,handler-method,controller time=40 code=records}

::: already
Can you write a `@PostMapping` method with a record parameter marked `@RequestBody`, and say what Spring does with
the JSON before your method runs? Then [skip to 4.2](#failing).
:::

::: question
Asha wants to order 2 Idli and 1 Dosa from her phone. A `GET` request has nowhere sensible to carry that, so her
phone sends a `POST /orders` and puts the order in the **body**, as JSON text:

::: src json title="What Asha's phone sends (the body)"
{"student":"Asha","lines":[{"dish":"Idli","quantity":2},{"dish":"Dosa","quantity":1}]}
:::

How does a Java method receive this as an object it can ask `request.student()` and `request.lines()`, and how does
it become a total? (In the picture of the chapter this is **gate 1**: can the JSON be read as an order?)
:::

::: breath
Mark a method parameter `@RequestBody`, and Spring reads the JSON text of the request and builds a Java object from
it before your method runs. A **record** is the shortest way to write that object: a class that only carries data.
:::

::: build
**Step 1: what does the method get with no help?** Ask for the body as a plain `String`:

::: piece Piece 16: take the body as it comes
::: code code/ch4/s0/src/main/java/com/example/lunchbox/OrderController.java title=OrderController.java
:::

::: steps
`@PostMapping("/orders")` | Run this method for `POST /orders`. It is `@GetMapping`'s sister (2.4): the same idea, a different HTTP method.
`@RequestBody String raw` | "Give me the body of the request." The label sits on the parameter, because the body is what fills it.
`raw.length()` | An ordinary `String` method from Class X: the number of characters.
:::
:::

::: run ch4-s0-run show=steps
:::

Spring gave us the text unchanged: **{= grab("ch4-s0-run", r"Got (\d+) characters", 0) =} characters**. To find
Asha's name in it we would have to cut the text by hand: find the quotes, skip the commas, still be right when a name
contains a comma. That is the work we want done *for* us. (The reply came back as `text/plain` because our method
returned a `String`; compare the next run.)

**Step 2: the object we want.** In chapter 3, a `Dish` with two fields took fifteen lines. Java has a shorter way to
write a class that only carries data:

::: piece Piece 17: a record
::: code code/ch3/s1/src/main/java/com/example/lunchbox/Dish.java title="Dish.java (chapter 3)"
:::
::: code code/ch4/c1/Records.java title=Records.java
:::

::: steps
`record Dish(String name, int price) { }` | One line replaces the fields, the constructor and the getters. The names inside the round brackets ( ) are the **components**.
`new Dish("Idli", 30)` | Used exactly like a class: `new`, then the values in order.
`idli.name()` | Reading a component: the component's own name, with no `get` in front.
`System.out.println(idli)` | Java writes a readable `toString` for you.
`idli.equals(another)` | And an `equals` that compares the *contents*, not whether the two names point to the same object.
:::
:::

::: run ch4-c1
:::

`Equal? {= grab("ch4-c1", r"Equal\? (\w+)", 0) =}` but `Same object? {= grab("ch4-c1", r"Same object\? (\w+)", 0) =}`:
two separate objects with the same contents count as equal. For data that is exactly what you want.

**Step 3: the whole order.** An order is a student and some lines. A line is a dish and a quantity. Three records:

::: piece Piece 18: Lunchbox takes orders
::: code code/ch4/s1/src/main/java/com/example/lunchbox/OrderLine.java title=OrderLine.java
:::
::: code code/ch4/s1/src/main/java/com/example/lunchbox/OrderRequest.java title=OrderRequest.java
:::
::: code code/ch4/s1/src/main/java/com/example/lunchbox/Receipt.java title=Receipt.java
:::
::: code code/ch4/s1/src/main/java/com/example/lunchbox/OrderService.java title=OrderService.java from=code/ch3/s6-fixed/src/main/java/com/example/lunchbox/OrderService.java
:::
::: code code/ch4/s1/src/main/java/com/example/lunchbox/OrderController.java title=OrderController.java from=code/ch4/s0/src/main/java/com/example/lunchbox/OrderController.java
:::

::: steps
`record OrderRequest(String student, OrderLine[] lines)` | An order *contains* lines: a record may hold other records, and arrays of them.
`sum += prices.priceOf(line.dish()) * line.quantity()` | The new line in `OrderService`: price of one plate times the number of plates, added to the running sum.
`place(@RequestBody OrderRequest request)` | The parameter's type tells Spring what to build from the JSON.
`return new Receipt(request.student(), total)` | We return a record too; Spring turns it into JSON (2.5).
:::
:::

`Dish` is now a record as well. Nothing else in the menu code changed. Start Lunchbox, ask for the menu, then send Asha's order:

::: run ch4-s1-run show=steps
:::

Three things to read:

- `/menu` prints the **same JSON as in chapter 3**, though `Dish` is now a record. Same names, same output.
- Asha's order came back as **`{= grab("ch4-s1-run", r"total.:(\d+)", 1) =}`**: 2 Idli at 30, plus 1 Dosa at 40.
  We wrote no code to read the JSON. Spring did it with Jackson, the library that reads and writes JSON (2.1, 2.5),
  and built an `OrderRequest` first.
- The status line says `200`, which only means "it worked". A more exact code exists for a new order; 4.2 uses it.

::: analogy
A paper order form has boxes: *name*, then rows of *dish* and *how many*. The record is the form's layout. The JSON
is what the student wrote. Spring is the clerk who copies each answer into the right box, matching them by the label
on the box.
**Where it stops being true:** a clerk would ask the student when a box is empty. Spring does not ask: for a
missing `student` it quietly writes "nothing" (`null`). (See "When it goes wrong".)
:::
:::

::: names
::: define request-body
term: Request body (`@RequestBody`)
plain: The data a client sends after the headers of a request, and the label that tells Spring to hand that data to a method parameter.
textbook: `@RequestBody` marks a handler-method parameter that is bound to the body of the web request: Spring picks a message converter by the request's `Content-Type` and converts the body into the parameter's type.
read: "request body", or "at Request Body" for the label.
confused: Not the same as a query string (`?a=1` at the end of the address) or a part of the path. Those are in the first line; the body comes after the headers.
:::

::: define record
term: Record
plain: A short way to write a class that only carries data. You list its components; Java writes the constructor, the reading methods, `equals` and `toString`.
textbook: A record is a restricted form of class that declares a fixed group of named components, whose values cannot change after creation; the compiler derives the canonical constructor, one accessor per component, and `equals`, `hashCode` and `toString` from them.
letters: *Accessor* means a method that reads a field.
read: "a record of Dish"; its fields are called components.
confused: Not a row of a database (chapter 6), and not a class with setters: a record's components are set once, in the constructor, and never changed.
:::

::: define deserialization
term: Deserialization
plain: Turning text, here JSON, back into a Java object. It is serialization (2.5) run backwards.
textbook: Deserialization is the process of reconstructing an object from the text (or bytes) that represent it. In a web application a message converter (Jackson, for JSON) maps the request body onto an instance of the declared parameter type.
confused: Java also has its own, older "serialization" of objects into bytes. This book means the JSON kind. Deserialization is also more than reading the text: it reads the structure *and* builds the object from it.
:::
:::

::: watch
Who is who: **Router** is Spring's `DispatcherServlet` from 2.3, the part that finds the handler method for each
request. **Jackson** is the library that reads and writes JSON. The other lanes are `curl` and our own classes.

::: seq title="One order, step by step"
lanes: curl | Router | Jackson | OrderController | OrderService
curl -> Router: POST /orders + JSON text // The body is just text, after the headers.
@ Router: finds @PostMapping("/orders") // Method and path both match: the handler is place(...).
@ Router: reads Content-Type: application/json // Picks the JSON reader. (text/plain finds none: 415.)
Router -> Jackson: the text, and "make me an OrderRequest" // The parameter's type says which class to build.
Jackson -> Router: OrderRequest("Asha", [two lines]) // Built by matching names: "student" fills student, "lines" fills lines.
Router -> OrderController: place(request) // Only now does our code run.
OrderController -> OrderService: total(request.lines()) // Business logic stays out of the controller (chapter 3).
OrderService -> OrderController: the total // Price times quantity, summed.
OrderController -> Router: Receipt("Asha", total) // A record again.
Router -> curl: 200 OK + JSON text // Jackson goes the other way now: serialization.
:::
:::

::: why
**Why `POST` with a body, and not `GET /order?student=Asha&dish=Idli&quantity=2`?** Three reasons. A URL is for
*which thing*, not for the data; an order with ten lines would make a very long, ugly address. A `GET` must be safe to
repeat: browsers retry it, caches store it (1.6). Placing an order is not safe to repeat, since two requests would
mean two orders. And addresses are written into the server's log, the text it prints about every request. An order should not be
copied there.

**Why does the `Content-Type` header matter?** Spring keeps a list of readers (JSON, plain text, forms…) and
picks one by that header. With no header, or with a header that has no reader, Spring cannot know how to read the bytes.
So it refuses with **415 Unsupported Media Type** (see "When it goes wrong").

**Why a record and not a class?** Both work. A request is data that arrives once and is only read, so a record's
promise is exactly right: made once, never changed. And there is nothing to write: no getters and no setters.

**Why must the JSON keys match the component names?** Jackson has no other way to know which value goes where.
It looks at each key, finds the component with that name, and collects the values. The order of the keys does not
matter. Only the names do.
:::

::: example id=ex-total kind=order-total title="What total does the receipt show?"
var: idli = 2 | 1..9
var: dosa = 1 | 1..9
ask: Asha's order has {idli} Idli at ₹30 each and {dosa} Dosa at ₹40 each. What `total` does the receipt show?
step: `OrderService.total` starts with `sum = 0`. | Nothing ordered yet, so nothing to pay.
step: First line, Idli: 30 × {idli} = {= 30*idli =}. Now `sum` is {= 30*idli =}. | Price of one plate times the number of plates (`priceOf(...) * quantity()`).
step: Second line, Dosa: 40 × {dosa} = {= 40*dosa =}. Now `sum` is {= 30*idli =} + {= 40*dosa =} = {= 30*idli + 40*dosa =}. | Each line is added to the running sum.
step: No lines are left, so the method returns `sum`. | The loop is over.
final: The receipt shows `"total":{= 30*idli + 40*dosa =}`.
practice: A made-up order has **{idli} Idli** (₹30 each) and **{dosa} Dosa** (₹40 each), and nothing else. What total does the receipt show?
try: idli = 1..9, dosa = 1..9
start: idli = 3, dosa = 2
answer: 30*idli + 40*dosa
mistake: 30 + 40 => That is one plate of each. Each price is multiplied by its own quantity first, then the lines are added.
mistake: 30*idli => That is the Idli line only. Add the Dosa line too.
mistake: 70*(idli + dosa) => That charges every plate ₹70. An Idli costs ₹30 and a Dosa ₹40, so multiply each by its own count.
hint: Do one line at a time: price × quantity. Then add the lines.
hint: The Idli line is 30 × {idli}. The Dosa line is 40 × {dosa}.
:::

With Asha's real numbers (2 Idli, 1 Dosa) the worked example gives {= 30*2 + 40*1 =}, and the real run above
printed `{= grab("ch4-s1-run", r"total.:(\d+)", 1) =}`. The code and the example agree.

::: worked kind=record-json title="Which key fills which component?"
**Question.** `record OrderLine(String dish, int quantity)`. The body is `{"quantity":3,"dish":"Vada"}`. What do
`dish()` and `quantity()` return? Then the body is `{"dish":"Idli","qty":2}`. What happens?

::: steps
List the components: `dish` (a `String`) and `quantity` (an `int`). | Jackson builds the record by *name*.
First body: key `quantity` matches component `quantity`: value 3. | The position in the text does not matter.
Key `dish` matches component `dish`: value "Vada". | Same rule.
Every component has a value, so the record is built. | Nothing is missing.
Second body: key `dish` matches: "Idli". Key `qty` matches no component. | A key that matches nothing is ignored (the real run with `"note"` does the same).
Component `quantity` has no value, and an `int` cannot hold "nothing". | Jackson refuses to build it.
**Final:** first body: `dish()` is "Vada" and `quantity()` is 3. Second body: no object is built; the reply is 400. |
:::
:::

::: turn
::: q from=ex-total
:::

::: q type=choice kind=record-json
q: `record Dish(String name, int price)`. The body is `{"price":40,"name":"Dosa","spicy":true}`. What does `price()` return, and what happens to `spicy`?
choice: 40, and `spicy` is ignored, because no component has that name
choice: 40, but Spring answers 400 because of `spicy`
choice: 0, because `price` is the second component in the record but the first key in the JSON
answer: 1
hint: Does Jackson match by position or by name?
hint: What did the real run do with the key `note`?
solution: Matching is by name, so `price()` is 40 whatever the order. A key with no matching component, like `spicy` or the `note` in our run, is ignored.
:::

::: q type=text kind=record-json
q: `record OrderLine(String dish, int quantity)`. The phone sends `{"dish":"Idli"}` with no `quantity`. What status code does it get?
answer: 400
accept: 400 bad request|bad request
mistake: 200 => Spring would only answer 200 if an object were built. An `int` cannot hold "nothing", so no object is built.
mistake: 500 => A 500 means our code crashed. Here Jackson refuses before our code runs, which is the sender's problem: a 4xx.
hint: Compare the second body in the worked example: a missing `int`.
hint: Whose fault is a request that cannot be turned into an object?
solution: `quantity` is an `int`, which cannot hold "nothing", so Jackson refuses to build the record and Spring answers **400**.
:::
:::

::: change
**Add a key nobody asked for.** Send an order of 2 Idli, with a `"note":"no chutney"` key added to the line. No
component is called `note`:

::: run ch4-s1-wrong show=steps step=8
:::

The reply says `{= grab("ch4-s1-wrong", r"total.:(\d+)", 7) =}`, which is 2 × 30 = {= 2*30 =}: the unknown key was ignored, and the rest of the order
was read as usual.
:::

::: wrong
::: trap
**The JSON is cut off** (the closing `]` and `}` never arrive). Jackson cannot read it, so no `OrderRequest` is built, and Spring
answers for us. Our method never runs:

::: run ch4-s1-wrong show=steps step=1
:::

::: run ch4-s1-wrong show=server from="JSON parse error" cut=2
:::

The phone sees only "400 Bad Request". The reason is in the server log.
:::

::: trap
**Wrong `Content-Type`.** With `text/plain` Spring has no JSON reader to pick, so it refuses **before reading the
body**:

::: run ch4-s1-wrong show=steps step=2
:::

`415 Unsupported Media Type`. In the reply, the `Accept` header (a reply header here) lists which types *would*
have worked.
:::

::: trap
**A missing number.** The key is spelt `qty`, so `quantity` receives nothing, and an `int` cannot be nothing:

::: run ch4-s1-wrong show=steps step=7
:::

::: run ch4-s1-wrong show=server from="Cannot map" cut=2
:::

A missing `int` is refused with 400. (Older versions, Spring Boot 3 with Jackson 2, silently used 0 instead: a
good reason to know which version you are on.)
:::

::: trap
**A missing text or array becomes `null`, and then our own code crashes.** The phone leaves out `lines`.
Jackson is happy (a `String` or an array *can* be `null`), but `OrderService` then tries to loop over `null`, and that crashes:

::: run ch4-s1-wrong show=steps step=4
:::

::: run ch4-s1-wrong show=server from="Request processing failed" cut=6
:::

A **500** is *our* crash, not the sender's mistake, and the phone learns nothing. (The odd name `<local3>` in the
message stands for `lines`: see "Under the hood" below.) 4.2 explains the log lines, and 4.3 stops this at the door.
:::

::: trap
**Nobody complained, and the answer is nonsense.** Two orders that Lunchbox accepts without a word:

::: run ch4-s1-wrong show=steps step=5
:::

::: run ch4-s1-wrong show=steps step=6
:::

A quantity of -3 gives a total of **{= grab("ch4-s1-wrong", r"total.:(-?\d+)", 4) =}**: the canteen would owe Asha
money. And a Pizza, which is not on the menu, costs 25, because `NormalPrices` answers 25 for any name it does not
know. 4.2 and 4.3 fix both.
:::
:::

::: real
Write Asha's order into a file `order.json`, with your own name and dishes. Quotes inside a command work differently in
the Windows Command Prompt than in other terminals, so let `curl` read the body from the file with `@`. Here `@` means
"read the body from this file"; it is not an annotation like `@PostMapping`:

`curl -sS -i -X POST -H "Content-Type: application/json" -d @order.json http://localhost:8080/orders`

Then send it three more times: once with a name but no `lines`, once with `"quantity":-1`, once with a dish
that is not on the menu. Which of your three bad orders does Lunchbox accept?
:::

::: hood How Jackson knows a record's names
A record's component names are stored in the compiled class itself, and Java can read them back with reflection
(2.2), the same trick the router used to read `@Route`:

::: code code/ch4/c1/Components.java title=Components.java
:::

::: run ch4-c1-components
:::

Jackson asks the class for these components, finds the names `dish` and `quantity`, collects a value for each from
the JSON, and calls the record's constructor with them in that order. That is why a record needs no setters and no
extra settings. An ordinary class has to give Jackson a way in (a no-argument constructor plus setters, or constructor
parameter names kept in the compiled file). Going the other way, from a `Receipt` to text, Jackson reads the same
components: that is why `Receipt` came out as `{"student":…,"total":…}`.

One odd name from the 500 trap above: `<local3>`. For a `for` loop over an array, the compiler makes a hidden copy of
the array. The copy has no name of its own, so Java's error message can only call it `<local3>`. The message says
that copy, which is `lines`, is `null`.
:::

::: keep
- `@RequestBody` hands the request's body to a parameter. Spring picks the reader by `Content-Type`, and a **record** parameter is built from the JSON (**deserialization**) by matching *names*.
- A record is a class that only carries data: components in round brackets, constructor, `name()` readers, `equals` and `toString` for free.
- Text and arrays can be `null`; an `int` cannot be missing. Nothing yet stops a wrong order (-3 Idli, a Pizza); that is gates 2 and 3.

::: cards
Which label hands a request's body to a method parameter? || `@RequestBody`.
How does Jackson decide which JSON value goes in which record component? || By name: the key must equal the component's name. Order does not matter.
What is a record? || A class that only carries data: Java writes the constructor, the readers, `equals` and `toString`.
What does Spring answer to a body that is not valid JSON? || 400 Bad Request; our method never runs.
What does Spring answer when `Content-Type` is `text/plain` and the method wants JSON? || 415 Unsupported Media Type.
Why POST for an order, not GET? || The data is large and structured, a GET must be safe to repeat, and addresses end up in logs.
:::
:::

## 4.2 When code says no
{id=failing teaches=exception,try-catch,response-entity needs=status-code,body,request-body,record,handler-method,controller time=40 code=exceptions,inheritance code_glosses=threads}

::: already
Can you say what `throw`, `throws` and `try`/`catch` do, and build a `201 Created` and a `400 Bad Request` with
`ResponseEntity`? Then [skip to 4.3](#rules).
:::

::: question
Asha orders a Pizza. Lunchbox has no Pizza, yet in 4.1 it accepted the order and charged 25. The order must be
**refused**, and the phone must be told *why*.

That needs two things we do not have. First, the code deep inside `priceOf` must be able to say "I cannot do this",
although `priceOf` has to return a number. Second, the controller must turn that into a **400** with a reason, and
turn a good order into a **201** that says "created". (This is **gate 3**: did our own code manage it?)
:::

::: breath
When a method cannot do its job, it does not return. It **throws an exception**, which travels up through the
methods that called it until one of them **catches** it with `try` and `catch`, or until the program stops. The code
that catches decides what to do instead: here, answer 400.
:::

::: build
**Step 1: what happens when nobody catches it?** `priceOf` ends with a `throw` for a dish it does not know. Run it
in plain Java first, with no Spring:

::: piece Piece 19: throw, and nobody catches
::: code code/ch4/e1/Crash.java title=Crash.java
:::

::: steps
`throw new IllegalArgumentException("No such dish: " + dish)` | Make an exception object and throw it. `IllegalArgumentException` is a ready-made kind that means "you gave me a value I cannot accept". The text is its message.
`if (dish.equals("Idli")) return 30;` | The known dishes return as before. Only an unknown dish reaches the `throw`.
`"Pizza: " + priceOf("Pizza")` | The call that will fail.
:::
:::

::: run ch4-e1-crash
:::

Read it from the top:

- `Idli: 30` printed. The first call worked.
- The next line says **what** went wrong (`IllegalArgumentException`) and **why** (`No such dish: Pizza`).
- The lines starting `at` are the **stack trace**: the methods that were running when it was thrown, most recent call first. `priceOf` (line 7, the `throw`) was called by `main` (line 12).
- `Vada: 25` never printed. The throw stopped `main` too, because nobody caught it.

**Step 2: catching it.** `try` marks code that might throw. `catch` says what to do if it does:

::: piece Piece 20: try and catch
::: code code/ch4/e1/Caught.java title=Caught.java from=code/ch4/e1/Crash.java
:::

::: steps
`try { … }` | "Try to run this." If nothing is thrown, the `catch` is skipped.
`catch (IllegalArgumentException e)` | "If an exception of this kind comes out of the `try` part, jump here, with the exception in `e`." Other kinds are not caught.
`e.getMessage()` | The text we gave the exception: `No such dish: Pizza`.
the `for` loop goes on | After the `catch` block the program carries on normally.
:::
:::

::: run ch4-e1-caught
:::

Same program, one change, and now only the Pizza line is skipped, instead of the whole program stopping, and `Vada: 25` prints.

**Step 3: `throws`, which chapter 1 promised.** Throw a plain `Exception` instead, and Java refuses to compile:

::: code code/ch4/e1/NoThrows.java title=NoThrows.java
:::

::: run ch4-e1-nothrows
:::

**A small idea first: kinds of kinds.** Every dog is an animal. In Java we can write `class Animal { }` and
`class Dog extends Animal { }`: `extends` means "is a kind of". Whatever an `Animal` can do, a `Dog` can do too,
and a `Dog` fits wherever an `Animal` is asked for. We say `Dog` is *below* `Animal` (Java calls this
*inheritance*). Exceptions form exactly such a family tree:

```
Exception
└── RuntimeException
    └── IllegalArgumentException
```
 Exceptions are arranged the same way:
Reading it downwards: `IllegalArgumentException` is a kind of `RuntimeException`, which is a kind of `Exception`. A `catch`
for a kind also catches every kind below it, so `catch (Exception e)` catches nearly everything. That is all of this
idea that the chapter needs.

Java sorts exceptions into two groups. `IllegalArgumentException` is **unchecked**, like every kind below
`RuntimeException`: you may throw it from anywhere.
`Exception` itself is **checked**: the compiler makes every method that can throw it either catch it or *announce* it
with `throws` (write `throws Exception` after the method's brackets). The rule of thumb: a kind below
`RuntimeException` needs no `throws`; any other `Exception` does:

::: code code/ch4/e1/Declared.java title=Declared.java from=code/ch4/e1/NoThrows.java
:::

::: run ch4-e1-declared
:::

`throws Exception` in a method's header says "I may throw this, and I do not handle it: whoever calls me must".
In chapter 1, `main` made network calls that can throw checked exceptions. No method of ours calls `main`: Java itself
does. So `main` passed the problem on to Java with `throws Exception`. An exception that leaves `main` goes to Java,
which stops the program and prints the exception.

**Step 4: in Lunchbox, with nobody catching.** `NormalPrices` now throws for an unknown dish:

::: code code/ch4/s2-uncaught/src/main/java/com/example/lunchbox/NormalPrices.java title=NormalPrices.java from=code/ch3/s1/src/main/java/com/example/lunchbox/NormalPrices.java
:::

::: run ch4-s2-uncaught-run show=steps
:::

::: run ch4-s2-uncaught-run show=server from="Request processing failed" cut=7
:::

The phone gets **500 Internal Server Error** and no reason. The server's log has the reason: the same exception,
and in the stack trace, the line of our own code that was running. Nobody in our code caught it, so it climbed out of
the controller, up into Spring and Tomcat (the web server inside our app, 2.3), and they answered 500.

**Step 5: catch it where we know what to say.** The controller knows it is answering a request, so it knows what
to do: answer 400. And now the good order can answer 201:

::: piece Piece 21: 201 for a good order, 400 for a bad one
::: code code/ch4/s2/src/main/java/com/example/lunchbox/OrderController.java title=OrderController.java from=code/ch4/s1/src/main/java/com/example/lunchbox/OrderController.java
:::
::: code code/ch4/s2/src/main/java/com/example/lunchbox/ErrorReply.java title=ErrorReply.java
:::
::: code code/ch4/s2/src/main/java/com/example/lunchbox/Receipt.java title=Receipt.java from=code/ch4/s1/src/main/java/com/example/lunchbox/Receipt.java
:::
::: code code/ch4/s2/src/main/java/com/example/lunchbox/OrderService.java title=OrderService.java from=code/ch4/s1/src/main/java/com/example/lunchbox/OrderService.java
:::

::: steps
`ResponseEntity<?>` | A response we build ourselves: status, headers and body in one object. Write it exactly like this for now. The `<?>` lets the body be either record: a `Receipt` when it works, an `ErrorReply` when it does not. The angle brackets are explained in chapter 5.
`try { … } catch (IllegalArgumentException e)` | Everything that can fail (pricing) is inside the `try`.
`ResponseEntity.created(where).body(receipt)` | Status **201 Created**, a `Location` header with the new order's address (`where`, built just above, is the address `/orders/` plus the new order's number), and the receipt as the body.
`ResponseEntity.badRequest().body(new ErrorReply(e.getMessage()))` | Status **400 Bad Request**, with our own message as the body.
`lastNumber.incrementAndGet()` | Order numbers 101, 102, …: one more than the last. An `AtomicInteger` is a counter that stays correct when many requests add to it at the same moment. (Why a plain `int` is not enough: see "Why it is what it is" below.)
:::
:::

::: run ch4-s2-run show=steps step=1
:::

::: run ch4-s2-run show=steps step=2
:::

Read the first reply: status **201**, a `Location: /orders/{= grab("ch4-s2-run", r"Location: /orders/(\d+)", 0) =}` header, and the receipt with its
new `id`. Read the second: **400**, with a message a person can read. Both are decided by *us*, in code we can read.

Now follow the `Location`:

::: run ch4-s2-run show=steps step=4
:::

A **404**. The header promises an address, but nothing is stored yet, so there is nothing to find there. Chapter 6
stores orders; then the address will answer. Until then the header is honest about where the order *will* live,
and nothing more.

::: analogy
A cook finds that the dish is not on the menu. She shouts "No such dish!" (the **throw**) and stops cooking. The
shout is passed up the line: assistant, then head cook. The head cook (the **catch**) goes to the customer and says,
politely, "Sorry, no Pizza" (the 400).
**Where it stops being true:** a shout is heard by everyone, but an exception goes only to the *nearest* `catch`
above that matches its kind, and the cooks it passes on the way stop what they were doing and never finish.
:::
:::

::: names
::: define exception
term: Exception
plain: An object that means "something went wrong". `throw` sends it up the chain of method calls. Its stack trace lists the methods that were running when it was thrown.
textbook: An exception is an object, a subclass of `Throwable`, that signals an abnormal condition. When it is thrown, normal execution of the current method stops and the runtime looks for a matching `catch` in the calling methods. Checked exceptions must be caught or declared with `throws`; unchecked ones (`RuntimeException` and its subclasses) need not be.
letters: *Stack trace*: the list of method calls that were running when the exception was thrown.
read: "throw an exception"; `throws` in a header: "this method throws…".
confused: `throw` (an action, in a method body) is not `throws` (a promise, in a method header). And an exception is not an *error* in the sense of a mistake in the code: it is a signal.
:::

::: define try-catch
term: try / catch
plain: `try` wraps code that may throw. `catch (Kind e)` is the code that runs if an exception of that kind comes out of it.
textbook: A try statement executes a block; if an exception is thrown in it, control passes to the first catch clause whose parameter type matches the exception's type, and execution continues after the try statement. An exception that matches no clause is passed on to the caller.
confused: A `catch` for one kind does not catch other kinds. And an empty `catch` does not "fix" anything: it only hides the problem.
:::

::: define response-entity
term: ResponseEntity
plain: A response you build yourself: the status code, the headers and the body in one object. Return it from a handler method when the status must be your choice.
textbook: `ResponseEntity` represents the whole HTTP response: status code, headers and body. Returning it from a handler method gives the method full control over all three, where a plain return value normally means status 200 with that value as the body (an annotation such as `@ResponseStatus` can change that).
read: "response entity".
confused: Not an alternative to records: the body *inside* a `ResponseEntity` is still an ordinary object (a record), which Spring turns into JSON.
:::
:::

::: watch
::: frames
**1. The calls.** `place` calls `total`, which calls `priceOf("Pizza")`. Each call waits for the next to give an answer back. These waiting calls are the **call stack**: `place`, `total`, `priceOf`.
---
**2. The throw.** `priceOf` reaches `throw new IllegalArgumentException(…)`. It does not return. Any line after the `throw` never runs.
---
**3. Up one.** `total` has no `catch` for it, so `total` stops too. Its half-added `sum` is thrown away.
---
**4. The catch.** `place` has `try { … } catch (IllegalArgumentException e)`. Java jumps into the `catch` block, with the exception in `e`.
---
**5. Normal again.** The `catch` block builds `ResponseEntity.badRequest().body(…)` and returns it. As far as Spring knows, nothing went wrong: it sends the 400 like any other reply.
:::
:::

::: why
**Why an exception, and not a special return value such as -1?** `priceOf` returns an `int`, and every `int` could be
a price. Whatever number we chose to mean "no such dish" would need an `if` in *every* caller, and one forgotten `if`
is silent: the -1 would be added into a total as if it were a price, and the total would be wrong with no
warning. (In 4.1 the quantity -3 did the same kind of harm: a total of -90, and nobody complained.) An exception cannot be
ignored by forgetting: if nobody catches it, the program stops, loudly.

**Why does it climb, instead of being dealt with where it happens?** The method that finds the problem rarely knows
what to do about it. `priceOf` does not know whether it is serving a web request, a test or a printed report. The
controller knows it is serving a request, so only the controller knows that the right answer is "400 and a message".
The exception carries the problem up to whoever knows.

**Why 400 here, but 500 for the crash in 4.1?** The first digit says whose fault it is. **4xx**: the request is wrong;
change it and try again. **5xx**: our code failed; nothing the sender can change will help. Phone apps and monitoring
treat them differently: a typo in a dish name is not an emergency, a crash is. "No such dish" is the sender's
mistake, so it is a 4xx.

**Why 201 and not 200, and what is `Location` for?** 200 means "worked". 201 means "worked, and *something new was
made*"; in Lunchbox that is a new order number. The HTTP standard says that the new thing is identified by the
`Location` header, or, when there is none, by the address of the request. (The standard is RFC 9110, section 15.3.2,
read on 10 December 2026. An RFC is one of the numbered documents that define internet standards.) So a good `POST`
that creates something sends 201 and says where to find it.

**Why `AtomicInteger` and not a plain `int`?** The bean is shared, and Tomcat runs each request on its own worker, a
thread (2.4, "Which thread runs your method?"). So two requests can ask for the next number at the same instant. Say
the counter is at 101. A plain `int` takes three small steps: read the number, add 1, write it back. Now two students
order at the same instant:

1. Both threads read the counter, and both see 101.
2. Both add 1, and both get 102.
3. Both write 102 back, and both students are given order number 102.

An `AtomicInteger` does the read, the add and the write as one step that cannot be cut in half, so the second student
gets 103. In chapter 3 you learned never to keep *per-request* data in a bean; a counter is shared data on purpose, so
it must be safe to share. Chapter 13 teaches threads properly, and chapter 6 replaces this counter with numbers from a
database.
:::

::: worked kind=status-pick title="Which status for which problem?"
**Question.** Pick the status code. (a) A good order is placed and gets number 102. (b) The JSON text is cut off.
(c) The order asks for a Pizza. (d) Our own code throws a `NullPointerException`.

::: steps
Ask 1: did the request work, and did it create something? | If yes: **201**.
Ask 2: if not, who must change something? The sender's request is wrong: **4xx**. Our code is wrong: **5xx**. | The first digit is the fault.
(a) Worked, and a new order number was given out → **201**. | `ResponseEntity.created(…)`.
(b) The sender's text cannot be read → **400**. | Spring answers this itself (4.1).
(c) The request names a dish that does not exist → the sender's mistake → **400**. | Our `catch` builds it.
(d) Our code crashed; the sender did nothing wrong → **500**. | Nothing in the request would fix it.
**Final:** (a) 201, (b) 400, (c) 400, (d) 500. |
:::
:::

::: worked kind=unwind title="Which lines print?"
**Question.** Predict the output of `Unwind.java`: `a()` calls `b()`, `b()` calls `c()`, and `c()` throws an
`IllegalStateException`. Only `a()` has a `try`/`catch`, and it catches `IllegalStateException`.

::: code code/ch4/e1/Unwind.java title=Unwind.java
:::

::: steps
`main` calls `a()`. `a` prints `a: before calling b`. | First line. Nothing has failed.
`a` enters the `try` and calls `b()`. `b` prints `b: before calling c`. | Second line.
`b` calls `c()`. `c` prints `c: before the throw`, then throws. | Third line. `c` stops here.
`b` has no `catch`, so `b` stops too. `b: after calling c` never prints. | The exception passes through `b`.
`a` is inside a `try` with a `catch` for this kind, so Java jumps into the `catch`. It prints `a: caught c failed`. | Fourth line. The kind matches (`IllegalStateException`).
The line `a: b returned` is skipped: the `try` was left in the middle. | It is inside the `try`, after the call that threw.
After the `catch` block `a` carries on and prints `a: done`. | Fifth line.
**Final:** five lines: before calling b, before calling c, before the throw, caught c failed, done. |
:::
:::

::: run ch4-e1-unwind
:::

::: turn
::: q type=choice kind=status-pick
q: A student sends a perfectly good order, but the kitchen computer that stores orders is switched off, so Lunchbox cannot save the order. Which kind of status should the phone get?
choice: 2xx, because the request itself was fine
choice: 4xx, because the phone asked for something that is not available
choice: 5xx, because the failure is on Lunchbox's side
answer: 3
hint: Could the student change anything in the order to make it work?
hint: The first digit says whose fault it is: 4 is the sender's, 5 is the server's.
solution: The order was fine and the failure is ours, so it is a **5xx**. A 4xx would tell the phone to change its request, and nothing it changed would help.
:::

::: q type=number kind=unwind
q: Take `Unwind.java` and delete the `try`/`catch` from `a()`, so that `a()` just prints `a: before calling b`, calls `b()`, prints `a: b returned`, and prints `a: done`. Everything else is unchanged. How many `println` lines print before the error message?
answer: 3
hint: Follow the call stack down: which methods print something before the throw?
hint: The throw is in `c()`. Nobody catches it, so no line after it, in any method, ever runs.
solution: `a: before calling b`, `b: before calling c` and `c: before the throw`: **3** lines. Then the exception climbs out of `c`, `b`, `a` and `main` and the program stops.
:::

::: q type=choice kind=unwind
q: The phone leaves out `lines`, so `request.lines()` is `null`, and `OrderService.total` throws a `NullPointerException`. The controller only catches `IllegalArgumentException`. What does the phone get?
choice: 400, with a message
choice: 500, with no reason
choice: 201, because the order was received
answer: 2
hint: Does `catch (IllegalArgumentException e)` catch a `NullPointerException`?
hint: What happens to an exception that nobody catches (Step 4)?
solution: `catch` takes only its own kind, so the `NullPointerException` climbs out of the controller. Nobody catches it, and Spring answers **500**. (The real run is just below.)
:::
:::

::: change
**Take away the `catch`.** In `Unwind.java`, `a()` loses its `try`/`catch`. The same program:

::: run ch4-e1-unwind-nocatch
:::

Three lines print, then the stack trace. The `catch` was the only thing that let `a()` carry on after the throw, and
the trace shows the whole chain it climbed: `c`, `b`, `a`, `main`.
:::

::: wrong
::: trap
**A `catch` for the wrong kind.** Our controller catches `IllegalArgumentException`. The phone leaves out `lines`,
which is a different failure, a `NullPointerException`, so the `catch` does not take it:

::: run ch4-s2-run show=steps step=3
:::

::: run ch4-s2-run show=server from="Request processing failed" cut=6
:::

A 500 again, and the stack trace shows our own line. A `catch` stops exactly the kinds it names: this is a feature
(you do not want to hide bugs), and 4.3 fixes this case properly.
:::

::: trap
**Sending every exception's message to the phone.** It is tempting to write `catch (Exception e)`, which catches almost every kind of exception, and answer
`e.getMessage()`. For our own `IllegalArgumentException` that is fine: we wrote the text for readers. For a
`NullPointerException` the message is `{= grab("ch4-s2-run", r"NullPointerException: (Cannot read[^\n]*?is null)") =}`. That is Java talking to developers; it
tells a stranger how our code is built. Catch the kinds you wrote the messages for, and let the rest be 500s.
:::

::: trap
**An empty `catch`.** `catch (Exception e) { }` compiles, and "fixes" every crash by hiding it: nothing in the log,
no status for the phone to understand, and the next line runs on with half-done work. A `catch` must *do* something:
answer, write it to the log, or throw it again.
:::
:::

::: real
Open the stack trace of the 500 in your own Lunchbox (send the order without `lines`). Find the first line that
starts `at com.example.lunchbox`: that is the line of *your* code that failed. Open the file at that line. Now do the
same for a Pizza order against the first version, the one without the `try`/`catch`. The first `at`
line leads straight to the `throw`.
:::

::: hood Checked and unchecked, and what a throw costs
Every exception descends from `Throwable`. Two branches matter. `Error` is for the machine failing (out of memory):
do not catch it. `Exception` is for the program's own failures; inside it, `RuntimeException` and everything below it
is **unchecked**, and everything else is **checked**. Java forces `throws` only on the checked ones because checked
exceptions are meant for failures a caller can reasonably recover from (a file is missing); failures that mean a bug
(a `null`, a bad argument) could occur on almost any line, and forcing a declaration for each would drown the code.

Creating an exception *records the whole call stack*, which is slower than creating an ordinary object. That is why
exceptions are for exceptional cases, not for everyday decisions such as "is this dish on the menu?".

What Spring does when nothing catches: the `DispatcherServlet` that routes requests (2.4) asks a row
of small helpers, each of which turns certain kinds of exceptions into replies. They know a few kinds (a bad body gives 400, a content type it cannot read gives 415). None knows ours, so the
exception goes on to Tomcat, which asks Spring Boot's built-in error handler, and that writes the little JSON with
`timestamp`, `status`, `error` and `path` that you saw. Chapter 6 adds one more fact: a database transaction is
undone when an unchecked exception climbs out of it.
:::

::: keep
- An **exception** is thrown by `throw`, climbs the call stack and stops every method it passes, until a matching **`catch`** takes it. A `catch` takes only its own kind.
- `throws` in a header announces a *checked* exception the method does not handle. `IllegalArgumentException` and its kin are unchecked: no `throws` needed.
- Return a **`ResponseEntity`** to choose the status: `created(uri)` for 201 with a `Location`, `badRequest()` for 400. **4xx**: the sender's fault; **5xx**: ours.

::: cards
What does `throw` do? || Creates and sends an exception up the call stack. The current method stops at that line.
What does `catch (IllegalArgumentException e)` catch? || Exceptions of that kind, and of every kind that `extends` it (the kinds below it). Other kinds pass through.
What is a stack trace? || The list of method calls that were running when the exception was thrown, most recent call first, with file and line.
What does `throws Exception` in a method header mean? || "I may throw this checked exception and I do not handle it; my caller must."
Which status for a successful `POST` that creates something? || 201 Created, with a `Location` header giving its address.
What does the first digit of a status say? || 2: worked. 4: the sender's request is wrong. 5: the server's failure.
:::
:::

## 4.3 Rules at the door, errors in one place
{id=rules teaches=validation,controller-advice,problem-detail needs=exception,try-catch,response-entity,request-body,record time=40}

::: already
Can you put rules on a record, switch them on with `@Valid`, and answer every failure from one
`@RestControllerAdvice` with a `ProblemDetail`? Then [skip to the lab](#ch4-lab).
:::

::: question
Gate 2, the rules, does not exist yet. So a quantity of -3 gives a total of -90 and a 201. A missing `lines` gives a
500 and a stack trace.

The replies of gate 3 are a mess too. Lunchbox now has two layouts for an error. One is Spring's own:
`{"timestamp":…,"status":…,"error":…,"path":…}`. The other is ours: `{"error":…}`. Every new controller with its own
`try`/`catch` would invent a third layout.

How do we refuse bad data *before* our code runs, giving every reason at once, and how do we give every error the
same layout from one place?
:::

::: breath
Write the rules on the record (`@NotBlank`, `@Min(1)`) and put `@Valid` on the parameter: Spring checks every rule
before your method runs, and throws an exception if any rule is broken. Then put all error replies in one
`@RestControllerAdvice` class of ours, `ApiErrors`: it answers that exception with a 400 that lists every broken rule,
in a standard shape called a problem detail.
:::

::: build
**Step 1: write the rules next to the data.** One new `<dependency>` block in `pom.xml` brings the checking library
(a *starter*, as in 2.3):

::: src xml title="pom.xml: one new dependency"
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-validation</artifactId>
</dependency>
:::

::: piece Piece 22: rules on the records
::: code code/ch4/s3/src/main/java/com/example/lunchbox/OrderLine.java title=OrderLine.java from=code/ch4/s1/src/main/java/com/example/lunchbox/OrderLine.java
:::
::: code code/ch4/s3/src/main/java/com/example/lunchbox/OrderRequest.java title=OrderRequest.java from=code/ch4/s1/src/main/java/com/example/lunchbox/OrderRequest.java
:::
::: code code/ch4/s3/src/main/java/com/example/lunchbox/OrderController.java title=OrderController.java from=code/ch4/s2/src/main/java/com/example/lunchbox/OrderController.java
:::

::: steps
`@NotBlank String student` | A rule (a **constraint**): not `null`, not empty and not only spaces.
`@NotEmpty @Valid OrderLine[] lines` | `@NotEmpty`: not `null`, and at least one line. `@Valid`: "and check the rules inside each line too".
`@Min(1) @Max(10) int quantity` | At least 1 plate, at most 10. Fewer than 1 plate makes no sense (we saw a total of -90). The 10 is the canteen's rule, not Java's.
`@Valid @RequestBody OrderRequest request` | Switch the checking on for this parameter. It runs after Jackson built the record and before our method.
no `try`, no `catch` | The controller is short again: it only handles an order that is already known to be good.
:::
:::

**Step 2: one place for errors.** "No such dish" gets its own exception kind, so that a handler can be written for
*that* problem and no other:

::: piece Piece 23: one class that speaks for every controller
::: code code/ch4/s3/src/main/java/com/example/lunchbox/UnknownDishException.java title=UnknownDishException.java
:::
::: code code/ch4/s3/src/main/java/com/example/lunchbox/ApiErrors.java title=ApiErrors.java
:::

::: steps
`class UnknownDishException extends RuntimeException` | `extends` means "is a kind of" (see "kinds of kinds" in 4.2). Ours is a kind of `RuntimeException`, so it is unchecked, and Java and Spring treat it as an exception.
`super("No such dish: " + dish)` | Our class is a kind of `RuntimeException`, and `super(…)` passes the message up to `RuntimeException`'s own constructor, just as `new` passes values to a constructor. That is how `getMessage()` later returns it.
`@RestControllerAdvice` | "The methods of this class speak for every controller."
`@ExceptionHandler(UnknownDishException.class)` | "Call this method when that kind of exception comes out of any controller." Its return value is the reply.
`ProblemDetail.forStatusAndDetail(HttpStatus.BAD_REQUEST, …)` | A problem detail with status 400 and a `detail` sentence.
`problem.setTitle(…)` and `problem.setProperty("broken", broken)` | A short `title`, and our own extra member, the list of broken rules.
`for (FieldError error : e.getFieldErrors())` | `e` is the exception Spring throws when `@Valid` finds broken rules (its kind is `MethodArgumentNotValidException`). It holds one `FieldError` (one broken rule on one field) per problem; we turn each into one line of text in our `broken` list.
:::
:::

Now the same orders as before, against the new Lunchbox:

::: run ch4-s3-run show=steps step=1
:::

::: run ch4-s3-run show=steps step=2
:::

::: run ch4-s3-run show=steps step=3
:::

::: run ch4-s3-run show=steps step=4
:::

::: run ch4-s3-run show=steps step=5
:::

Read these. The good order is a **201**. The order with three problems gets **one** reply that lists all three, so the
phone can mark all three boxes at once. The missing `lines`, which was a 500 with a stack trace, is a **400** that says
`lines: must not be empty`. The Pizza and the bad JSON come out in the **same shape**, with
`Content-Type: application/problem+json`. And no controller code was written for any of it.

::: analogy
Think of the guard at the school entrance. The guard has a list (the rules) and checks every bag *before* anyone goes
in (the `@Valid`). A refusal slip is never written by the guard: it comes from one office with one form, the same for
every entrance (the advice).
**Where it stops being true:** a guard can only check what is on the list. "Does this dish exist?" is not on it, because
only the menu knows that. It stays in the service, which throws `UnknownDishException` for the advice to answer.
:::
:::

::: names
::: define validation
term: Validation
plain: Checking that data obeys the rules (not blank, at least 1, at most 10) before using it. In Spring each rule is an annotation, a constraint, written on a field, and `@Valid` switches the checking on.
textbook: Bean Validation (Jakarta Validation) lets constraints be declared as annotations on the properties or record components of an object. When a `@Valid` handler argument is bound, Spring runs the validator; if any constraint is violated, it throws `MethodArgumentNotValidException` before the handler method runs.
letters: *Constraint*: one rule, written as an annotation, such as `@NotBlank`.
confused: Validation checks the *shape* of the data (ranges, blanks). Whether a dish exists is a question for the menu, so it is business logic and stays in the service.
:::

::: define controller-advice
term: Controller advice (`@RestControllerAdvice`)
plain: A class whose methods handle exceptions for *all* controllers. Each `@ExceptionHandler` method names the kind of exception it handles and returns the reply.
textbook: `@RestControllerAdvice` marks a class whose `@ExceptionHandler` methods apply across all controllers and write their return values to the response body. When an exception is thrown, Spring picks the handler method whose declared exception type best matches it.
read: "rest controller advice".
confused: Not a filter (chapter 8): an advice acts only *after* something has thrown. And it is not a `catch` in your code: Spring calls it for you.
:::

::: define problem-detail
term: Problem detail
plain: A standard shape for an error reply: JSON with `title`, `status`, `detail` and more, sent with the type `application/problem+json`.
textbook: "Problem Details for HTTP APIs" (RFC 9457, July 2023) defines a JSON object with the members `type`, `title`, `status`, `detail` and `instance`, plus any extension members, served as `application/problem+json`. Spring represents it as the class `ProblemDetail`.
letters: *RFC*: "request for comments", the numbered documents that define internet standards.
confused: A `ProblemDetail` is not an exception: it is the body you build *from* one.
:::
:::

::: watch
New lanes: **Validator** is the checking code that `spring-boot-starter-validation` brings. `ApiErrors` is our own class
from Piece 23. `Router` is the same as in 4.1.

::: seq title="An order with a broken rule"
lanes: curl | Router | Validator | OrderController | ApiErrors
curl -> Router: POST /orders, one line has quantity 0 // An order that is readable JSON but breaks a rule.
@ Router: Jackson builds the OrderRequest // Gate 1 passes.
Router -> Validator: check the OrderRequest // `@Valid` is on the parameter, so the rules run now.
Validator -> Router: broken: lines[0].quantity // `@Min(1)` fails for 0.
Router -> ApiErrors: MethodArgumentNotValidException // Thrown by Spring, not by our code.
@ OrderController: never called // Gate 2 stopped the order before our method.
ApiErrors -> Router: ProblemDetail, 400, with the list // The one place that writes error replies.
Router -> curl: 400 + application/problem+json // Same shape as every other error.
:::
:::

::: why
**Why check at the door, and not inside the service?** The controller is where outside data comes in. Check it there
and every later method can assume the data is good; check it later and every method has to ask again. The rules also sit
*on the data they describe*, as labels (2.2), so they cannot drift away from it.

**Why list every broken rule at once?** The phone app can colour all the wrong boxes in one go. Reporting only the first
means one round trip per mistake. Our run listed three.

**Where do the numbers come from?** `@Min(1)`: zero plates or fewer never makes sense (we saw -90). `@Max(10)`: a made-up
canteen rule, because the cooks pack at most ten of a dish per line. Java does not know it; a person decided. Chapter 7
shows how to move numbers like this out of the code.

**Why must we write `@Valid` ourselves?** Checking costs time, and many parameters are not user data at all, so Spring
checks only what you mark. The price: if you forget it, nothing is checked and nothing warns you (see "Change one thing").

**Why one advice class and not a `try`/`catch` in every controller?** Ten controllers would mean ten copies of the same
`catch`, and ten places to change when the shape changes. In one class there is one shape, written once.

**Why a problem detail?** A client written to read errors from one API can read them from every API that follows the
standard, and the `application/problem+json` type tells it so. `title` is a short name for the kind of problem, `detail`
explains *this* occurrence, and `status` repeats the code, because sometimes a program keeps only the body, for example in a log.

**Why a fixed sentence for unreadable JSON?** The log in 4.1 shows what Jackson says: *Unexpected end-of-input: expected
close marker for Array*. That is for developers and it names internals. We log it, and send the phone a sentence we wrote.

**Why our own `UnknownDishException`?** A handler matches by kind. If we threw `IllegalArgumentException` and wrote a
handler for it, then *any* library that throws `IllegalArgumentException` anywhere would be answered as "Unknown
dish". A kind of our own means exactly one problem.

**Why 400 for both?** Both are the sender's request being wrong. Some APIs use **422** for "readable, but the values
break the rules". Both are 4xx, and so is the lesson; we keep one code to keep one rule.
:::

::: worked kind=broken-rules title="Count the broken rules"
**Question.** Using the rules of Piece 22, how many rules does this order break, and which?
`{"student":" ","lines":[{"dish":"Vada","quantity":12},{"dish":"","quantity":2}]}`

::: steps
The rules: `student` `@NotBlank`; `lines` `@NotEmpty`; each line's `dish` `@NotBlank`, `quantity` `@Min(1)` and `@Max(10)`. | Write the rules first, then check each value against them.
`student` is one space. A space only is blank → breaks `@NotBlank`. **(1)** | `@NotBlank` also rejects spaces.
`lines` has two entries → `@NotEmpty` holds. | At least one line.
Line 0: `dish` "Vada" is fine. `quantity` 12 is more than 10 → breaks `@Max(10)`. **(2)** | At most 10.
Line 1: `dish` is empty → breaks `@NotBlank`. **(3)** `quantity` 2 is between 1 and 10 → fine. | Empty is blank.
**Final:** 3 rules are broken: `student`, `lines[0].quantity` and `lines[1].dish`. |
:::
:::

The real run confirms the count:

::: run ch4-s3-run show=steps step=6
:::

(Look at the order of this `broken` list: `lines[1].dish` is first, and `student`, the first field in the JSON, is
second. In the reply to the order with three problems, above, the list happened to follow the JSON. The **order of the list is not promised**: the checker reports the rules in no fixed
order, so do not write code that depends on it.)

::: turn
::: q type=number kind=broken-rules
q: The rules are `@NotBlank` on `student`; `@NotEmpty` on `lines`; `@NotBlank` on each `dish`; `@Min(1)` and `@Max(10)` on each `quantity`. An order is `{"student":"Ravi","lines":[{"dish":"Dosa","quantity":0},{"dish":"Vada","quantity":10},{"dish":"Idli","quantity":11}]}`. How many rules does it break?
answer: 2
mistake: 3 => Check the middle line again. `@Max(10)` means *at most* 10, so a quantity of exactly 10 is allowed.
mistake: 1 => Look at all three lines. One quantity is below the minimum and one is above the maximum.
hint: Go line by line and test `dish`, then `quantity`, against the rules.
hint: Quantity 0 breaks `@Min(1)`. Is 10 allowed? Is 11?
solution: Line 0: quantity 0 breaks `@Min(1)`. Line 1: dish and quantity 10 are fine (at most 10 is allowed). Line 2: quantity 11 breaks `@Max(10)`. `student` is fine and `lines` is not empty. That is **2** broken rules.
:::

::: q type=choice kind=broken-rules
q: The phone sends `{"lines":[{"dish":"Idli","quantity":1}]}`: there is no `student` key. With the rules above, what does the phone get?
choice: 201, because a missing key is just ignored
choice: 400, because a missing `student` is `null`, and `@NotBlank` rejects `null`
choice: 500, because the code reads `request.student()` and it is `null`
answer: 2
hint: Does `@NotBlank` accept `null`? What did the run do with the missing `lines`?
hint: The check runs before the controller method does.
solution: A missing text becomes `null`, and `@NotBlank` rejects `null` as well as blanks. The check runs before the method, so the reply is a **400** problem detail, not a crash. (The run with the missing `lines` shows the same thing.)
:::
:::

::: change
**Forget `@Valid`.** Keep every rule on the records, but delete `@Valid` from the controller parameter. Send an order
with -3 Idli:

::: run ch4-s3-novalid-run show=steps
:::

**{= grab("ch4-s3-novalid-run", r"total.:(-?\d+)", 0) =}** again, as in 4.1. The rules are still written on the record, and nothing runs them.
:::

::: wrong
::: trap
**A warning about `@Valid` on an array.** The server log of the real run above carries this warning. (`HV000271` is only its code: HV stands for Hibernate
Validator, the checking library that the starter brings.)

::: run ch4-s3-run show=server from="HV000271" cut=2
:::

The rules worked (the run listed `lines[0].quantity`); the warning is about a newer way of writing the same rule.
Ignore it for now: chapter 5 switches from arrays to lists, and the warning goes away then.
:::

::: trap
**Rules that stay silent on `null`.** `@NotBlank`, `@NotEmpty` and `@NotNull` reject `null`. Most other rules,
`@Min`, `@Max`, `@Size`, treat `null` as valid: "no value" is not "a wrong value". To refuse a missing value *and*
check its size, use both, as in `@NotNull @Size(max = 30)`. (Our `quantity` is an `int` and can never be `null`.)
:::

::: trap
**Putting the whole exception text in `detail`.** `e.getMessage()` is safe for `UnknownDishException`, because we wrote
it for readers. For exceptions you did not write, send a sentence of your own (as `unreadable` does) and log the
rest.
:::
:::

::: real
Add a rule of your own. In `OrderRequest`, change `@NotBlank String student` to `@NotBlank @Size(max = 30) String student`
(and `import jakarta.validation.constraints.Size;`). Send an order with a 31-letter name and read the new line in
`broken`. Then change the message with `@Size(max = 30, message = "Please use a shorter name")` and send it again.
:::

::: hood Where the checking runs, and who answers
The starter brings **Hibernate Validator**, the reference implementation of the Jakarta Validation standard, and the
standard's annotations (`jakarta.validation.constraints.*`). When Spring prepares the `@RequestBody` argument it first
asks Jackson to build it, then, because of `@Valid`, calls the validator. Violations become a
`MethodArgumentNotValidException`, thrown *before* the handler method is called. That is why the controller is never
reached for an invalid order.

Spring then asks the row of helpers from the "Under the hood" of 4.2 (the ones that turn exceptions into replies), in order. The first one looks for an `@ExceptionHandler` in the controller
and in every `@RestControllerAdvice`, and picks the method whose exception type is the closest match. Only if none
fits does the next helper try its built-in answers, such as the 400 for unreadable JSON that you saw in 4.1 (the
log line there says `DefaultHandlerExceptionResolver`). Our advice has a handler for that kind too, so *it* answers
now, which is why the last run in this section is a problem detail, not Spring's old shape.
:::

::: keep
- Write rules as constraints on the record (`@NotBlank`, `@NotEmpty`, `@Min`, `@Max`) and switch them on with **`@Valid`** on the parameter. Spring then checks them and throws before your method runs; `ApiErrors` answers 400 and builds the list of every broken rule.
- Put every error reply in one **`@RestControllerAdvice`**: one `@ExceptionHandler` method per kind of exception, each returning a **`ProblemDetail`** (`application/problem+json`).
- Validation checks the *shape* of data. Facts only the program knows (does the dish exist?) are exceptions from the service.

::: cards
What does `@Valid` on a `@RequestBody` parameter do? || Runs the record's constraints after Jackson built it and before the method runs; a broken rule makes Spring throw, and our advice answers 400.
What does `@RestControllerAdvice` do? || Makes the class's `@ExceptionHandler` methods answer exceptions from every controller.
Name the members of a problem detail. || `type`, `title`, `status`, `detail`, `instance`, plus extra members (ours: `broken`).
What media type does a problem detail use? || `application/problem+json`.
Does `@Min(1)` reject `null`? || No: `@Min`, `@Max` and `@Size` accept `null`; use `@NotNull` (or `@NotBlank`, `@NotEmpty`) to forbid it.
Why is a custom exception class better than throwing `IllegalArgumentException` for this? || A handler matches by kind. Other code throws `IllegalArgumentException` too; a kind of our own means exactly one problem.
:::
:::

## Lab: cap the order
{id=ch4-lab kind=end}

::: lab How large may one order be?
**Goal.** Add a rule that an order has at most 5 lines, prove it, and work out the biggest total the rules now allow.

**Safety.** Only your own project. Keep the working version (copy the folder or commit it).

**1. The rule.** One more constraint on `lines`: `@Size(max = 5)`, with its `import`:

::: code code/ch4/s3-lab/src/main/java/com/example/lunchbox/OrderRequest.java title=OrderRequest.java from=code/ch4/s3/src/main/java/com/example/lunchbox/OrderRequest.java
:::

**2. Prove it.** Five lines of 10 Dosa pass. Six lines are refused:

::: run ch4-s3-lab-run show=steps
:::

**3. Work out the limit.** At most 5 lines, at most 10 plates per line, and the dearest dish is the Dosa at ₹40, so the
biggest legal total is 5 × 10 × 40 = **{= 5*10*40 =}**. The first reply above says
`{= grab("ch4-s3-lab-run", r"total.:(\d+)", 0) =}`: the maximum is really reached.

Now suppose the canteen wants every total under ₹1,500. At ₹40 a Dosa, only {= floor(1500/40) =} plates fit. But our rules
allow {= 5*10 =} plates. A limit on the *sum* of all lines belongs to no single field, so a constraint on one field cannot
express it. It would need a check of its own in the service.

**What you learned:** a rule on one field limits what *every* later number can be; the limit of a total is the product
of the limits it is built from.
:::

## Field study: how real APIs say "no"
{id=ch4-field kind=end}

::: field A real error reply, and the standard that wants to replace the zoo
**The case.** Ask a large public API for something that does not exist. This is a real reply from GitHub's public
API (an address with no matching resource; only the status, the content type and the body are kept):

::: run ch4-field-github
:::

*(Run on 10 December 2026.)* It is a 404 with a small JSON body of its own design: `message`, `documentation_url`,
`status`. Ours says `title`, `status`, `detail`. The ideas are the same (a short text, a code, a place to read more), but
the **names differ**, so a client that talks to both APIs needs error-reading code for each. That is the situation
RFC 9457 was written for. Its text (read on 10 December 2026) describes problem details as a way to carry
machine-readable error information in HTTP responses, so that new formats need not be invented for each API. It was
published in July 2023 and replaces the earlier RFC 7807.

**What our own reply gives away.** Look at the Pizza reply from 4.3 again: `title`, `status` and `detail` only. We left
out the path, the time, and any word about Java. A good error tells the sender what to *change*, and tells a stranger
nothing about how the server is built.

**How would I build this?** Questions, not answers:

1. A phone app talks to twenty services. If every one used problem details, what single piece of code could show *all*
   their errors? What could it not do?
2. Which fields of GitHub's reply map onto `title`, `status` and `detail`? What would you add so that the app can
   show the error in the user's own language?
3. Should `detail` ever contain a stack trace? Who would be glad of it, and who would be harmed?
:::

## Your piece of Lunchbox
{id=ch4-project kind=end}

::: project Lunchbox 0.4: orders in, errors out
**What you have now:** `POST /orders` reads an order as JSON, checks its rules, totals it, and answers **201** with a
`Location` header; every refusal is a **400** problem detail from one `ApiErrors` class.

**Finish it:**

1. Add a fourth dish, **Chai at ₹10**, to `NormalPrices` and to the list in `MenuService`. Check that `/menu` shows it
   and that an order for 3 Chai totals 30.
2. Make the unknown-dish message more helpful: `No such dish: Pizza. Try Idli, Dosa, Vada or Chai.`
3. Add an `@ExceptionHandler` for `HttpRequestMethodNotSupportedException` to `ApiErrors`, so that `GET /orders` answers
   with a 405 problem detail. **Predict first:** what happens to the `Allow` header that Spring sent in chapter 2? Check
   with `curl -i`.

**Done when:** `/menu` lists four dishes, a Chai order totals correctly, a Pizza order names the dishes that exist, and
`curl -i http://localhost:8080/orders` shows a 405 with `application/problem+json`.

**Still wrong:** orders are forgotten the moment the app stops, and the `Location` address answers 404 (chapter 6 stores
them); order numbers restart at 101 (chapter 6); anyone can order as anyone (chapter 9); the dishes, the prices and the
limit of 10 are typed into the code (chapter 7).
:::

## The whole picture
{id=ch4-whole kind=end}

::: whole
Lunchbox needed to take orders from phones and to say clearly when something was wrong. A client sends its order in
the body of a `POST` request, and the controller receives it through a parameter marked with **`@RequestBody`**
(the request body). Spring selects a reader according to the request's `Content-Type`: for `application/json` it is
Jackson, which builds the Java object the parameter asks for. Data like this is most simply written as a **record**: a
class that only carries data, whose compiler-written constructor, reading methods, `equals` and `toString` need no code of
our own. Turning the JSON into such an object, by matching each key to the component of the same name, is
**deserialization**, the reverse of the serialization that produces the reply.

An order can still go wrong in the code that handles it. A method that cannot do its job does not return a value; it
signals the failure with an **exception**, an object created by `throw`. The exception stops each method it passes
through, most recent call first, as its stack trace records, until a **`try`/`catch`** whose `catch` names a matching kind
takes it. A method that may throw a checked exception without handling it announces that with `throws`; unchecked
exceptions, such as `IllegalArgumentException`, need no announcement. In a web application the code that knows what to
do is the controller, which builds the reply itself as a **`ResponseEntity`**: `created(uri)` for 201 with a `Location`
header when something was made, `badRequest()` for 400 when the request is wrong. The first digit of the status says who
must change something: 4 for the sender, 5 for the server.

Handling every case by hand repeats itself and leaves gaps: a missing field still ended as a crash with a 500. The
remedy begins with **validation**: constraints such as `@NotBlank`, `@NotEmpty`, `@Min` and `@Max` are written as
annotations on the record's components, and `@Valid` on the parameter makes Spring check them after deserialization and
before the method runs, and throws an exception when a rule is broken. The second part is a **controller advice**:
a `@RestControllerAdvice` class whose `@ExceptionHandler` methods answer exceptions from every controller, each
returning a **problem detail**, the standard error shape of RFC 9457, with the members `title`, `status` and `detail`,
served as `application/problem+json`. The advice also builds the list of every broken rule. Business facts that only the program knows, such as whether a dish exists, stay
in the service as exceptions of their own kind, and the advice turns them into replies.

The result is Lunchbox 0.4: `POST /orders` with a good order answers 201, a `Location` and a receipt; the same request
with a Pizza, a quantity of -3, a missing field or broken JSON answers 400 in one shape, and no phone ever sees a stack
trace.
:::

## Reference
{id=ch4-ref kind=end}

::: reference Chapter 4, for looking up
**Annotations and types**

| Name | Put it on | Meaning |
|---|---|---|
| `@PostMapping("/orders")` | a handler method | Run for `POST /orders` |
| `@RequestBody` | a parameter | Fill it from the request body (Jackson reads the JSON) |
| `record R(A a, B b) { }` | a type | A data-only class: constructor, `a()`, `b()`, `equals`, `toString` |
| `ResponseEntity<T>` | a return type | A reply with a status, headers and a body of kind `T` |
| `@Valid` | a parameter, or a record component | Check the constraints (the nested ones, for a component) |
| `@RestControllerAdvice` | a class | Its `@ExceptionHandler` methods answer for every controller |
| `@ExceptionHandler(X.class)` | a method | Handle exceptions of kind `X`; the return value is the reply |

**Constraints** (`jakarta.validation.constraints`)

| Constraint | Passes when | `null`? |
|---|---|---|
| `@NotNull` | the value is not `null` | rejected |
| `@NotBlank` | text with at least one non-space character | rejected |
| `@NotEmpty` | not `null`, and not empty (text, array, list) | rejected |
| `@Min(n)`, `@Max(n)` | a number at least / at most `n` | accepted |
| `@Size(min, max)` | length or size within the limits | accepted |

**Java**: `throw new X("message");` · `try { … } catch (X e) { … }` · `void m() throws X` (checked only) ·
`e.getMessage()` · `class X extends RuntimeException { X(…) { super("…"); } }`

**`ResponseEntity`**: `ResponseEntity.created(URI.create("/orders/1")).body(r)` → 201 + `Location` ·
`ResponseEntity.badRequest().body(r)` → 400 · `ProblemDetail.forStatusAndDetail(HttpStatus.BAD_REQUEST, "text")`

**Status codes in this chapter**

| Code | Name | When |
|---|---|---|
| 200 | OK | worked, nothing new made |
| 201 | Created | worked, a new thing exists (`Location` says where) |
| 400 | Bad Request | the body is unreadable, breaks a rule, or names something that does not exist |
| 415 | Unsupported Media Type | no reader for the request's `Content-Type` |
| 500 | Internal Server Error | our code crashed |

**Failure messages**

| You see | Meaning | Fix |
|---|---|---|
| `JSON parse error: Unexpected end-of-input` | the body is not complete JSON | fix the request |
| Cannot map null into type int | a primitive component has no value in the JSON | send it, or fix its name |
| `Content-Type '…' is not supported` (415) | no reader for that type | send `application/json` |
| `NullPointerException` in the log, status 500 | a field was `null` and our code used it | validate it at the door |
| `HV000271` … @Valid on a container … | a warning code (HV: Hibernate Validator, the checking library): `@Valid` on an array or list is old style; it still works, but is discouraged | `List<@Valid X>` (chapter 5) |
:::

## Practice paper
{id=ch4-paper kind=end}

::: paper Chapter 4 · 30 marks · 45 minutes
**Q1. (5 marks)** Explain the difference between `throw` and `throws`, and between a checked and an unchecked
exception. Give one example of each kind.

::: fold Model answer and marking
`throw` is a statement that creates and sends an exception, stopping the current method (1). `throws` is part of a
method header that announces a checked exception the method does not handle (1). A checked exception must be caught or
declared with `throws`, or the program does not compile (1), for example `Exception` (1). An unchecked one
(`RuntimeException` and the kinds below it) need not be, for example `IllegalArgumentException` (1).
:::

**Q2. (6 marks)** Method `p()` calls `q()`, which calls `r()`. `r()` throws `IllegalStateException`. Only `p()` has a
`try` around its call to `q()`, with `catch (IllegalArgumentException e)`. What happens? Explain what each method
does after the throw.

::: fold Model answer and marking
`r()` stops at the `throw` (1). `q()` has no `catch`, so it stops too (1). `p()`'s `catch` names a different kind
(`IllegalArgumentException`), so it does not match (2). The exception therefore leaves `p()` as well and climbs to its
caller, and if nobody catches it the program ends with a stack trace (2).
:::

**Q3. (6 marks)** Write the body of a `@PostMapping("/orders")` method `ResponseEntity<?> place(@RequestBody
OrderRequest request)` that calls `service.total(request.lines())`, answers **201** with a `Location` of
`/orders/7` and the receipt on success, and **400** with the exception's message when the service throws
`IllegalArgumentException`.

::: fold Model answer and marking
`try {` (1) `int total = service.total(request.lines());` (1) `Receipt r = new Receipt(7, request.student(), total);` (1)
`return ResponseEntity.created(URI.create("/orders/7")).body(r);` (1) `} catch (IllegalArgumentException e) {` (1)
`return ResponseEntity.badRequest().body(e.getMessage());` and the closing brace (1).
:::

**Q4. (5 marks)** `record OrderLine(String dish, int quantity)` must have a non-blank dish and a quantity from 1 to 10.
Rewrite it with constraints, and say what must be added to the controller parameter for them to run.

::: fold Model answer and marking
`record OrderLine(@NotBlank String dish, @Min(1) @Max(10) int quantity) { }` (3: one for `@NotBlank`, one for `@Min(1)`,
one for `@Max(10)`). `@Valid` before `@RequestBody OrderRequest request` (1), and the order record must carry `@Valid`
on its `lines` so the lines are checked too (1).
:::

**Q5. (4 marks)** Give two reasons for handling errors in one `@RestControllerAdvice` instead of a `try`/`catch` in each
controller.

::: fold Model answer and marking
One place gives one shape of error reply for the whole API (2). A change to the shape, or a new kind of error, is made
once instead of in every controller (1). Controllers stay short and contain only the normal case (1).
:::

**Q6. (4 marks)** Give the status code for each, with a reason: (a) a new order is created; (b) the JSON body is cut off;
(c) a quantity of 11 when the maximum is 10; (d) a `NullPointerException` in the service.

::: fold Model answer and marking
(a) 201: it worked and a new thing exists (1). (b) 400: the sender's text is unreadable (1). (c) 400: the sender's value
breaks a rule (1). (d) 500: our own code failed, not the request (1).
:::
:::

## Cheat sheet
{id=ch4-cheat kind=end}

::: cheat Chapter 4 on one page
**The picture:** three gates. 1: can the JSON be read as an order? 2: do the values obey the rules? 3: did our code
manage it? Every exit is an error reply; make them all the same shape.

**Data in:** `@PostMapping("/orders") … place(@Valid @RequestBody OrderRequest request)`. A **record** is the request
class: `record OrderLine(String dish, int quantity) { }`. JSON key = component name; order does not matter; extra keys
are ignored; a missing `int` is a 400 (Spring Boot 4); a missing text or array is `null`, which our rules (4.3) turn into a 400,
and which crashes our code with a 500 if no rule checks it.

**Data out:** return a record (200) or a `ResponseEntity`: `created(uri).body(r)` → 201 + `Location`;
`badRequest().body(r)` → 400. First digit: 2 worked, 4 the sender's fault, 5 ours.

**Exceptions:** `throw new X("why")` stops the method; it climbs the call stack, stopping each method, until a
`catch (X e)` of the same kind (or a kind above it). Checked (`Exception`) need `throws` or a `catch`; unchecked
(`RuntimeException` and the kinds below it) do not. Read a stack trace top-down: what, why, then the `at` lines, most recent call first.

**Rules:** `@NotBlank` `@NotEmpty` `@Min(1)` `@Max(10)` on record components (and `@Size(max = 5)`, from the lab); **`@Valid`** on the parameter
(and on nested components) or nothing is checked. `spring-boot-starter-validation` brings them.

**One place for errors:** `@RestControllerAdvice` + `@ExceptionHandler(X.class)` returning `ProblemDetail`
(`application/problem+json`: `title`, `status`, `detail`, plus extras). Your own exception kind = one problem.

**Never:** send an exception's text you did not write; catch and do nothing; rely on the order of the `broken` list;
forget `@Valid`.

**Traps seen:** 400 unreadable JSON · 415 wrong `Content-Type` · 500 `NullPointerException` for a missing field ·
-90 total from quantity -3 · a log warning (code `HV000271`) for `@Valid` on an array.
:::
