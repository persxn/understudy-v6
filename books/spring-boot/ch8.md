+++
num = 8
title = "The middle of a request"
promise = "After this chapter you can put code in the middle of every request without touching a controller. You can build a chain of layers by hand, and then write a filter that logs every request with its time, an interceptor that refuses orders outside the opening hours, and a rate limit that answers 429 to a client that sends too many requests. You can say in which order the layers run, and which layer still sees a request that another layer stopped."
time = "90 minutes"
+++

::: open
**The story so far.** Lunchbox 0.7 starts from settings, and its orders sit in a table that survives a restart. Three things are
still missing. All three belong to the *middle* of a request: after Tomcat has read the request, and before a controller method runs.

1. Nobody knows how long a request takes. The canteen asks "is Lunchbox slow at 12:40?" and there is no number to give.
2. The kitchen packs orders only from 12:40 to 13:00, the {= (13*60) - (12*60+40) =} minutes of the break. An order that arrives at 09:15 would wait, unpacked, for hours.
3. At 12:40 about 600 students open Lunchbox together. One phone with a bug could send the same order again and again.

All three need code that runs for *many* requests, not for one. You could paste it into every controller method. This chapter
shows a better place: the middle of the request, written once.

**The one picture of this chapter: layers.** Think of a set of boxes, one inside the next. The request is a letter that must
reach the smallest box in the middle: the controller. It goes in through each box. Each box can open and pass the letter in, or keep it and send an
answer back. The answer comes out through the same boxes, the inner one first.

::: svg caption="Layers around the controller. The request goes in from the outside to the middle. The answer comes out through the same layers, in the opposite order. Layer 2 and layer 4 can stop the request, and then the layers inside them never see it. The picture shows our layers only: Spring Boot adds a few filters of its own further out (8.1 lists them)."
<svg viewBox="0 0 360 392" role="img" aria-label="Five boxes, one inside the next. Outermost of the five: 1 TimingFilter, which logs every request, in and out. Inside it: 2 RushLimitFilter, which can stop a request with the answer 429. Inside that: 3 Spring's router, which finds the controller method. Inside that: 4 HoursInterceptor, which can stop an order with the answer 503. In the middle: 5 OrderController, where the method runs. The request goes in from the outside to the middle, and the answer comes out through the same layers in the opposite order.">
<g font-size="12">
<rect x="8" y="8" width="344" height="332" rx="10" fill="#ffd8a8" stroke="#141414" stroke-width="2.5"/>
<text x="20" y="28" font-weight="800" style="fill:#141414">1  TimingFilter</text>
<text x="20" y="44" style="fill:#141414">logs every request, in and out</text>
<rect x="20" y="54" width="320" height="274" rx="10" fill="#63e6be" stroke="#141414" stroke-width="2.5"/>
<text x="32" y="74" font-weight="800" style="fill:#141414">2  RushLimitFilter</text>
<text x="32" y="90" style="fill:#141414">counts requests per client</text>
<rect x="266" y="62" width="64" height="22" rx="5" fill="#ff8787" stroke="#141414" stroke-width="2"/>
<text x="298" y="77" text-anchor="middle" font-size="11" font-weight="800" style="fill:#141414">stop 429</text>
<rect x="32" y="100" width="296" height="216" rx="10" fill="#fff" stroke="#141414" stroke-width="2.5"/>
<text x="44" y="120" font-weight="800" style="fill:#141414">3  Spring's router</text>
<text x="44" y="136" style="fill:#141414">finds the controller method</text>
<rect x="44" y="146" width="272" height="158" rx="10" fill="#74c0fc" stroke="#141414" stroke-width="2.5"/>
<text x="56" y="166" font-weight="800" style="fill:#141414">4  HoursInterceptor</text>
<text x="56" y="182" style="fill:#141414">only for the paths /orders</text>
<rect x="238" y="154" width="64" height="22" rx="5" fill="#ff8787" stroke="#141414" stroke-width="2"/>
<text x="270" y="169" text-anchor="middle" font-size="11" font-weight="800" style="fill:#141414">stop 503</text>
<rect x="56" y="196" width="248" height="96" rx="10" fill="#ffe066" stroke="#141414" stroke-width="2.5"/>
<text x="68" y="218" font-weight="800" style="fill:#141414">5  OrderController</text>
<text x="68" y="234" style="fill:#141414">the middle: the method runs</text>
<text x="68" y="262" style="fill:#141414">8.1 builds layer 1, 8.2 layer 4,</text>
<text x="68" y="278" style="fill:#141414">8.3 layer 2.</text>
<text x="8" y="362" font-size="12">In: from the outside to the middle.</text>
<text x="8" y="380" font-size="12">Out: the same layers, backwards.</text>
</g>
</svg>
:::

A note on words. In this chapter a **layer** is one piece of code that a request passes on its way to the controller, and
that the answer passes again on its way out. A **chain** is all the layers, one after another. To **pass on** is to hand the
request to the next layer. To **stop** is to answer without handing it on.

::: readiness
Where, in a request, does Tomcat hand over to Spring's router, the `DispatcherServlet` (chapter 2)? || After Tomcat has read the HTTP. The router then finds the handler method. 8.1 puts code in front of the router. || chain
Where does Lunchbox turn an exception into a JSON error such as a 404? || In `ApiErrors`, the `@RestControllerAdvice` of chapter 4. 8.2 shows which layers it can reach and which it cannot. || hours
A client gets a status code that it does not know, such as 429 (the example of chapter 1). What does it assume? || A 4xx code means the client made a mistake. 429 is "Too Many Requests", and 8.3 sends it. || rush
How many requests can Lunchbox work on at the same moment (chapter 2)? || Many: Tomcat gives each request to a worker thread from a pool. 8.3 needs this, because two requests can touch the same counter at once. || rush
:::
:::

## 8.1 A chain of layers
{id=chain teaches=filter-chain,filter needs=embedded-server,controller,handler-method,component,interface,list,status-code,header glosses=interceptor time=35}

::: already
Can you say what happens when a filter does not call `chain.doFilter`, and which of its code runs on the way out? Then
[skip to 8.2](#hours).
:::

::: question
Lunchbox has {= 1+5 =} handler methods: one in `MenuController` and five in `OrderController`. The canteen wants one line in the log
for every request: the method, the path, the status that was sent back, and the milliseconds it took. Pasting the same
lines into {= 1+5 =} methods is slow. A seventh method, written next month, would be missing them. A time measured inside a method also
leaves out the work Spring does before and after the method, such as reading and writing the JSON. Can the lines live in one
place, and run for every request?
:::

::: breath
A **filter** is a class that every request goes through before it reaches a controller. Filters stand one after another in a
**filter chain**, and each one either **passes the request on** to the rest of the chain, or **stops** it and answers by itself.
:::

::: build
**Step 1: build the chain by hand, in plain Java.** No Spring yet. A request is only a text, `POST /orders`. A layer is an
object with one method, `run`. It gets the request and *the rest of the chain*. The rule has two halves:

- A layer that wants the request to go on calls `chain.pass(request)`.
- A layer that does not call it has stopped the request. The layers after it never see it.

Two things in the code need a short explanation first. First, Java allows several classes in one file when only one of them
is `public`. Here they share one file, so that the whole program is one file that `java ChainByHand.java` runs. Second, the
chain is a *list* of layers (chapter 5) and a number, `position`, that says which layer is next.

::: piece Piece 41: a chain of layers by hand
::: try
goal: Write a plain Java program with an interface `Layer` (one method `run(String request, Chain chain)`), a class `Chain` that holds a list of layers and a position, and two layers: `Timer` and `Hours`. `Timer` prints a line before it passes on and a line after, with the milliseconds in between. `Hours` stops the request when the canteen is closed. Run the chain twice, once open and once closed.
expect: Open: Timer prints "in", Hours passes on, the handler prints, Timer prints "out". Closed: Timer "in", Hours stops, and Timer still prints "out", but the handler line is missing.
hint: `Chain.pass` has two cases. If the position is past the last layer, the request has reached the middle: print the handler line. Otherwise, run the layer at the position.
hint: To give a layer "the rest of the chain", make a new `Chain` with the same list and the position plus one.
hint: `Timer` takes the time, calls `chain.pass(request)`, and takes the time again. `Hours` simply does not call `chain.pass` when it is closed.
:::

::: code code/ch8/m1/ChainByHand.java title=ChainByHand.java
:::

::: steps
`interface Layer` | A socket (chapter 3) that many classes fit. A layer has one method, `run`. It gets the request and the rest of the chain.
`Chain` with `layers` and `position` | A chain knows the whole list and a number: the position of the layer that comes next. Both are `final`, so neither can be given a new value after the constructor. The list that is passed in comes from `List.of` (a row below), which makes a list that cannot be changed. So a chain never changes.
`position == layers.size()` | No layer is left. The request has reached the middle, so the handler answers. Here the handler only prints.
`layers.get(position).run(request, new Chain(layers, position + 1))` | Take the next layer and run it. Give it a **new** chain that starts one layer later. That new chain is "the rest".
`chain.pass(request)` inside a layer | **Pass on.** One call hands the request to the rest of the chain. The call comes back only when the rest has finished.
`Timer` | Takes the time, prints, passes on, and, when the call has come back, takes the time again and prints. It acts on the way in and on the way out.
`Hours` | If the canteen is closed, it prints STOP and returns **without** calling `pass`. Nothing after it runs.
`static void demo(boolean open)` | A helper method of the class, called from `main`. It is `static` like `main` (chapter 1), so no object is needed to call it. It builds the chain and sends one request in.
`List.of(new Timer(), new Hours(open))` | A list with two layers, in this order: `Timer` is first, so it is the outer layer. `List.of` makes a list that cannot be changed.
`new Chain(layers, 0).pass("POST /orders")` | Start a chain at position 0, the first layer, and send the request in.
:::
:::

**The calls of the open case, by hand.** Nested calls are the new idea of this program, so follow them once on paper. I write `Chain(1)` for `new Chain(layers, 1)`, and so on. The list is always the same two layers: `Timer`, then `Hours`.

1. `new Chain(layers, 0).pass(request)`. Position 0 is not the size of the list, so `pass` runs the layer at position 0, `Timer`, and gives it a **new** chain, `Chain(1)`.
2. `Timer` prints "request in" and calls `chain.pass(request)`. Its `chain` is `Chain(1)`.
3. That `pass` runs the layer at position 1, `Hours`, with another new chain, `Chain(2)`.
4. `Hours` is open, so it prints "pass on" and calls `chain.pass(request)` on `Chain(2)`.
5. Position 2 is the size of the list: no layer is left, so the handler prints.
6. Now the calls return, and the call that was made last returns first. The last `pass` returns to `Hours`, `Hours` ends and returns to the `pass` of step 3, and that returns to `Timer`. Only now does `Timer` take the time again and print "answer out".

When the canteen is closed, step 4 is different: `Hours` prints "STOP" and ends without calling `chain.pass`. Step 5 never happens, and step 6 starts at once. Now compare this with a real run:

::: run ch8-m1-chain show=steps
:::

Read the open case from the top. `Timer` printed "request in", and `Hours` printed "pass on", and then the handler printed. Only then did
`Timer` print "answer out". The layers are nested like the boxes of the picture: the first layer to start is the last to finish.
`Timer`'s number is {= grab("ch8-m1-chain", r"answer out, (\d+) ms", 0) =} ms. The clock counts whole milliseconds, and the work here is very small, so the number is small too. Yours may differ a little.

Now the closed case. `Hours` printed STOP, and the line "handler: order stored" is missing: the handler never ran. But `Timer`
still printed "answer out". `Timer` called `chain.pass`, and that call came back as soon as `Hours` returned without passing on. So an outer layer sees every
request, even one that an inner layer stops.

**Step 2: the same shape in Spring.** Tomcat has a chain like this one, and so has every servlet container (chapter 2). Its layers are called **filters**, from the
servlet standard. The names differ from the ones we chose, and the idea is the same:

| By hand | Servlet standard |
|---|---|
| `Layer` | `Filter` |
| `run(request, chain)` | `doFilter(request, response, chain)` |
| `Chain` | `FilterChain` |
| `chain.pass(request)` | `chain.doFilter(request, response)` |

A real filter gets two objects, `request` and `response`: the request that came in, and the answer that is being made. We do not
implement `Filter` ourselves. We extend `OncePerRequestFilter`, a class of Spring that implements `Filter` and gives us a
method, `doFilterInternal`, to fill in. As in chapter 4, `extends` means "my class is that class, plus what I add". The word
"once" in the name has a reason, and the "Under the hood" box at the end of this section gives it.

Two small Java words come before the code. `protected` is a third word beside `public` and `private`. It is between them: the class itself, the classes that extend it, and the other classes in the same package may call the method, but not every class. Spring's parent class declares `doFilterInternal` as `protected`, and a method
that replaces it may not be less open. `throws ServletException, IOException` is the `throws` of chapter 4: this method may fail in one of these two ways, and
the caller must be ready.

::: piece Piece 42: a filter that times every request
::: try
goal: Add a class `TimingFilter` to Lunchbox 0.7. It prints `>> METHOD /path` when a request comes in and `<< METHOD /path STATUS in N ms` when the answer goes out. Start Lunchbox and send three requests.
expect: Every request, to any controller, prints two lines. The second line has the status and the time. No controller changed.
hint: Make the class extend `OncePerRequestFilter` and mark it `@Component`, so that Spring finds it as it finds any bean (chapter 3).
hint: Write `doFilterInternal(request, response, chain)`. The call that passes the request on is `chain.doFilter(request, response)`.
hint: The HTTP method comes from `request.getMethod()`, the path is `request.getRequestURI()`, and the status is `response.getStatus()`. Read the status *after* the pass-on call, because the controller sets it.
:::

::: code code/ch8/s1/src/main/java/com/example/lunchbox/TimingFilter.java title=TimingFilter.java
:::

::: steps
`extends OncePerRequestFilter` | **New.** A filter, made from Spring's base class. Its method `doFilterInternal` is the one we fill in.
`@Component` | Chapter 3. Spring creates the bean. Spring Boot also adds every bean that is a `Filter` to Tomcat's chain, with no more setting. The "Under the hood" box at the end of this section shows the proof.
`@Override protected void doFilterInternal(...)` | `@Override` is the mark of chapter 7: this method replaces the parent's. The parameters are the request, the response and the **rest of the chain**.
`long start = System.currentTimeMillis()` | The computer's clock in milliseconds. A `long` is an `int` with a larger range. The clock is read before the request goes in.
`System.out.println(">> " + ...)` | Code *before* `chain.doFilter` runs on the way in. This line is printed before any controller code.
`chain.doFilter(request, response)` | **Pass on.** It is the `chain.pass` of Step 1. It comes back after the rest of the chain, controller included, has finished.
`long took = System.currentTimeMillis() - start` | Code *after* `chain.doFilter` runs on the way out. The difference of the two clock readings is the time of everything inside.
`response.getStatus()` | The status that the inner layers set. The log line is printed on the way out, so the controller has already chosen it.
Only one file is new | `TimingFilter.java`. No controller, no service and no setting changed.
:::
:::

Build it and start it. Send three requests: the menu, an order, and an order that does not exist.

::: run ch8-s1-package show=steps
:::

::: run ch8-s1-run show=server from=">> GET /menu" label1="Terminal 1 · Lunchbox with the filter"
:::

::: run ch8-s1-run show=steps label2="Terminal 2 · you"
:::

Each request has two lines, and the pair is the filter before and after the controller. The first request took {= grab("ch8-s1-run", r"<< GET /menu 200 in (\d+) ms") =} ms,
the order {= grab("ch8-s1-run", r"<< POST /orders 201 in (\d+) ms") =} ms and the missing order {= grab("ch8-s1-run", r"<< GET /orders/99 404 in (\d+) ms") =} ms. Your numbers will differ. The one thing to
look for is the shape: two lines for each request, and the status of the second line is the status that `curl` received.
:::

::: names
::: define filter
term: Filter
plain: A class that every request goes through before it reaches a controller, and that the answer goes through again on its way out. It can pass the request on or stop it. Its code before the pass-on call runs on the way in, and its code after runs on the way out.
textbook: A servlet filter is an object that implements `jakarta.servlet.Filter`. The servlet container calls its `doFilter` method around a request, with the request, the response and a `FilterChain`. The filter may inspect or change them, and it decides whether to call the next element of the chain.
confused: Not the `filter` of a list in chapter 5, which keeps some items. Not an interceptor (8.2): a filter belongs to Tomcat and stands outside Spring's router, an interceptor belongs to Spring and stands inside it.
:::

::: define filter-chain
term: Filter chain
plain: The filters of one request, in a fixed order, one inside the next. Each filter is given an object that stands for the rest of the chain. Calling it passes the request on. The last link is Spring's router.
textbook: A `FilterChain` is an object that the container gives to each filter. Its `doFilter` method invokes the next filter in the configured order, or the servlet itself when no filter is left. The call returns when the rest of the chain has finished.
letters: `FilterChain` is the class name. `chain.doFilter(request, response)` is the call that passes on.
confused: Not a chain of `catch` blocks (chapter 4), and not a pipeline of list operations. A filter chain is a set of calls, each inside the one before it.
:::
:::

::: watch
One request through the filter of Piece 42. Notice that the code *after* `chain.doFilter` runs only when the inner layers have finished.

::: seq title="POST /orders through TimingFilter"
lanes: Tomcat | TimingFilter | Router | Controller
Tomcat -> TimingFilter: doFilter(request, response, chain) // Tomcat starts the chain with its first filter.
@ TimingFilter: start = clock, print ">> POST /orders" // Code before the pass-on call: on the way in.
TimingFilter -> Router: chain.doFilter(request, response) // Pass on. The last link of the chain is Spring's router.
Router -> Controller: place(...) // The router found the handler method.
Controller -> Router: the receipt, status 201 // The middle of the picture. The method has finished.
Router -> TimingFilter: the call returns // Everything inside is done.
@ TimingFilter: took = clock - start, print "<< POST /orders 201 in N ms" // Code after the pass-on call: on the way out.
TimingFilter -> Tomcat: the call returns // Tomcat sends the answer to the client.
:::
:::

::: why
**Why nested calls, and not a list that is run from first to last?** A layer has two jobs, one before the rest and one after it.
`Timer` must read the clock before and after. If the chain were a plain loop, "run layer 1, then run layer 2", there would be no
"after": layer 1 would be finished before layer 2 started. With nested calls the clock reading `start` is kept in the
method of `Timer` while everything inside runs, and the second reading is taken when the call returns.

**Why is passing on a call that the layer makes, and not something that happens by itself?** Because then the layer decides. It
may pass on, or not pass on. Stopping needs no extra flag and no special word: it is the call that was not made. This is the same rule in both
programs of this section.

**Why one place, and not one copy in each method?** Every request goes through the filter before it reaches a controller (the "Under the hood" box at the end of this section shows the path pattern `/*`, which is every path). The seventh
handler method, written next month, is covered on the day it is written, and nobody has to remember it.

**Why does the filter's time include more than the controller's?** The filter surrounds everything inside it: the router, the reading of the JSON body, the controller method,
the writing of the JSON answer. A clock inside a controller method can only see the method.

**Why `System.currentTimeMillis()`?** It is the simplest clock in Java: a number of milliseconds. Chapter 12 replaces `System.out.println` by a real logger with levels and
time stamps, and the "Under the hood" box of 8.3 names the better clock for measuring.
:::

::: worked kind=chain-trace title="Which lines are printed?"
**Question.** A chain has three layers, in this order: `Timer` (prints `Timer in`, passes on, then prints `Timer out`), `Hours`
(prints `Hours in`; if the canteen is closed it stops, otherwise it passes on) and `Stamp` (prints `Stamp in`, passes on, then prints `Stamp out`). After them comes the
handler, which prints `handler`. The canteen is **closed**. Which lines are printed, in order?

::: steps
Start at the first layer. `Timer` prints `Timer in`, then calls `chain.pass`. | Code before the pass-on call runs first.
Inside that call, `Hours` runs. It prints `Hours in`. The canteen is closed, so it does not call `pass`, and it returns. | A layer that does not pass on stops the request.
`Stamp` and the handler are never reached. | They stand inside `Hours`, and `Hours` kept the request.
Back in `Timer`: the call to `chain.pass` has returned, so `Timer` prints `Timer out`. | The code after the pass-on call runs when the call returns, stopped or not.
**Final:** `Timer in`, `Hours in`, `Timer out`. |
:::
:::

::: turn
::: q type=choice kind=chain-trace
q: A chain has three layers in this order: `Timer` (prints `Timer in`, passes on, then prints `Timer out`), `Hours` (prints `Hours in`, and passes on, because the canteen is **open**) and `Stamp` (prints `Stamp in`, passes on, then prints `Stamp out`). After them the handler prints `handler`. Which line is printed last?
choice: `handler`
choice: `Stamp out`
choice: `Timer out`
answer: 3
mistake: 1 => The handler is in the middle, so it runs before any layer prints its "out" line.
mistake: 2 => `Stamp` is inside `Timer`. `Stamp` finishes first, so `Timer`'s line comes after it.
hint: Which layer is on the outside?
hint: The layer on the outside starts first and finishes last.
solution: With the canteen open the lines are: `Timer in`, `Hours in`, `Stamp in`, `handler`, `Stamp out`, `Timer out`. The outer layer, `Timer`, finishes last.
:::

::: q type=choice kind=chain-trace
q: A chain has two layers in this order: `Hours` first, then `Timer`. `Hours` prints `Hours in`, and when the canteen is closed it stops. `Timer` prints `Timer in` and `Timer out` around its pass-on call. The canteen is **closed**. Which lines are printed?
choice: `Hours in` only
choice: `Hours in`, `Timer in`, `Timer out`
choice: `Timer in`, `Hours in`, `Timer out`
answer: 1
mistake: 2 => `Timer` stands inside `Hours` now. `Hours` stopped the request, so `Timer` never ran.
mistake: 3 => That is the order of the worked example, with `Timer` outside. Here `Hours` is the outer layer.
hint: Which layer is outside, and which is inside?
hint: A layer sees a request only if every layer outside it has passed it on.
solution: `Hours` is the outer layer. It prints `Hours in` and stops, so `Timer` is never called. Only `Hours in` is printed. The order of the layers decides who sees a stopped request.
:::
:::

::: change
**A request that fails inside.** The third request of the run asked for an order that does not exist. The controller method threw an exception,
and `ApiErrors` (chapter 4) turned it into the answer `404`. Look at the log line again:

::: run ch8-s1-run show=server from="<< GET /orders/99" cut=1
:::

The filter printed `404`. `ApiErrors` is part of the router's work, inside the chain, so by the time the call to `chain.doFilter` came back, the status was already set. A layer on the outside sees the final answer
of everything inside it, errors included.
:::

::: wrong
::: trap
**A filter that forgets to pass on.** Take the line `chain.doFilter(request, response)` out of `TimingFilter`, and send the same request as before to the menu:

::: run ch8-s1b-run show=steps label2="Terminal 2 · a filter that never passes on"
:::

::: run ch8-s1b-run show=server from=">> GET /menu" label1="Terminal 1 · the log" cut=2
:::

The status is 200, the body is empty (`Content-Length: 0`), and the log shows the two lines of the filter and nothing else. No error appears anywhere: the filter stopped the request, and an answer that nobody filled in is an empty 200. The menu never reached the controller. If a request gets an empty 200 and
a controller breaks no rule, look for a layer that did not pass on.
:::
:::

::: real in Git Bash
In your copy of Lunchbox 0.7, add `TimingFilter` as in Piece 42. Start it with `PAYMENT_KEY=pay_test_FAKE_0000 java -jar target/lunchbox-0.0.1-SNAPSHOT.jar` (the key of 7.3; any value will do). In a second terminal, send `curl -sS http://localhost:8080/menu`
three times in a row, and read the three times. Then remove the `chain.doFilter` line, rebuild, and see the empty 200 for yourself.
:::

::: hood The chain has more filters than yours, and Boot adds yours by itself
Start the jar of Piece 42 with one more setting, `--logging.level.org.springframework.boot.web.servlet=DEBUG` (a rung of chapter 7's ladder, rung 1). Spring Boot then prints the chain that it gave to Tomcat:

::: run ch8-s1-filters show=server from="Mapping filters" cut=2
:::

Our `timingFilter` is there, with the name of its bean, and it is in the chain for the paths `/*`, which is every path. Nobody registered it: Spring Boot looks for beans that are filters and adds them. Three more filters stand before ours. Spring Boot adds them itself. From the names and Spring's documentation (not run here): one sets the character set, one reads
the body of some form requests, and one makes the request available to Spring's code. The last link is not a filter: `dispatcherServlet`, the router, in the second line. In chapter 9 Spring
Security joins the chain in the same way, as one more filter.

`order=` is the order value of the filter. A lower number stands further out. Ours shows `order=2147483647`, the biggest `int` ({= 2**31 - 1 =}). A filter that has no order of its own gets it, so it stands last, after the three of Boot's own. 8.3 puts two filters of our own in a planned order.

**Why `OncePerRequestFilter`?** From the class `OncePerRequestFilter` of Spring Framework 7.1 (read, not run here): Tomcat can send one request through the filters more than once, for example when it passes a failed request on to an error page, or when the program sends the request on to another path inside itself. The class guards against a repeat in two ways. By default it does not run the filter for the error page: its method `shouldNotFilterErrorDispatch()` returns `true`, and a filter may change that.
And while the filter runs, it puts a mark ("already filtered") on the request. If the same request comes to the same filter again before the first run has ended, the second run is skipped. The lines of `TimingFilter` are therefore not printed twice for one request.
:::

::: keep
- A **filter** is a class that every request goes through before the controller. It has code for the way in, a call that passes on (`chain.doFilter`), and code for the way out.
- A **filter chain** is the filters in a fixed order, one inside the next. A layer that does not pass on stops the request, and the layers inside it never see it. The layers outside it do.
- In Spring Boot a filter is `extends OncePerRequestFilter` and `@Component`. Boot adds it to Tomcat's chain by itself.

::: cards
What does a layer do to pass a request on? || It calls the next link of the chain: `chain.pass(request)` in our program, `chain.doFilter(request, response)` in a servlet filter.
What happens if a filter does not call `chain.doFilter`? || The request is stopped. The controller never runs, and the answer is whatever the filter wrote, an empty 200 if it wrote nothing.
Which code of a filter runs on the way out? || The code after the call to `chain.doFilter`: it runs when the layers inside have finished.
Does an outer layer see a request that an inner layer stopped? || Yes. The outer layer called `pass`, and the call comes back when the inner layer returns.
How does Spring Boot know about your filter? || It looks for beans that are filters, and adds them to Tomcat's chain.
Why is a filter written once, and not in each controller method? || Every request passes it, so a new handler method is covered without anyone remembering.
:::
:::

## 8.2 Stopping an order before the controller
{id=hours teaches=interceptor needs=filter,filter-chain,controller-advice,problem-detail,exception,configuration-properties,handler-method,status-code,controller time=25}

::: already
Can you say where an interceptor stands in the chain, what it knows that a filter does not, and why `ApiErrors` can answer for it? Then
[skip to 8.3](#rush).
:::

::: question
The kitchen packs orders only from 12:40 to 13:00. An order that is sent at 09:15 must be refused at once, with the status 503 and a message that says when orders are taken. Reading the menu must work all day.
The refusal should look like the other errors of Lunchbox (chapter 4): JSON, made by `ApiErrors`. The rule is about the order controller only. Can the kind of layer from 8.1 do it?
And where does a rule belong that matters for one controller and not for the others?
:::

::: breath
An **interceptor** is a layer that stands *inside* Spring's router. The router has already found the controller method, and the interceptor runs
just before that method, only for the paths that we choose. To pass on it returns `true`. To stop, it throws an exception, and `ApiErrors` makes the answer.
:::

::: build
**Step 1: the refusal.** The rule needs three things that you know already. Two settings, so that the hours can change without a new jar (chapter 7).
An exception that means "the canteen is closed" (chapter 4). And an answer for that exception in `ApiErrors`, like the answers for an unknown dish and a missing order.

::: piece Piece 43: the refusal, and the hours as settings
::: try
goal: Add two settings, `lunchbox.hours.opens=12:40` and `lunchbox.hours.closes=13:00`, with a settings record `HoursSettings`. Add an exception `CanteenClosedException` that carries a message with the two times, and a handler in `ApiErrors` that answers it with the status 503 and the title "Canteen closed".
expect: Lunchbox starts and behaves as before. Nothing throws the new exception yet, so nothing is refused. Piece 44 does that.
hint: The record is like `LunchboxSettings` of chapter 7, with its own prefix: `@ConfigurationProperties("lunchbox.hours")`. The prefix may have more than one dot.
hint: The exception is like `UnknownDishException` of chapter 4: it extends `RuntimeException` and gives a message to `super`.
hint: The handler is like `orderNotFound` in `ApiErrors`. The status is `HttpStatus.SERVICE_UNAVAILABLE`.
:::

::: code code/ch8/s2/src/main/resources/application.properties title=application.properties from=code/ch8/s1/src/main/resources/application.properties
:::

**File 1, `application.properties`** (two new lines):

::: steps
`lunchbox.hours.opens=12:40` | Two settings in the file of the jar (rung 4 of chapter 7's ladder). The times are written as hours and minutes with a colon.
:::

::: code code/ch8/s2/src/main/java/com/example/lunchbox/HoursSettings.java title=HoursSettings.java
:::

**File 2, `HoursSettings.java`** (new):

::: steps
`@ConfigurationProperties("lunchbox.hours")` | The prefix is `lunchbox.hours`. The record field `opens` is matched with `lunchbox.hours.opens`. The record `LunchboxSettings` has the prefix `lunchbox`; a longer prefix does not clash with it.
`String opens, String closes` | The record keeps the two times as text. `@NotBlank` is a rule of chapter 4, so a missing time stops the start (chapter 7).
:::

::: code code/ch8/s2/src/main/java/com/example/lunchbox/CanteenClosedException.java title=CanteenClosedException.java
:::

**File 3, `CanteenClosedException.java`** (new):

::: steps
`LocalTime opens, LocalTime closes` | `LocalTime` is a class of Java itself (the package `java.time`). One object is one time of day, such as 12:40, with no date. Printing it gives `12:40`.
`"Orders are taken from " + opens + " to " + closes + "."` | The message that the client will read. It is made from the two times.
:::

::: code code/ch8/s2/src/main/java/com/example/lunchbox/ApiErrors.java title=ApiErrors.java from=code/ch8/s1/src/main/java/com/example/lunchbox/ApiErrors.java
:::

**File 4, `ApiErrors.java`** (one new method):

::: steps
`@ExceptionHandler(CanteenClosedException.class)` | As in chapter 4: when this exception reaches the router, this method answers.
`HttpStatus.SERVICE_UNAVAILABLE` | The status 503. It says: the server cannot do this now, and may be able to later. The request itself was not wrong.
:::

Four files changed in all: `application.properties` has two new lines, `HoursSettings` and `CanteenClosedException` are new, and `ApiErrors` has one new method.
:::

**Step 2: the interceptor.** The interceptor is the layer that checks the time. A new Java idea comes with it. An **interface** may give some of its methods a
body already. Such a method is marked `default` in the interface. A class that implements the interface then writes only the methods it needs, and the others stay as they are.
`HandlerInterceptor` has three methods, and all three have a body. We write one.

::: piece Piece 44: an interceptor for the order desk
::: try
goal: Write `HoursInterceptor`, a class that implements `HandlerInterceptor`. For a POST, it reads the time. Outside the opening hours it throws `CanteenClosedException`. Then write `WebConfig`, which says that the interceptor applies to the paths `/orders` and below.
expect: A POST to `/orders` at a closed time gets 503 with the message of the exception. The menu works at any time. Reading an order is not refused.
hint: Implement `HandlerInterceptor` and write only the method `preHandle`. It returns `true` to pass on.
hint: Check the method with `request.getMethod().equals("POST")`. If the time is before `opens`, or not before `closes`, throw.
hint: A second class implements `WebMvcConfigurer` and writes `addInterceptors(InterceptorRegistry registry)`. The call `registry.addInterceptor(...)` adds the layer, and `.addPathPatterns("/orders/**")` says for which paths.
:::

::: code code/ch8/s2/src/main/java/com/example/lunchbox/HoursInterceptor.java title=HoursInterceptor.java
:::

::: steps
`implements HandlerInterceptor` | **New.** The interface of Spring's router for this kind of layer. The class writes the one method that it needs, `preHandle`.
`public HoursInterceptor(HoursSettings settings)` | Spring gives the settings record to the constructor (chapter 7). The class is a `@Component`, so Spring creates it once, at start.
`LocalTime.parse(settings.opens())` | Turns the text `12:40` into a `LocalTime`. This happens once, in the constructor, and not for every request.
`preHandle(request, response, handler)` | **Pass on or stop.** Spring calls it for each request to the chosen paths, after the router found the controller method and before that method runs. `handler` is the method about to run.
`System.out.println("      hours check for " + handler)` | Prints which controller method is about to run. A filter cannot do this: it does not know yet. The run below shows what is printed.
`request.getMethod().equals("POST")` | Only a POST places an order. For any other method the layer returns `true` at once: pass on.
`LocalTime now = LocalTime.now()` | The time of day on this computer's clock.
`now.isBefore(opens)` | True when `now` is earlier than the opening time.
`!now.isBefore(closes)` | True when `now` is **not** earlier than the closing time. So `closes` itself is already closed: at exactly 13:00 the opening hours are over.
`throw new CanteenClosedException(opens, closes)` | **Stop.** The exception leaves `preHandle`, and the controller method never runs. The router gives the exception to `ApiErrors`, which makes the 503.
`return true` | **Pass on.** The next layer, or the controller method, runs.
:::

**Step 3: say where it stands.** An interceptor is not found by itself. A filter was: Spring Boot looks for beans that are filters. For interceptors Spring MVC wants a list that we write. The list is made in
a class that implements `WebMvcConfigurer`, another interface with methods that already have a body. We write `addInterceptors` only.

::: code code/ch8/s2/src/main/java/com/example/lunchbox/WebConfig.java title=WebConfig.java
:::

::: steps
`@Component` | Chapter 3. Spring creates the class, and Spring Boot calls every bean that implements `WebMvcConfigurer`.
`public WebConfig(HoursInterceptor hours)` | Spring gives the interceptor bean to the constructor, as it gives any bean (chapter 3).
`addInterceptors(InterceptorRegistry registry)` | Spring calls this once, at start, and gives us the list to which interceptors are added.
`registry.addInterceptor(hours).addPathPatterns("/orders/**")` | Two calls, one after the other. The first adds the interceptor to the list and returns an object for it. The second is called on that object: it says for which paths it applies. `**` means any number of parts, so `/orders` and `/orders/5` are included. `/menu` is not.
Two files are new | `HoursInterceptor` and `WebConfig`. No controller changed.
:::
:::

The orders are sent from a file, so the command stays short. Create a file named `order.json` in the project folder, the folder that holds `pom.xml`, with this content. (In the book's copy it lies there already.)

::: code code/ch8/s2/order.json title=order.json
:::

Build the jar, and start it with opening hours that make an empty window: it opens and closes at the same minute, `--lunchbox.hours.opens=00:00` and `--lunchbox.hours.closes=00:00`. This is rung 1 of chapter 7's ladder. Nothing lies inside an empty window, so the canteen is closed at any time
of day, and the run is the same whenever you try it. `-d @order.json` means: send the text in that file as the body.

::: run ch8-s2-package show=steps
:::

::: run ch8-s2-closed show=steps label2="Terminal 2 · the canteen is closed"
:::

::: run ch8-s2-closed show=server from=">> POST /orders" label1="Terminal 1 · the log"
:::

The first request got 503, and the body is the JSON of chapter 4: `title`, `status` and `detail`, with the two times in the message. The menu is shown, and reading the orders gives an empty list: only placing an order is refused.
In the log, `TimingFilter` printed its line for the POST with the status {= grab("ch8-s2-closed", r"<< POST /orders (\d+) in") =}. The line in between is the interceptor. It says which controller method was about to run: `OrderController#place(OrderRequest)` is the method `place` of the class `OrderController`. The `#` is only a way to write "the method of", and `(OrderRequest)` is the type of its parameter.
The filter stands outside the interceptor, so it saw the final status, as it saw the 404 in 8.1.

Now open the canteen almost all day, from `00:00` to `23:59`, and send an order. (The closing minute is closed, so only the minute 23:59 itself is refused.) After it, three more requests show which paths the interceptor watches:

::: run ch8-s2-open show=steps label2="Terminal 2 · the canteen is open"
:::
:::

::: names
::: define interceptor
term: Interceptor
plain: A layer inside Spring's router. It runs just before a controller method, only for the paths that were chosen for it, and it is told which method will run. It passes on by returning `true`, and it stops by throwing an exception.
textbook: A `HandlerInterceptor` is a Spring MVC object that the `DispatcherServlet` calls around the execution of a handler. Its `preHandle` method runs before the handler and can prevent it. `postHandle` and `afterCompletion` run after.
confused: Not a filter (8.1). A filter belongs to Tomcat, stands outside the router and does not know the handler method, because the router has not chosen it yet. An interceptor belongs to Spring, stands inside the router and knows the handler method. Not `@RestControllerAdvice` (chapter 4): that answers an exception after it was thrown, and an interceptor can be the one to throw it.
:::
:::

::: watch
A POST to `/orders` when the canteen is closed. The exception is thrown inside `preHandle`, and the answer is made by `ApiErrors`.

::: seq title="POST /orders when the canteen is closed"
lanes: TimingFilter | Router | HoursInterceptor | ApiErrors | Controller
TimingFilter -> Router: chain.doFilter(request, response) // Pass on. The router is the last link of the chain.
Router -> HoursInterceptor: preHandle(request, response, handler) // The router has found `OrderController#place`. It asks the interceptor first.
@ HoursInterceptor: now is not between opens and closes // The method is POST, so the time is checked, and it fails.
HoursInterceptor --x Controller: place is never called // `preHandle` throws `CanteenClosedException`.
Router -> ApiErrors: canteenClosed(exception) // The router treats the exception like one from a controller method.
ApiErrors -> Router: status 503 and a ProblemDetail // The answer of chapter 4.
Router -> TimingFilter: the call returns // The filter reads the status on the way out: 503.
:::
:::

::: why
**Why an interceptor, and not a filter, for this rule?** Three reasons, all visible in this section. First, the interceptor is told which controller method will run: the log line says `OrderController#place`.
A filter sees the whole request (the path, the headers and the parameters), but the router has not chosen a controller method yet, so a filter cannot know which one will run. Second, one line says for which paths the interceptor applies, and `/menu` is outside it. A filter can be limited to some paths too, but the filter of 8.1 was added for every path (`/*` in the "Under the hood" box of 8.1), and limiting a
filter takes more set-up that Lunchbox does not use. Third, the interceptor stands inside the router, so the exception it throws is answered by `ApiErrors`. The trap below shows what happens to an
exception that a filter throws.

**Why 503, and not 400 or 403?** The status codes of chapter 1 put errors in two groups. A 4xx says that the client made a mistake. Here the order is fine, and the canteen is closed, which is a fact about the server. A 5xx is about the
server, and 503 means "not available now". A client may try again later.

**Why does `closes` count as closed, when `opens` counts as open?** Look at minutes since midnight. 12:40 is minute {= 12*60+40 =} and 13:00 is minute {= 13*60 =}. Opening at 12:40 and closing at 13:00 gives the minutes from {= 12*60+40 =} up to, but not including, {= 13*60 =}.
Then {= (13*60) - (12*60+40) =} minutes belong to the opening hours, and the minute {= 13*60 =} belongs to whatever comes next. If both ends were included, the minute {= 13*60 =} would belong to two periods when a second period began there. For example, suppose a second shift opens at 13:00. With both ends included, 13:00 would be both the last minute of the first shift and the first minute of the second. With the end left out, 13:00 belongs only to the second.

**Why read the settings once, in the constructor?** The constructor of a bean runs once, when Spring creates the bean at start (chapter 3). The text is turned into a time one time. Each request only compares.
:::

::: worked kind=open-or-closed title="Does the order reach the controller?"
**Question.** The settings are `opens=12:40` and `closes=13:00`. A POST to `/orders` arrives at **13:00** exactly. Does it reach the controller?

::: steps
Turn the times into minutes since midnight. Opens: 12 × 60 + 40 = {= 12*60+40 =}. Closes: 13 × 60 = {= 13*60 =}. Now: 13:00 is {= 13*60 =}. | Numbers are easier to compare than clock times.
Is `now.isBefore(opens)`? {= 13*60 =} is not less than {= 12*60+40 =}, so it is false. | The first half of the condition does not refuse it.
Is `now.isBefore(closes)`? {= 13*60 =} is not less than {= 13*60 =}, so it is false. | `isBefore` is true only when the time is strictly earlier.
The second half is `!now.isBefore(closes)`: the opposite of false is true. | `closes` is the first minute that is closed.
The condition is `false` or `true`, which is true, so the exception is thrown. | One true half is enough to refuse.
**Final:** no. The request is refused with 503, and the controller method does not run. |
:::
:::

::: turn
::: q type=choice kind=open-or-closed
q: The settings are `opens=12:40` and `closes=13:00`. A POST to `/orders` arrives at **12:40** exactly. What happens?
choice: The order is refused with 503, because the canteen has not opened yet.
choice: The order reaches the controller.
choice: The order is refused, because 12:40 is the same as `opens`.
answer: 2
mistake: 1 => `now.isBefore(opens)` is true only when the time is strictly earlier than 12:40. At exactly 12:40 it is false.
mistake: 3 => Being equal to `opens` is not refused. The opening minute itself is open.
hint: Is 12:40 earlier than 12:40?
hint: Is 12:40 not earlier than 13:00?
solution: `isBefore(opens)` is false, because 12:40 is not earlier than 12:40. `isBefore(closes)` is true, so `!isBefore(closes)` is false. Neither half is true, so nothing is thrown. The order **reaches the controller**.
:::

::: q type=choice kind=open-or-closed
q: The same settings. A **GET** to `/orders` arrives at 09:15, long before the opening. What happens?
choice: 503, because the canteen is closed at 09:15.
choice: The interceptor runs, sees that the method is not POST, and passes on. The list of orders is sent.
choice: The interceptor does not run, because `/orders` is not one of its paths.
answer: 2
mistake: 1 => The rule is about placing an order. For any method that is not POST, `preHandle` returns `true` before it reads the clock.
mistake: 3 => `/orders/**` includes `/orders` itself. The log of the closed canteen has an "hours check" line for a GET to `/orders`.
hint: Which of the two parts of `preHandle` decides first: the path or the method?
hint: The path `/orders` is covered. Then the method is read.
solution: The path matches, so the interceptor runs. The method is GET, so it returns `true` before it looks at the time. The controller sends the list of orders.
:::
:::

::: change
**Which paths are watched?** The run of the open canteen has four requests: the POST, a GET of one order, a GET of one student's orders, and the menu. Look at the log:

::: run ch8-s2-open show=server from=">> POST /orders"
:::

There is a "hours check" line for the first two requests only. `/orders/101` is below `/orders`, so it is watched. `/students/Ravi/orders` has the word `orders` in it, but it does not start with `/orders`, so it is not watched. `/menu` is not watched.
The filter of 8.1 printed its two lines for all four, because it was added for every path.
:::

::: wrong
::: trap
**The same rule written as a filter.** A reader may think: a filter could check the time too, and why not throw the same exception? Here is that filter. (It is added to the project of Piece 44. To keep it short, it throws for every POST, whatever the time: the point is *where* the exception is thrown. A filter stands outside every interceptor, so it is the first to see the request.)

::: code code/ch8/s2b/src/main/java/com/example/lunchbox/HoursFilter.java title=HoursFilter.java
:::

::: run ch8-s2b-run show=steps label2="Terminal 2 · the same exception, thrown by a filter"
:::

The status is 500 and the message says only "Internal Server Error". The client is told that the server is broken, and not that the canteen is closed. The message of the exception, with the two times, is lost.
The log has the reason:

::: run ch8-s2b-run show=server from="Servlet.service()" cut=4 label1="Terminal 1 · the log"
:::

The third line says where the exception was thrown: in `HoursFilter`, a layer that stands *outside* the router. (The first line names `dispatcherServlet` only because that is the servlet at the end of the chain that Tomcat was running.) `ApiErrors` is part of the router's work, so it never saw the exception. It went up through Tomcat, and Spring Boot's plain error answer was sent.
An exception that should get a Lunchbox error answer must be thrown *inside* the router: in a controller, a service, or an interceptor.
:::

::: trap
**An interceptor that nobody registered.** A filter that is a `@Component` is added to the chain by Spring Boot. An interceptor that is a `@Component` is not added to anything. Here is `WebConfig` with the registration line left out, and the same closed window as before:

::: run ch8-s2c-run show=steps label2="Terminal 2 · HoursInterceptor is a bean, but not registered"
:::

The order was accepted: 201, in a canteen that is closed. There is no error, no warning, and no "hours check" line in the log. A rule that is never applied looks the same as a rule that is never broken. The test is the one you ran: send a request that must be refused.
:::
:::

::: real in Git Bash
Add Pieces 43 and 44 to your copy of Lunchbox 0.7 (it has `TimingFilter` from 8.1). Build, and start it with the key and **no** hours on the command line:
`PAYMENT_KEY=pay_test_FAKE_0000 java -jar target/lunchbox-0.0.1-SNAPSHOT.jar`. First create the file `order.json` in the project folder, with the content that 8.2 shows above (the box `order.json`). Then send `curl -sS -i -X POST -H "Content-Type: application/json" -d @order.json http://localhost:8080/orders`.
Unless your computer's clock is between 12:40 and 13:00, you get a 503 with the hours of the file. Then start again with `--lunchbox.hours.opens=00:00 --lunchbox.hours.closes=23:59` and see the 201 (the last minute of the day, 23:59, is still closed).
:::

::: hood The other two methods of an interceptor, what `false` does, and the third kind of layer
`HandlerInterceptor` has two more methods, `postHandle` and `afterCompletion`. The `javap` tool, which lists the methods of a compiled class, shows that all three are `default` methods: a class may leave them out. From Spring's documentation (not run here):
`postHandle` runs after the controller method and before the answer is written, and `afterCompletion` runs at the very end, also after an exception. `afterCompletion` is the place to release something that `preHandle` took.

`preHandle` can also return `false`. From the documentation (not run here): the router then assumes that the interceptor has already written the answer, and it does not call the controller method. That is the interceptor's version of "do not call `chain.pass`", and the interceptor has to write the answer itself.
We threw an exception instead, so that `ApiErrors` writes it, in the same JSON as every other error.

`LocalTime.now()` reads this computer's clock, in this computer's time zone (from the documentation of Java). A server that runs in another country reads its own clock, so "12:40" would be 12:40 *there*. Chapter 11 returns to this when Lunchbox is deployed.

There is a third place for code in the middle: an **aspect**. A filter wraps a *request* and an interceptor wraps a *controller method*. An aspect wraps *any method of any bean*, for example `OrderService.total`. It needs one more dependency and its own set of ideas, and it does not fit in this chapter. Chapter 12 comes back to it, when Lunchbox
needs to time and count calls inside the service layer.
:::

::: keep
- An **interceptor** is a layer inside Spring's router. It runs before a controller method, for the paths that were registered, and it is told which method will run.
- To pass on, `preHandle` returns `true`. To stop, it throws an exception, and `ApiErrors` makes the answer: in Lunchbox, a 503 with `ProblemDetail`.
- An interceptor must be **registered**, in a class that implements `WebMvcConfigurer`. Being a `@Component` is not enough. An exception thrown in a *filter* does not reach `ApiErrors`.

::: cards
Where does an interceptor stand in the chain? || Inside Spring's router: after the router found the controller method, and just before that method runs.
What does an interceptor know or get that a filter does not? || It is told which controller method will run, and the exceptions it throws are answered by `ApiErrors`. It is also easy to limit to chosen paths: one line in `addInterceptors`.
How does an interceptor pass on, and how does it stop? || `preHandle` returns `true` to pass on. It throws an exception to stop. (Returning `false` also stops it, and then it must write the answer itself.)
Why is a refusal of an interceptor a 503 and not a 400? || The request is fine, and the server cannot serve it now. A 5xx says the problem is on the server side, and a client may try again later.
Is an interceptor that is a `@Component` used automatically? || No. It must be added in `addInterceptors` of a `WebMvcConfigurer`. Without that it never runs, and nothing complains.
What does `/orders/**` match? || `/orders` and every path below it, such as `/orders/5`. Not `/menu`, and not `/students/Ravi/orders`.
:::
:::

## 8.3 The lunch rush
{id=rush teaches=rate-limit,fixed-window needs=filter,filter-chain,interceptor,status-code,map,record,configuration-properties,controller-advice,bean time=30 code_glosses=threads}

::: already
Can you say what a fixed-window rate limit counts, when its counter starts again, and why the filter that logs must stand outside the filter that refuses? Then
[skip to the lab](#ch8-lab).
:::

::: question
At 12:40 about 600 students open Lunchbox together. One phone has a bug, and it sends the same order again and again. What does Lunchbox do today? How can it answer **429**, the example of an unknown status in chapter 1 (it means "Too Many Requests"), to a client that sends too many requests? And where in the chain must that layer stand, so that the log still shows the requests that it refuses?
:::

::: breath
A **rate limit** says how many requests one client may send in a period of time. A **fixed window** is the simplest way to count them: each client has a counter that starts at its first request and counts for a fixed number of seconds.
A request that makes the counter go above the limit is stopped with the status 429.
:::

::: build
**Step 1: break it.** Every run of this section starts the jar with `PAYMENT_KEY=pay_test_FAKE_0000` (chapter 7) and with `--lunchbox.hours.opens=00:00 --lunchbox.hours.closes=23:59`, so that the canteen is open almost all day (only the minute 23:59 is closed). The runs ask for `127.0.0.1`, the address of your own computer. Here is the phone with the bug, as a loop in the shell. It sends the same order eight times, one after the other, to the Lunchbox of 8.2, and then it counts the orders in the table.
You do not have to learn the commands. Only the output matters: eight status codes, then one number. For the curious, the pieces are:

- `for i in 1 2 3 4 5 6 7 8; do ...; done`: a loop of the shell, like the `for` of Java. It runs the commands between `do` and `done` eight times.
- `curl -s`: hides the progress bar.
- `-o /dev/null`: throws the body of the answer away.
- `-w "%{http_code} "`: prints only the status of each answer, with a space after it.
- `|`: hands the output of the command on its left to the command on its right.
- `grep -o '"id"'`: prints each `"id"` that it finds, one on each line.
- `wc -l`: counts the lines.


::: run ch8-s2-rush show=steps
:::

All eight orders were accepted, and the table holds {= out("ch8-s2-rush", 1) =} of them. One student's phone has made eight meals for the kitchen to pack, and eight times the work for Lunchbox.
Nothing in the chain looks at *how often* a client asks.

**Step 2: the idea.** Count the requests of each client. For each client, Lunchbox remembers two numbers: when its **window** began, and how many requests have come since. Each request does four things:

1. Find the client's window. If there is none, or it has already lasted its full time (a window lasts a fixed number of seconds), start a new window now, with the count 0.
2. Add 1 to the count.
3. If the count is above the limit, **stop**: answer 429.
4. Otherwise, **pass on**.

The limit and the number of seconds that a window lasts are two settings (chapter 7), named `limit` and `seconds` in the code, and the client is the computer that the request came from, known by its network address (its IP address, chapter 1). Here they are: 5 requests in 10 seconds.

::: piece Piece 45: a rate limit that stands inside the timing filter
::: try
goal: Add two settings, `lunchbox.rush.limit=5` and `lunchbox.rush.seconds=10`, with a record `RushSettings`. Write a filter `RushLimitFilter` that keeps one window for each client address (the network address of the computer), as in the four steps above, and answers 429 to a request over the limit. Give `TimingFilter` the order value 1 and the new filter the order value 2, so that the log still shows refused requests.
expect: The same loop of eight orders now gets five 201 and three 429. The table holds five orders. The log shows the `>>` and `<<` lines of `TimingFilter` for every request, the refused ones too.
hint: A window is two numbers, when it began and how many requests it has counted. A record `Window(long start, int count)` holds them, and a `Map<String, Window>` holds one window for each address.
hint: A record cannot change. To add 1, make a new `Window` with the same start and count + 1, and `put` it in the map in place of the old one.
hint: To stop, set the status, write a short text, and return without calling `chain.doFilter`. A mark `@Order(number)` on the class sets where the filter stands: a smaller number stands further out.
:::

::: code code/ch8/s3/src/main/resources/application.properties title=application.properties from=code/ch8/s2/src/main/resources/application.properties
:::

::: code code/ch8/s3/src/main/java/com/example/lunchbox/RushSettings.java title=RushSettings.java
:::

::: code code/ch8/s3/src/main/java/com/example/lunchbox/Window.java title=Window.java
:::

::: code code/ch8/s3/src/main/java/com/example/lunchbox/RushLimitFilter.java title=RushLimitFilter.java
:::

::: steps
`@ConfigurationProperties("lunchbox.rush")` | The prefix of 8.2's `HoursSettings` again. `@Min(1)` is a rule of chapter 4: a limit of 0 or a window of 0 seconds stops the start.
`record Window(long start, int count)` | One window: the clock time in milliseconds at which it began, and the number of requests counted so far.
`@Order(2)` | **New.** A number that sets where a filter stands in the chain. A smaller number stands further out. `TimingFilter` gets 1, so it stands outside this filter.
`Map<String, Window> windows` | The memory of the filter: one window for each client address. The filter is a single bean (chapter 3), so one map serves all clients.
`String client = request.getRemoteAddr()` | The network address of the computer that sent the request. This is what we count. The runs of this section ask for `http://127.0.0.1:8080`, so the address is `127.0.0.1` on every computer. With `localhost` the same computer may be called `::1` (chapter 1). That is the IPv6 way to write "this computer", as `127.0.0.1` is the IPv4 way, and Java prints it as `0:0:0:0:0:0:0:1`.
`int count = countOne(client)` | Count this request and get the new count back. The method is below.
`count > limit` | Over the limit: stop. With the limit 5, requests 1 to 5 pass and request 6 is the first one refused.
`response.setStatus(HttpStatus.TOO_MANY_REQUESTS.value())` | The status 429. `HttpStatus` is the list of statuses of chapter 4, and `.value()` gives the number.
`response.setContentType("text/plain;charset=UTF-8")` | The kind of the body: plain text. `charset=UTF-8` says how the letters are coded (chapter 1). The run below shows it as the header `Content-Type` of the refused menu request.
`response.getWriter().write(...)` | The filter writes the answer itself: a short text. `getWriter()` gives an object that writes the body. `ApiErrors` cannot help here, as the trap of 8.2 showed.
`return;` | **Stop.** The method ends without `chain.doFilter`, as `Hours` did in 8.1. The layers inside never see the request.
`chain.doFilter(request, response)` | **Pass on**, when the count is within the limit.
Three files are new, two changed | `RushSettings`, `Window` and `RushLimitFilter` are new. `TimingFilter` has two new lines, the `import` and `@Order(1)`. `application.properties` has two new lines.
:::

Now the part of `countOne`. It has a word that is new for the reader, `synchronized`. Tomcat gives each request to its own worker thread (chapter 2, 2.4), so two requests of the same client can be inside `countOne` at the same moment. Both could read the count 4, and both could write 5.
One request would be lost, and a sixth request would get through. `synchronized` on a method says: one thread at a time may be inside this method of this object, and the other waits. Chapter 4 (4.4) met the same danger with the order number. Chapter 13 teaches threads properly.

::: steps
`private synchronized int countOne(String client)` | One request at a time counts. A request that arrives while another is counting waits for its turn. The wait is very short: the method does a few additions.
`windows.get(client)` | The window of this client, or `null` if the map has none (chapter 5).
`window == null || now - window.start() >= seconds * 1000` | No window yet, or the window began at least `seconds` seconds ago: the time that has passed, `now - window.start()`, is in milliseconds, so the seconds are multiplied by 1000.
`window = new Window(now, 0)` | Start a new window at this moment, with the count 0.
`new Window(window.start(), window.count() + 1)` | The count goes up by one. The window keeps its own start, so it does **not** move on when more requests come.
`windows.put(client, window)` | Put the new window in the map in place of the old one. The method returns `window.count()`.
:::
:::

Build it, and send the same loop of eight orders. After the loop, one more request, a GET of the menu. Then wait 11 seconds, and count the orders:

::: run ch8-s3-package show=steps
:::

::: run ch8-s3-rush show=steps label2="Terminal 2 · the same rush, with the limit"
:::

The first five orders got 201 and the last three got 429: {= out("ch8-s3-rush", 0).count("429") =} refusals, as the settings say. The answer of the ninth request, the GET of the menu, is plain text, and the headers are the ones that the filter set. After the wait, the table holds {= out("ch8-s3-rush", 2) =} orders: only the accepted ones were stored.
The log shows both filters at work:

::: run ch8-s3-rush show=server from=">> POST /orders" tail=20 label1="Terminal 1 · the log, from the fifth order"
:::

Read the sixth request, the first refused one. `TimingFilter` printed `>>`, because it stands outside. Then `RushLimitFilter` printed its line with "request 6 of 5" and stopped the request. The line "hours check" is missing, because the interceptor stands further in, and the request
never got there. `TimingFilter` printed `<<` with 429, because the call to `chain.doFilter` returned as soon as the limit filter did.
:::

::: names
::: define rate-limit
term: Rate limit
plain: A rule that says how many requests one client may send in a period of time. A request over the limit is refused, usually with the status 429, and the client may try again later.
textbook: Rate limiting restricts the rate at which a client may call a service. A common form counts the requests of each client identity in a time interval and rejects those above a threshold. The status 429 Too Many Requests is defined for this case (RFC 6585).
read: "rate" as in "speed".
confused: Not a limit on how fast the server answers. Not a ban: the client may send again when its window is over.
:::

::: define fixed-window
term: Fixed window
plain: A way to count requests for a rate limit. Each client has a counter that starts at its first request and counts for a fixed number of seconds. When the seconds are over, the next request starts a new window with the count 0.
textbook: A fixed-window counter divides time into intervals of constant length. It counts the requests of each client in an interval and resets the count when the interval ends. Here the interval of a client begins at that client's first request.
confused: Not a window of a program on the screen. Not a "sliding" count, which looks at the last N seconds before every request (the "Under the hood" box at the end of this section).
:::
:::

::: watch
The sixth request of the rush, the first one that is refused. Compare with the closed canteen of 8.2: there the interceptor stopped the request, and here the filter stops it earlier.

::: seq title="The sixth POST /orders in 10 seconds"
lanes: Client | TimingFilter | RushLimitFilter | Controller
Client -> TimingFilter: POST /orders // The sixth request from 127.0.0.1 within the window.
@ TimingFilter: print ">> POST /orders" // The layer on the outside sees every request first.
TimingFilter -> RushLimitFilter: chain.doFilter(request, response) // Pass on.
@ RushLimitFilter: count is 6, the limit is 5 // The counter is above the limit.
RushLimitFilter --x Controller: not passed on // The filter sets 429, writes its text and returns, with no call to chain.doFilter.
RushLimitFilter -> TimingFilter: the call returns // The refusal is complete.
@ TimingFilter: print "<< POST /orders 429 in N ms" // The outer layer still sees the stopped request.
TimingFilter -> Client: 429, the text of the filter // Tomcat sends the answer.
:::
:::

::: why
**Why count each client, and not all requests together?** One counter for everyone would refuse the 600 quiet students because of one noisy phone. A counter for each client address
refuses only the one that sends too many.

**Why does a window start at the client's first request, and not at fixed clock times?** There is one counter for each client, and each one starts when its client starts. With windows tied to the clock, a client's first burst of requests could be split by a boundary
into two windows. A window that starts at the client's first request keeps that first burst inside one window, so the rush of the run above is counted the same way every time. This helps only the first burst: a later burst can still be split by the end of a window (the "Under the hood" box at the end of this section shows how).

**Why 5 in 10 seconds?** The canteen chose it, as it chose the 20 of chapter 7. Here is the pressure behind it. The whole school sends about 600 orders in the {= (13*60) - (12*60+40) =} minutes of the break, which is
{= 600/((13*60) - (12*60+40))/60 =} requests a second. One client at its limit sends {= 5/10 =} requests a second, as many as all 600 students send on average, together. A student who taps the button twice because the phone is slow stays far below that.
A buggy loop does not stay below it.

**Why `synchronized`?** Without it, two threads can both read a count, both add 1, and both write the same number. One request is then not counted. With only the limit 5 that is a small error,
but the filter's whole job is to count exactly. (This is reasoning from the code, not a run: such a mistake shows up only now and then.)

**Why must `TimingFilter` stand outside `RushLimitFilter`?** A layer sees only the requests that the layers outside it have passed on. If the limit filter stood outside, a refused request would be stopped before the timing filter ever ran, and the log would show no sign
of it. The attack would be invisible in the very log that the canteen reads. The lab at the end of the chapter shows this with a real run.
:::

::: example id=ex-window kind=window-count title="How many requests are refused?"
var: limit = 5 | 1..20
var: sent = 8 | 0..40
ask: A client may send {limit} requests in one window. The client sends {sent} requests, all inside one window. How many of them get the status 429?
step: The requests are counted 1, 2, 3 and so on. A request whose count is up to {limit} passes, because `count > limit` is false for it. | Only a count **above** the limit is refused.
step: The number that pass is the smaller of {sent} and {limit}: {= min(sent, limit) =}. | A client cannot pass more requests than it sent.
step: The rest are refused: {sent} - {= min(sent, limit) =} = {= sent - min(sent, limit) =}. | Each request after the {limit}-th has a count above {limit}.
final: {= sent - min(sent, limit) =} requests get 429, and {= min(sent, limit) =} pass.
practice: A made-up canteen allows **{limit} requests** per client in one window. A client sends **{sent} requests**, all inside one window. How many get 429?
try: limit = 1..20, sent = 0..40
start: limit = 6, sent = 10
answer: max(0, sent - limit)
mistake: sent => That counts every request. The first {limit} are allowed, so they are not refused.
mistake: limit => That is how many are allowed, not how many are refused. The refused ones are the requests after them.
mistake: sent - limit + 1 => Request number {limit} is still allowed. Only the requests after it are refused.
hint: Which requests pass? The first ones, as many as the limit.
hint: Everything after those is refused. If the client sends no more than the limit, nothing is refused.
:::

The example above, with the limit 5 and 8 requests, is the same case as the run above: the run has {= out("ch8-s3-rush", 0).count("429") =} refusals, and the example gives {= 8 - min(8, 5) =}. They agree.

::: fast
**Refused = sent − limit, and never below 0.** It works because the requests are counted in order, and every request after the limit-th has a count above the limit. **When it fails:** when the requests are not all in one window.
With the limit 5, a client sends 4 requests in one window, waits until the window is over, and sends 4 more in the next. The shortcut says {= max(0, 8-5) =}. The correct count takes each window by itself: {= max(0, 4-5) =} refused in the first, {= max(0, 4-5) =} in the second, {= max(0, 4-5) + max(0, 4-5) =} in all.
:::

::: turn
::: q from=ex-window
:::

::: q type=choice kind=window-count
q: A client may send 5 requests in one window. It sends 3 requests, waits until its window is over, and sends 6 requests in the next window. How many get 429?
choice: 4, because 9 requests were sent and the limit is 5.
choice: 1: the first window has no refusal, and the second window refuses the sixth request.
choice: 6, because the second window is full.
answer: 2
mistake: 1 => That counts all nine requests as if they were in one window. When the window is over, the count starts again at 0.
mistake: 3 => The second window allows 5 of its 6 requests. Only the one after the limit is refused.
hint: Count each window by itself, from 0.
hint: The first window has 3 requests, and 3 is not above 5.
solution: Window 1: 3 requests, none above 5, so none refused. Window 2: 6 requests, and the sixth has the count 6, above 5, so **1** is refused.
:::
:::

::: change
**Wait for the window to end.** The third step of the run waited 11 seconds before it asked for the list of orders. The window of the client had begun at the first order, so after more than 10 seconds the next request started a new window:

::: run ch8-s3-rush show=server from=">> GET /orders" label1="Terminal 1 · the last request of the run"
:::

The line says "request 1 of 5": the count started again. The client is not banned. It is only slowed, and it can order again.
:::

::: wrong
::: trap
**A limit that counts every request, not only orders.** Look again at the ninth request of the run, which was a GET of the menu: it was refused with 429, as the three orders before it were. `RushLimitFilter` counts all requests of an address, whatever they ask for. A student who
opens the menu five times in ten seconds can no longer order. The limit was meant for the order loop. Whether to count the menu too is a decision of the canteen. The project at the end asks you to count orders only.
:::

::: trap
**The order of the layers is not an accident.** Two filters with no `@Order` have no planned place. The numbers 1 and 2 are written in the code for a reason, and the lab shows what happens when they are swapped: the 429 answers are still sent, and nobody reads about them in the timing log.
:::
:::

::: real in Git Bash
Add Piece 45 to your copy of Lunchbox 0.7 (it has Pieces 42 to 44). Start with the hours open and a smaller limit:
`PAYMENT_KEY=pay_test_FAKE_0000 java -jar target/lunchbox-0.0.1-SNAPSHOT.jar --lunchbox.hours.opens=00:00 --lunchbox.hours.closes=23:59 --lunchbox.rush.limit=3 --lunchbox.rush.seconds=5`.
Before you run the loop of eight orders, write down how many 201 and how many 429 you expect. Then run it, and compare. Wait 6 seconds and run it again: what do you expect now?
:::

::: hood The two filters in the chain, the burst at the boundary, and a better clock
Start the jar of Piece 45 with the debug setting of the "Under the hood" box of 8.1. This time the chain has two of our own filters:

::: run ch8-s3-filters show=server from="Mapping filters" cut=1
:::

`timingFilter` has `order=1` and `rushLimitFilter` has `order=2`: the smaller number is further out, as the log of the run showed. Boot's three filters have smaller numbers still, so they stand outside both of ours.

**The burst at the boundary.** A fixed window has a weakness. A client can send 5 requests at the end of one window, and 5 more at the start of the next, a moment later: {= 5+5 =} requests in a very short time, while the limit says 5 in 10 seconds. Other ways of counting exist. A *sliding window* looks at the last 10 seconds before every request,
and so has no boundary. They cost more memory and more code. A fixed window is easy to read and easy to check, which is why this chapter uses it.

**Memory.** Read `countOne`: it adds windows and never removes one. The map holds one entry for every address that ever sent a request. For 600 students that is nothing. A server open to the whole internet would need to forget old windows. Also, the map lives in
the memory of one running Lunchbox. A second copy of Lunchbox would count by itself, so the limit would be 5 for each copy. (From reading the code, not a run.)

**A better clock.** `System.currentTimeMillis()` is the clock of the computer's calendar, and the system can set it back or forward while you measure. To measure how long something took, Java has `System.nanoTime()`. It is made only for measuring how much time has passed, and it is not tied to the calendar clock (from the Java documentation, not run here). The log of Chapter 12 will use it.
:::

::: keep
- A **rate limit** says how many requests one client may send in a period. A **fixed window** counts per client from its first request for a fixed number of seconds, then starts again at 0. A request over the limit is stopped with 429.
- The filter that refuses writes the answer itself and returns without `chain.doFilter`. The count is `synchronized`, because many requests run at the same moment.
- The order of the layers decides who sees a stopped request. `@Order` sets it: a smaller number stands further out. The layer that logs stands outside the layer that refuses.

::: cards
What does a fixed-window rate limit count? || The requests of each client since that client's window began. The window begins at the client's first request and lasts a fixed number of seconds.
When is a request refused with 429? || When it makes the count of its client go above the limit. With the limit 5, the sixth request in the window is the first one refused.
When does a client get requests through again? || When its window is over: the next request starts a new window with the count 0.
Why is `countOne` `synchronized`? || Many requests run at the same moment, each in its own thread. Without it, two could read the same count and one request would not be counted.
What does `@Order(1)` do on a filter? || It gives the filter the order value 1. A smaller number is further out, so a filter with 1 stands outside a filter with 2. (Boot's own filters have smaller numbers still.)
Why must the logging filter stand outside the rate limit filter? || A layer sees only what the outer layers pass on. If the limit filter were outside, refused requests would never reach the logging filter.
:::
:::

## Lab: who sees the refusals?
{id=ch8-lab kind=end}

::: lab Swapping two layers
**Goal.** A client sends too many requests and Lunchbox refuses some of them. Find out whether the timing log shows the refusals, and how the order of two layers decides it.

**Safety.** The jars of Piece 45 and of the swapped copy, on your own computer, on port 8080. Stop one before you start the other. The orders go into a throw-away table in the folder `target/`.

**1. The order of Piece 45.** `TimingFilter` has `@Order(1)` and `RushLimitFilter` has `@Order(2)`, so the timing filter stands outside. This is the log of the rush of 8.3, from the sixth request, the first one that was refused:

::: run ch8-s3-rush show=server from=">> POST /orders" tail=16
:::

**2. The same rush, with the two numbers swapped.** In a copy of Piece 45, `RushLimitFilter` gets `@Order(1)` and `TimingFilter` gets `@Order(2)`. Nothing else changes. The client gets the same answers:

::: run ch8-s4-rush show=steps
:::

And this is its log, from the fifth request to the end:

::: run ch8-s4-rush show=server from="rush limit: 127.0.0.1 request 5 of 5"
:::

**3. Compare.** In both runs the client received {= out("ch8-s3-rush", 0).count("429") =} and {= out("ch8-s4-rush", 0).count("429") =} answers with the status 429: the limit works the same. But the log of step 1 has {= out("ch8-s3-rush", "server").count("<< POST /orders 429") =} lines
`<< POST /orders 429`, and the log of step 2 has {= out("ch8-s4-rush", "server").count("<< POST /orders 429") =}. In step 2 the refused requests have a line from `RushLimitFilter` ("request 6 of 5"), and no `>>` and no `<<`:
`TimingFilter` stands inside the limit filter now, and a request that the outer layer stops never reaches it. The canteen, reading the timing log during a rush, would see five calm requests and no sign of the flood.

**4. Predict, then check.** On your computer, make the swap, and start the jar with its output in a file: `PAYMENT_KEY=pay_test_FAKE_0000 java -jar target/lunchbox-0.0.1-SNAPSHOT.jar --lunchbox.hours.opens=00:00 --lunchbox.hours.closes=23:59 > log.txt`.
Before the loop of 8.3, write down how many lines with `<< POST /orders 429` you expect in `log.txt`. After it, count them with `grep -c "<< POST /orders 429" log.txt`. Then swap the numbers back and count again.

**What you learned:** a layer sees only the requests that the layers outside it pass on. A refusal is invisible to every layer inside the one that refuses. The layer that logs belongs on the outside.
:::

## Field study: a rule in the middle of every request
{id=ch8-field kind=end}

::: field A real outage that began with one new rule in a layer that every request passes
**The case.** On 2 July 2019, many websites that use Cloudflare, a company that stands between visitors and websites, answered with 502 error pages for about half an hour. Cloudflare published an account of the cause: [Details of the Cloudflare outage on July 2, 2019](https://blog.cloudflare.com/details-of-the-cloudflare-outage-on-july-2-2019/).
The points below are told again in our own words, from that account. The details are as the report gave them and are not checked again here.

Cloudflare runs a firewall for websites inside the path that every web request takes. A new rule was added to it. The rule held a regular expression, a pattern for matching text, and the pattern was written so badly that for some inputs the matching took enormous work.
The rule was sent to every machine in the world at once, and on each of them it used all of the processor time that serves web traffic. Visitors then saw the 502 page. A safety limit on the processor time that such rules may take had been removed by mistake some time earlier, and the tests did not measure the cost of a rule.
Afterwards the company put the limit back, added a cost check to its tests, and said that rule changes would be rolled out step by step, like other software.

**What it shows.** A layer in the middle of every request runs for *every* request. A slow rule there makes every request slow, and a mistake there is a mistake everywhere, for every controller at once. In Lunchbox, `TimingFilter` and `RushLimitFilter` are such layers. A change to either one reaches all {= 1+5 =} handler methods.
The same advice follows: keep the work of a layer small, and measure it.

**How would I build this?** Questions, not answers:

1. `RushLimitFilter` does a map lookup and a few additions for each request. Name one change to it that would make every request slower, and say how you would see it in the log of `TimingFilter`.
2. A new layer is added to the chain. How would you let it run for one server first, and watch it, before it runs for all? (Chapter 11.)
3. `TimingFilter` prints a line with `System.out.println` for each request. If the place that receives the lines is slow, what happens to the requests? What would you want to know before you answer?
:::

## Your piece of Lunchbox
{id=ch8-project kind=end}

::: project Lunchbox 0.8: layers in the middle
**What you have now:** `TimingFilter` prints two lines for every request, with the status and the milliseconds. `HoursInterceptor` refuses a POST to `/orders` outside the opening hours of `lunchbox.hours`, with a 503 from `ApiErrors`.
`RushLimitFilter` answers 429 to a client address that sends more than `lunchbox.rush.limit` requests in `lunchbox.rush.seconds` seconds. `TimingFilter` stands outside it, so refused requests are logged.

**Finish it:**

1. Count only orders. In `RushLimitFilter`, pass on at once any request whose method is not POST, before counting. Check: with the limit 5, nine GETs of `/menu` in a row all get 200, and the sixth POST in a row still gets 429.
2. Add `Retry-After`. When the filter refuses, tell the client how many seconds are left in its window with `response.setHeader("Retry-After", ...)`. The window began at `window.start()` and lasts `seconds` seconds. Check with `curl -i`.
3. Let the laptop work at any hour. Put `lunchbox.hours.opens=00:00` and `lunchbox.hours.closes=23:59` in `application-dev.properties` (the profile of chapter 7), start with `--spring.profiles.active=dev`, and send an order at an hour when the canteen would be closed. Say which rung of the ladder gave the hours.
4. Break it on purpose. Take `@Order` off both filters, start with the debug setting of the "Under the hood" box of 8.1, and write down the order in which the line `Mapping filters` lists `timingFilter` and `rushLimitFilter`. Does the order you see say that the timing filter is outside? What would you have to know to be sure?
5. Think, and write two lines. After a million different client addresses have sent one request each, what does `RushLimitFilter` hold in memory, and what is one way to stop it growing?

**Done when:** a POST outside the opening hours gets 503 with the two times; eight orders in a row give five 201 and three 429; a menu request is never refused by the limit; and every request, refused ones included, has its `>>` and `<<` lines in the log.

**Still wrong:** the counts live in the memory of one running Lunchbox, so a restart forgets them, and two copies would each count for themselves (chapter 11); a client is an address, not a person, so a whole school behind one address shares one limit (chapter 9 adds log-in, and then you can count per user); no test checks that the limit and the hours work (chapter 10); the log lines are `System.out.println`, with no levels and no time stamps (chapter 12); and nobody sees a graph of the refusals during a rush (chapter 12).
:::

## The whole picture
{id=ch8-whole kind=end}

::: whole
Lunchbox needed code that runs for many requests, and not only inside one controller method. A request does not go from the network straight to a controller. It goes through a **filter chain**: the filters of one request, in a fixed order, one inside the next.
Each filter is given an object that stands for the rest of the chain. Calling it passes the request on, and not calling it stops the request. The code before the call runs on the way in and the code after it runs on the way out, because the calls are nested, and a call returns only when everything inside it has finished.
An outer layer therefore sees the final status of everything inside it, including a request that an inner layer stopped.

A **filter**, in the servlet standard, is an object that the servlet container calls around a request, with the request, the response and the chain. In Spring Boot a filter is a bean, for example a class that extends `OncePerRequestFilter`. Boot adds every such bean to the chain of the embedded Tomcat for all paths, and
`@Order` sets its place: a smaller number stands further out. A filter stands outside Spring's router, the `DispatcherServlet`, which is the last link of the chain. It sees the request and the response, but not the handler method, and an exception thrown in a filter is not answered by the `@RestControllerAdvice`: the client receives Spring Boot's plain 500.
`TimingFilter` uses this place to write one line before the request goes in and one line, with the status and the milliseconds, after it comes out.

An **interceptor** is a layer inside the router. After the router has found the handler method, and before the method runs, `preHandle` of each registered `HandlerInterceptor` is called with the request, the response and the handler. It passes on by returning `true`, and it stops by throwing an exception, which `ApiErrors` answers like any other.
Interceptors are registered, for chosen path patterns, in a `WebMvcConfigurer`. An interceptor that is only a component is never called. `HoursInterceptor` refuses a POST to `/orders` outside the opening hours with the status 503. A third kind of hook, an aspect, wraps any method of any bean, and chapter 12 returns to it.

A **rate limit** says how many requests one client may send in a period of time, and a request over the limit is refused, with the status 429 Too Many Requests. A **fixed window** is a way to count: each client has a counter that begins at its first request, counts for a fixed number of seconds, and starts again at 0 when they are over.
`RushLimitFilter` keeps one counter for each client address in a map, and `synchronized` makes the counting safe when many request threads arrive together. It writes the 429 itself. It stands inside the logging filter, so a refused request is still logged. If the order were the other way round, a refused request would stop before
the logging filter and leave no line.

The result is Lunchbox 0.8. A POST to `/orders` outside 12:40 to 13:00 gets a 503. Eight orders in a row from one address get five 201 and three 429, and the table holds five orders. Every request, the refused ones too, has its two lines in the log.
:::

## Reference
{id=ch8-ref kind=end}

::: reference Chapter 8, for looking up
**The chain of Lunchbox 0.8, from the outside to the middle.** The numbers count our layers only: Spring Boot's own filters stand further out still (8.1).

| # | Layer | Kind | Put in the chain by | Stops a request by | Is its exception answered by `ApiErrors`? |
|---|---|---|---|---|---|
| 1 | `TimingFilter` | filter (Tomcat) | `@Component`, `@Order(1)` | not calling `chain.doFilter` | no |
| 2 | `RushLimitFilter` | filter (Tomcat) | `@Component`, `@Order(2)` | writing 429, then `return` | no |
| 3 | the router | `DispatcherServlet` | Spring Boot | | |
| 4 | `HoursInterceptor` | interceptor (Spring MVC) | `addInterceptors` of a `WebMvcConfigurer` | throwing `CanteenClosedException` | yes |
| 5 | `OrderController` | the middle | | | |

**Spring and Java**

| Name | Put it on | Meaning |
|---|---|---|
| `extends OncePerRequestFilter` | a class | a filter: fill in `doFilterInternal(request, response, chain)` |
| `chain.doFilter(request, response)` | inside a filter | pass on: the rest of the chain runs, and the call returns when it has finished |
| `@Order(n)` | a filter | its place in the chain: a smaller number is further out |
| `implements HandlerInterceptor` | a class | an interceptor: write `preHandle(request, response, handler)`, which returns `true` to pass on |
| `implements WebMvcConfigurer` | a class | write `addInterceptors(registry)`; `registry.addInterceptor(x).addPathPatterns("/orders/**")` registers `x` |
| `LocalTime.parse("12:40")`, `LocalTime.now()` | | a time of day from text, and from the clock; `isBefore` compares |
| `synchronized` | a method | one thread at a time may be inside this method of this object |
| `HttpStatus.SERVICE_UNAVAILABLE`, `HttpStatus.TOO_MANY_REQUESTS` | | the statuses 503 and 429 (`.value()` gives the number) |

**Settings**

| Setting | Meaning |
|---|---|
| `lunchbox.hours.opens=12:40`, `lunchbox.hours.closes=13:00` | a POST to `/orders` is accepted from `opens` up to, but not including, `closes` |
| `lunchbox.rush.limit=5`, `lunchbox.rush.seconds=10` | at most 5 requests from one client address in a window of 10 seconds |
| `--logging.level.org.springframework.boot.web.servlet=DEBUG` | Spring Boot prints the line `Mapping filters` with the order of the chain |

**What you see, and what it means**

| You see | Meaning | Fix |
|---|---|---|
| `Content-Length: 0`, status 200, and the controller did not run | a filter did not call `chain.doFilter` | add the call |
| status 500, `"error":"Internal Server Error"`, and a stack trace from your filter | an exception was thrown in a filter, outside the router, so `ApiErrors` never saw it | throw in an interceptor or a controller, or write the answer in the filter |
| a rule that never applies, and no message | an interceptor that is a bean but was not registered | add it in `addInterceptors` |
| 429 for the menu too | the limit counts every request of the address | pass on non-POST requests before counting |
| refused requests missing from the log of `TimingFilter` | the refusing layer stands outside the logging layer | give the logging filter the smaller `@Order` number |
| 503 for every order you test | the clock is outside `lunchbox.hours` | start with `--lunchbox.hours.opens=00:00 --lunchbox.hours.closes=23:59`, or use the `dev` profile of project item 3 |
:::

## Practice paper
{id=ch8-paper kind=end}

::: paper Chapter 8 · 30 marks · 45 minutes
**Q1. (5 marks)** A chain has three layers, in this order: `A` (prints `A in`, passes on, then prints `A out`), `B` (prints `B in` and stops the request) and `C` (prints `C in`, passes on, then prints `C out`). After them comes the handler, which prints `handler`. Which lines are printed, in order? Say why `A out` is printed.

::: fold Model answer and marking
`A in`, `B in`, `A out` (3). `A` called `chain.pass`, and that call returns when `B` returns, even though `B` did not pass on (1). So the code of `A` after the call runs (1). `C` and the handler are never reached because they stand inside `B`.
:::

**Q2. (4 marks)** Lunchbox allows 6 requests per client in each window of 10 seconds. A client sends 15 requests in the first 4 seconds, waits until its window is over, and then sends 4 more. How many requests get 429? Show how you counted.

::: fold Model answer and marking
First window: 15 requests, and 6 pass, so 15 - 6 = {= 15-6 =} are refused (2). The waiting ends the window, so the next request starts a new window with the count 0 (1). The 4 further requests are all within 6, so {= max(0, 4-6) =} are refused (1). Total: {= (15-6) + max(0, 4-6) =}.
:::

**Q3. (6 marks)** Write a filter `PathFilter` that prints the path of every request (`request.getRequestURI()`) and then lets the request go on. Say what must be done so that Spring Boot uses it, and what would happen to every request if you left out the call that passes on.

::: fold Model answer and marking
`@Component public class PathFilter extends OncePerRequestFilter { @Override protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response, FilterChain chain) throws ServletException, IOException { System.out.println(request.getRequestURI()); chain.doFilter(request, response); } }` (4: `extends OncePerRequestFilter` 1, the method with its three parameters 1, the print 1, the call `chain.doFilter(request, response)` 1).
Nothing more is needed: Spring Boot adds every bean that is a filter to the chain, and `@Component` makes it a bean (1). Without `chain.doFilter` the request is stopped: no controller runs, and the client gets an empty 200 (1).
:::

**Q4. (5 marks)** For each job, say whether a filter or an interceptor fits better, and give one reason. (a) Log the time of every request. (b) Refuse a POST to `/orders` outside the opening hours, with the JSON error of `ApiErrors`. (c) Print which controller method is about to run.

::: fold Model answer and marking
(a) A filter (1): it stands outside everything, so its time includes all the work, and it sees every path (1). (b) An interceptor (1): it stands inside the router, so the exception it throws is answered by `ApiErrors` (1). (c) An interceptor: it is given the handler, and a filter is not (1).
:::

**Q5. (4 marks)** In a copy of Lunchbox, the check of the opening hours is written as a filter that throws `CanteenClosedException`. A POST arrives at a closed time. What status does the client get, and why is it not 503? Give one way to get the 503.

::: fold Model answer and marking
500, "Internal Server Error" (1). A filter stands outside the router, and `ApiErrors` is part of the router's work, so it never sees the exception (2). One way: throw the exception in an interceptor or a controller instead, or let the filter set the status 503 and write the answer itself (1).
:::

**Q6. (6 marks)** `RushLimitFilter` has `@Order(1)` and `TimingFilter` has `@Order(2)`. The limit is 5, and one client sends 8 requests in one window. How many requests get a `<<` line in the log of `TimingFilter`, and why? Which filter would you move, and what does the move give the canteen?

::: fold Model answer and marking
{= min(8, 5) =} requests (2). The 3 refused requests are stopped by `RushLimitFilter`, which stands outside, before they reach `TimingFilter` (2). Give `TimingFilter` the smaller number, so that it stands outside (1). Then it logs all 8 requests, with the status 429 on the last 3, and the canteen can see a flood in its log (1).
:::
:::

## Cheat sheet
{id=ch8-cheat kind=end}

::: cheat Chapter 8 on one page
**The picture:** layers, one inside the next. A request goes in from the outside to the controller, and the answer comes out through the same layers, backwards. A layer passes on, or stops, and the layers inside a stopper never see the request. The outer layers do.

**Filter** (outside the router; gets the request and the response, not the handler): `@Component @Order(n) class X extends OncePerRequestFilter`, with `protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response, FilterChain chain) throws ServletException, IOException`.
Before `chain.doFilter(request, response)`: on the way in. After it: on the way out. Not calling it: stop.

**Interceptor** (inside the router, knows the handler): `@Component class X implements HandlerInterceptor`, with `preHandle(request, response, handler)`: `return true` passes on, `throw` stops and `ApiErrors` answers.
**Register it:** `@Component class C implements WebMvcConfigurer`, with `addInterceptors(registry)`: `registry.addInterceptor(x).addPathPatterns("/orders/**")`.

**Rate limit, fixed window:** one `Window(start, count)` for each client address in a `Map`. No window, or it began at least `seconds` seconds ago (a setting, `lunchbox.rush.seconds`): new window at 0. Add 1. Count above the limit: status 429, write the text, `return`. `synchronized` on the counting method.

**Order:** `@Order(1)` stands outside `@Order(2)`. The layer that logs stands outside the layer that refuses.

**Statuses:** 503 Service Unavailable (the canteen is closed, try later), 429 Too Many Requests (this client is too fast).

**Never:** forget `chain.doFilter` in a filter that should pass on. Throw in a filter and expect `ApiErrors` to answer. Leave an interceptor unregistered. Put the refusing layer outside the logging layer.

**Traps seen:** an empty 200 means a filter did not pass on; a filter's exception gives a plain 500; an unregistered interceptor gives no error and no effect; the limit counted the menu too; the opening minute is open and the closing minute is closed.
:::
