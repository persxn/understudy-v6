+++
num = 5
title = "Designing the API"
promise = "After this chapter you can keep many orders in memory with a List and a Map, read the angle brackets in types like List<Receipt>, and design the addresses of an API the way public APIs do: a noun in the address, the HTTP method as the action, and the right status code for every outcome."
time = "90 minutes"
+++

::: open
**The story so far.** Lunchbox 0.4 takes an order, checks it, and answers `201` with a receipt and a `Location`
header such as `/orders/101`. Then it forgets the order. Ask for that address and the answer is `404`.

The canteen counter needs all of today's orders in one place. Asha needs to look at *her* order, and to cancel it. This
chapter gives Lunchbox a memory (a short one: it is lost when the program stops) and decides which addresses and which
HTTP methods let people use it.

**The one picture of this chapter: a grid.** The addresses of an API go down the side. The HTTP methods go across the
top. Each cell is either one handler method with its status codes, or a grey `405`: "this address does not offer that
HTTP method." Each section fills in some cells.

::: svg caption="The grid of Lunchbox 0.5. Green cells are answered; the grey cells answer 405. 5.1 fills GET /orders. 5.2 fills GET on one order. 5.3 fills DELETE and explains why the grey cells are grey. POST /orders was built in chapter 4."
<svg viewBox="0 0 360 236" role="img" aria-label="A grid. Rows: the address /orders and the address of one order. Columns: GET, POST, DELETE. For /orders: GET answers 200, POST answers 201, DELETE is not offered (405). For one order: GET answers 200 or 404, POST is not offered (405), DELETE answers 204 or 404.">
<g font-size="12">
<rect x="104" y="8" width="76" height="30" rx="6" fill="#ffe066" stroke="#141414" stroke-width="2.5"/>
<text x="142" y="28" text-anchor="middle" font-weight="800" style="fill:#141414">GET</text>
<rect x="184" y="8" width="76" height="30" rx="6" fill="#ffe066" stroke="#141414" stroke-width="2.5"/>
<text x="222" y="28" text-anchor="middle" font-weight="800" style="fill:#141414">POST</text>
<rect x="264" y="8" width="76" height="30" rx="6" fill="#ffe066" stroke="#141414" stroke-width="2.5"/>
<text x="302" y="28" text-anchor="middle" font-weight="800" style="fill:#141414">DELETE</text>
<text x="8" y="84" font-size="11.5" font-weight="800" class="mono">/orders</text>
<text x="8" y="162" font-size="11.5" font-weight="800" class="mono">/orders/&#123;id&#125;</text>
<rect x="104" y="46" width="76" height="70" rx="6" fill="#63e6be" stroke="#141414" stroke-width="2.5"/>
<text x="142" y="76" text-anchor="middle" font-weight="800" font-size="15" style="fill:#141414">200</text>
<text x="142" y="98" text-anchor="middle" font-size="11" style="fill:#141414">5.1: all</text>
<rect x="184" y="46" width="76" height="70" rx="6" fill="#63e6be" stroke="#141414" stroke-width="2.5"/>
<text x="222" y="76" text-anchor="middle" font-weight="800" font-size="15" style="fill:#141414">201</text>
<text x="222" y="98" text-anchor="middle" font-size="11" style="fill:#141414">ch. 4: place</text>
<rect x="264" y="46" width="76" height="70" rx="6" fill="#dee2e6" stroke="#141414" stroke-width="2.5"/>
<text x="302" y="76" text-anchor="middle" font-weight="800" font-size="15" style="fill:#141414">405</text>
<text x="302" y="98" text-anchor="middle" font-size="11" style="fill:#141414">5.3: on purpose</text>
<rect x="104" y="124" width="76" height="70" rx="6" fill="#63e6be" stroke="#141414" stroke-width="2.5"/>
<text x="142" y="154" text-anchor="middle" font-weight="800" font-size="14" style="fill:#141414">200 / 404</text>
<text x="142" y="176" text-anchor="middle" font-size="11" style="fill:#141414">5.2: one</text>
<rect x="184" y="124" width="76" height="70" rx="6" fill="#dee2e6" stroke="#141414" stroke-width="2.5"/>
<text x="222" y="154" text-anchor="middle" font-weight="800" font-size="15" style="fill:#141414">405</text>
<text x="222" y="176" text-anchor="middle" font-size="11" style="fill:#141414">not offered</text>
<rect x="264" y="124" width="76" height="70" rx="6" fill="#63e6be" stroke="#141414" stroke-width="2.5"/>
<text x="302" y="154" text-anchor="middle" font-weight="800" font-size="14" style="fill:#141414">204 / 404</text>
<text x="302" y="176" text-anchor="middle" font-size="11" style="fill:#141414">5.3: cancel</text>
<rect x="104" y="210" width="14" height="14" rx="3" fill="#63e6be" stroke="#141414" stroke-width="2"/>
<text x="124" y="222" font-size="11">answered</text>
<rect x="190" y="210" width="14" height="14" rx="3" fill="#dee2e6" stroke="#141414" stroke-width="2"/>
<text x="210" y="222" font-size="11">405: not offered</text>
</g>
</svg>
:::

A note on words. In this chapter, "method" alone means a Java method, such as `save`. The HTTP kind is always written
"HTTP method" (`GET`, `POST`, `DELETE`).

::: readiness
Can you make an array longer after you have created it? || No. An array's length is fixed when it is made. 5.1 shows what to do instead. || lists
Can you say what `Map<String, Integer>` means, and what `get` returns for a missing map key? || A map from text to whole numbers; `get` returns `null` for a missing key. If not sure, read 5.2. || maps
Can you say why `POST /cancelOrder?id=7` is a poor design, and what a good one looks like? || The action is in the address. A good design is `DELETE /orders/7`. If not sure, read 5.3. || design
Which status code means "done, and there is nothing to send back"? || 204 (5.3). || design
:::
:::

## 5.1 Lists: an array that grows
{id=lists teaches=list,generics needs=array,record,json,controller,component,interface,exception time=30 code=generics code_glosses=threads}

::: already
Can you write `List<Receipt> orders = new ArrayList<>();`, add to it, read from it, and say what the part in angle
brackets does? Then [skip to 5.2](#maps).
:::

::: question
Lunchbox 0.4 numbers every order and answers with a receipt. Then it forgets the order. The canteen counter wants the
opposite: every order placed so far, in one place. The number of orders is different on every day, and the program
cannot know it when it starts.

Where do the orders live, and how does `GET /orders` hand them over?
:::

::: breath
A `List` is an array that makes room for itself: you `add` to the end, and it grows. The angle brackets say what the
list holds, so `List<Receipt>` is a list of receipts, and Java refuses anything else.
:::

::: build
**Step 1: what an array costs when it must grow.** An array keeps the length it was made with. To add a fourth name to
an array of three, make a longer array and copy the names across. The second half of this program does the same job
with a list:

::: piece Piece 24: an array copied, and a list that grows
::: code code/ch5/c1/Growing.java title=Growing.java
:::

::: steps
`String[] longer = new String[names.length + 1];` | A new array, one place longer. The old array cannot be stretched.
`for (int i = 0; …) { longer[i] = names[i]; }` | Copy every name. This is the work we would repeat for every new order.
`List<String> list = new ArrayList<>();` | A new, empty list of text. `ArrayList` is the class we build. `List` is the type we talk to (3.2: we name the interface, not the class).
`list.add("Asha");` | Put an item at the end. No length to give, no copy to write.
`list.size()` and `list.get(i)` | `size()` counts the items, like `array.length`. `get(i)` reads place `i`, like `array[i]`. Places count from 0, as in an array.
`list.remove("Ravi");` | Take an item out. The items after it move one place down.
`for (String name : list)` | The `for` loop you know from arrays, with the same shape.
:::
:::

::: run ch5-c1-growing
:::

Printing a list gives `[Asha, Ravi, Meera, Kabir]`, with square brackets and commas. Java wrote that text for us.

**Step 2: the angle brackets.** We wrote `List<String>`. The part in angle brackets is the kind of item the list holds.
It matters in the next line: `names.get(0)` gives back a `String`, so `first.length()` is allowed.

::: piece Piece 25: what the angle brackets promise
::: code code/ch5/c1/Brackets.java title=Brackets.java
:::

::: steps
`List<String> names` | A list whose items are all `String`.
`String first = names.get(0);` | `get` returns a `String`, so it goes straight into a `String` variable. Nothing to convert.
`List<Integer> prices` | A list of whole numbers. The angle brackets take an object type, not `int`. A list keeps *objects* inside, and `int` is not an object (from your school Java: `int`, `double` and `char` are plain values). Each plain type has an object twin: `Integer` for `int`, `Double` for `double`.
`prices.add(30);` | Java turns the plain `30` into an `Integer` for us when it goes in, and back into an `int` when it comes out (`for (int price : prices)`).
:::
:::

::: run ch5-c1-brackets
:::

**Step 3: Lunchbox keeps its orders.** Now the real thing. Orders are `Receipt` records (4.1), so the store holds
`List<Receipt>`. The same change turns the array in `OrderRequest` into a list, and the same loop in `OrderService` keeps
working. Six files change below. `OrderStore` is new, and `OrderController` uses it. The menu changes only to match: like
the orders, it can grow, so it is a list too. Its JSON stays the same.

::: piece Piece 26: Lunchbox remembers orders
::: try
goal: Give Lunchbox a place to keep orders. Write a class `OrderStore` with a `List<Receipt>`, a `save` method and an `all` method. Add `GET /orders`, which returns every saved receipt, and make `POST /orders` save its receipt.
expect: After two good `POST /orders`, `curl http://localhost:8080/orders` answers with a JSON array of two receipts.
hint: `OrderStore` is a Spring bean (3.4): put `@Component` on it, and ask for it in the constructor of `OrderController`.
hint: A method that returns `List<Receipt>` becomes a JSON array (2.5), with `@GetMapping("/orders")` on it.
hint: In `place`, call `orderStore.save(receipt)` just before returning the `201`.
:::

::: code code/ch5/s1/src/main/java/com/example/lunchbox/OrderStore.java title=OrderStore.java
:::
::: code code/ch5/s1/src/main/java/com/example/lunchbox/OrderController.java title=OrderController.java from=code/ch4/s3/src/main/java/com/example/lunchbox/OrderController.java
:::
::: code code/ch5/s1/src/main/java/com/example/lunchbox/OrderRequest.java title=OrderRequest.java from=code/ch4/s3/src/main/java/com/example/lunchbox/OrderRequest.java
:::
::: code code/ch5/s1/src/main/java/com/example/lunchbox/OrderService.java title=OrderService.java from=code/ch4/s3/src/main/java/com/example/lunchbox/OrderService.java
:::
::: code code/ch5/s1/src/main/java/com/example/lunchbox/MenuService.java title=MenuService.java from=code/ch4/s3/src/main/java/com/example/lunchbox/MenuService.java
:::
::: code code/ch5/s1/src/main/java/com/example/lunchbox/MenuController.java title=MenuController.java from=code/ch4/s3/src/main/java/com/example/lunchbox/MenuController.java
:::

::: steps
`private final List<Receipt> orders = new ArrayList<>();` | The orders, in the order they arrived. `final` means the variable always points at this one list; the items in the list still change. The empty `<>` means "the same type as on the left", so `Receipt` is not written twice.
`public synchronized void save(Receipt receipt)` | `synchronized` is a word in front of a method. It means: only one request at a time may run any `synchronized` method of this object. A second request waits until the first one has finished. `all()` is `synchronized` too.
`orders.add(receipt);` | Why wait? Tomcat runs each request on its own worker (4.2). Two workers that `add` at the same moment can damage a list. `AtomicInteger` solved the same trouble for one number. Chapter 13 shows the damage happening.
`return new ArrayList<>(orders);` | `new ArrayList<>(orders)` builds a new list with the same items: a *copy*. While one request writes its reply, another may add to `orders`, and a list that changes while it is being read can fail. `all()` is `synchronized`, so no `save` runs while the copy is made. After that, only this request holds the copy, so it cannot change.
`@GetMapping("/orders") public List<Receipt> all()` | The new `GET /orders`. Jackson writes a `List` as a JSON array, as it did for an array.
`orderStore.save(receipt);` | The one new line in `place`: keep the receipt before answering.
`@NotEmpty List<@Valid OrderLine> lines` | `lines` is now a list. Before (chapter 4): `@NotEmpty @Valid OrderLine[] lines`. After: `@Valid` moves *inside* the angle brackets, in front of `OrderLine`. It means: the rules are checked for every `OrderLine` in the list.
`total(List<OrderLine> lines)` | Only the type changed. The `for` loop is the same as for the array.
`List<Dish> menu()` | Only to match the orders: a menu can grow, so it is a list too. It builds the list with `add`, so there is no length to count. The JSON is the same.
:::
:::

Start Lunchbox. Ask for the menu, place two orders, send one that breaks a rule, then ask for all orders:

::: run ch5-s1-run show=steps
:::

Four things to read:

- `/menu` prints **the same JSON as in chapter 4**. Jackson writes an array and a list the same way, so the phone
  cannot tell which one we use.
- After two orders, `GET /orders` answers with an array of two receipts: **{= grab("ch5-s1-run", r"total.:(\d+)", 1) =}** and
  **{= grab("ch5-s1-run", r"total.:(\d+)", 2) =}** are the totals of Asha's and Ravi's orders.
- The rules still work: the order with quantity 0 is refused with `lines[0].quantity`, as in chapter 4.
- The last request asks for `/orders/101`, the address in the `Location` header. It still answers 404. 5.2 fixes that.

The warning about `@Valid` on an array (`HV000271`, 4.3) is gone. This server's log holds
**{= out("ch5-s1-run", "server").count("HV000271") =}** of them.

::: analogy
An array is a printed form with exactly three lines: to add a fourth name you print a new form and copy everything. A
list is a notebook: you write the next name at the bottom, and if you cross one out, the names below move up.
**Where it stops being true:** a notebook never has to be copied. A list keeps an array inside, and sometimes it makes a
bigger one and copies (see "Under the hood").
:::
:::

::: names
::: define list
term: List
plain: An ordered series of items that grows and shrinks as you `add` and `remove`. You read an item by its place, counting from 0.
textbook: A list is an ordered sequence that allows duplicates and gives access to its items by position. In Java it is the `List` interface in `java.util`; `ArrayList` is the usual implementation, which keeps the items in an array that it replaces by a larger one when it is full.
letters: *Array* is the fixed-length kind; a list has no `[ ]` and no `.length`.
read: "a list of Receipt"; `ArrayList` is read "array list".
confused: Not the same as an array. An array has a fixed length and special syntax; a list is an object with methods (`add`, `get`, `size`).
:::

::: define generics
term: Generics (type argument)
plain: Writing a type in angle brackets after a class name to say what kind of item it holds: `List<Receipt>` is a list of receipts. Java then refuses any other kind.
textbook: Generics let a class be written once with a type parameter (`E` in `List<E>`) and used with different type arguments (`List<String>`, `List<Receipt>`). The compiler checks every use, so the program needs no casts and a wrong item is a compile-time error.
letters: The letter in the class's own code (`E`, `T`) is the *type parameter*; the type you write in angle brackets is the *type argument*.
read: `List<Receipt>` is read "list of Receipt".
confused: Not the same as the `<` and `>` of comparison, and not like HTML tags. The check happens when the program is compiled, not when it runs.
:::
:::

::: watch
**Who is who:** **Router** is Spring's `DispatcherServlet` (2.3). The lane **OrderStore** is the bean from this section.
Order numbers 101 and 102 are the ones in the real run above.

::: seq title="Two orders, then GET /orders"
lanes: curl | Router | OrderController | OrderStore
curl -> Router: POST /orders (Asha) // Same as chapter 4 so far.
Router -> OrderController: place(request) // After the checks of 4.3.
OrderController -> OrderStore: save(Receipt 101) // The one new line.
@ OrderStore: orders = [101] // add puts it at the end.
OrderController -> curl: 201 + receipt // The reply is as before.
curl -> Router: POST /orders (Ravi) // The second order.
OrderController -> OrderStore: save(Receipt 102) // 102 goes after 101.
@ OrderStore: orders = [101, 102] // The list grew; nothing was copied by us.
curl -> Router: GET /orders // A different HTTP method on the same address.
Router -> OrderController: all() // Matches @GetMapping("/orders").
OrderController -> OrderStore: all() // Gets a copy of the list.
OrderController -> curl: 200 + JSON array of two receipts // Jackson turns the List into JSON.
:::
:::

::: why
**Why a list and not a bigger array?** We would have to guess the size. Too small and orders do not fit. Too large
and we waste memory. A list needs no guess.

**Why `List` on the left and `ArrayList` on the right?** The rest of the code only needs "something that behaves like
a list". Naming the interface (3.2) means we can swap `ArrayList` for another list class by changing one word, and
nothing else notices.

**Why do the angle brackets exist?** Without them Java does not know what is inside. Older Java lists held plain `Object`
and every reader had to convert each item by hand. A wrong item was found only when the program ran, maybe weeks
later. With `List<Receipt>` the compiler checks every `add` and every `get`. The mistake is found at the first
compile, before any user. (See "When it goes wrong" for the real messages.)

**Why does `all()` return a copy?** Jackson reads the list slowly, item by item, while it writes the reply. If another
request adds an order during that time, the list changes while Jackson reads it, and the reply can fail. A copy cannot
change, because only this request holds it. `all()` is `synchronized`, so the copy is made while no `save` runs. It costs
one copying pass, which is cheap for a canteen.

**Why `synchronized`?** Without it two requests could `add` at the same moment. A list updates several internal
fields to add one item, and two overlapping updates can leave them inconsistent. `synchronized` lets only one
request at a time run a `synchronized` method of the store. The price: requests wait for each other here. For a store this small that is fine.
:::

::: example id=ex-copies kind=array-copies title="How much copying does an array cost?"
var: n = 3 | 1..20
var: k = 4 | 1..10
ask: An array holds {n} receipts and is full. Then {k} more orders arrive, one at a time. Each time, we make an array one place longer and copy every receipt into it. How many receipts are copied in all?
step: First new order: the array holds {n} receipts, so {n} are copied. | We copy every receipt that is already there.
step: Second new order: the array now holds {= n+1 =} receipts, so {= n+1 =} are copied. | Every new array is one place longer than the last.
step: So the copies are {n}, {= n+1 =}, and so on, up to {= n+k-1 =} for order number {k}. | One term for each new order. The last array copied has {n} + {k} - 1 receipts.
step: Add the terms: {= sum(seq(n, n+k-1, 1)) =}. | The total work is the sum of all the copies.
final: {= sum(seq(n, n+k-1, 1)) =} receipts are copied.
practice: A made-up array holds **{n} receipts** and is full. **{k} more orders** arrive, one at a time. Each time the array is copied into a new array one place longer. How many receipts are copied in all?
try: n = 1..30, k = 1..12
start: n = 5, k = 3
answer: sum(seq(n, n+k-1, 1))
mistake: n*k => That counts the same number of receipts for every new order. But the new array is one place longer each time, so each copy is bigger than the one before.
hint: Write down how many receipts are copied for the first new order, then for the second.
hint: The first copy moves {n} receipts. The second moves one more. Add them all.
:::

::: turn
::: q from=ex-copies
:::

::: q type=choice kind=array-copies
q: An array holds 10 receipts and is full. One more order arrives. How many receipts are copied into the new, longer array?
choice: 10
choice: 11
choice: 1
answer: 1
hint: Which receipts have to be copied: the old ones, or the new one?
hint: The new receipt is put straight into the new array. It is not copied from anywhere.
solution: The 10 receipts that were already there are copied, and the new one is put into its place afterwards. So 10 are copied.
:::

::: q type=number kind=array-copies
q: An array holds 4 receipts and is full. Two more orders arrive, one at a time, and each time the array is copied into a new array one place longer. How many receipts are copied in all?
answer: =4+5
mistake: 8 => That counts 4 copies twice. The second new array is one place longer, so 5 receipts are copied the second time.
hint: The first new order copies the 4 receipts that are there.
hint: The second new order copies 4 + 1 receipts.
solution: First 4 are copied, then 5: together 9.
:::
:::

::: change
**Ask for the orders before anyone has ordered.** Start Lunchbox and send `GET /orders` straight away:

::: run ch5-s1-empty show=steps
:::

An empty list is written `[]`, and the status is `200`. The collection of orders exists; it holds no items yet. (5.3
says why this is not a `404`.)
:::

::: wrong
::: trap
**An item of the wrong type.** The list was declared `List<String>`, and the program adds the number 42:

::: run ch5-c1-wrong show=steps step=1
:::

Java refuses to *compile* the program. The message says `no suitable method found for add(int)`: the list has an
`add(String)`, and `int cannot be converted to String`. A `List<Receipt>` cannot be given a `Dish` by mistake either.
:::

::: trap
**No angle brackets at all.** The list is declared as plain `List`, so Java cannot know what is inside, and treats
every item as an `Object`:

::: run ch5-c1-wrong show=steps step=2
:::

The warning talks about the *raw type* `List`: a list written without angle brackets. The real error is
`incompatible types: Object cannot be converted to String`. Always write the brackets.
:::

::: trap
**A place that does not exist.** A list of three items has places 0, 1 and 2. Asking for place 3 is an error at run time:

::: run ch5-c1-outside show=steps
:::

`IndexOutOfBoundsException` says the place and the size, which is enough to find the mistake. It is the list's version
of an array's `ArrayIndexOutOfBoundsException`. Spring would turn it into a 500.
:::
:::

::: real
Write `Growing.java` yourself with three names of your own. Add a fourth, remove the first, and print the list after
each step. Then change `List<String>` to `List<Integer>` and see which line the compiler refuses first.
:::

::: hood How an ArrayList grows
An `ArrayList` keeps an ordinary array inside it, and the array is usually longer than the number of items. `add`
puts the item in the next free place, which is cheap. Only when the array is full does the list make a bigger array
(about one and a half times as long), copy the items once, and carry on. Copying becomes rare, instead of happening on
every `add` as in our array program.

Adding at the *end* is cheap. Removing or adding at the *front* is not: every item behind it must move one place. That
is why `remove("Ravi")` in the run above moved Meera and Kabir.

Angle brackets are also forgotten at run time. Java checks them while compiling and then removes them from the compiled
program. So at run time `List<String>` and `List<Receipt>` are the same class.
:::

::: keep
- A **list** is an array that grows: `add`, `get(i)`, `size()`, `remove`. Places count from 0. `new ArrayList<>()` builds one; the type to talk to is `List`.
- **Generics**: the angle brackets name the kind of item. `List<Receipt>` takes and returns `Receipt` only; a wrong item is a compile error. Use `Integer`, not `int`, inside them.
- `GET /orders` returns a `List<Receipt>` as a JSON array. The store returns a copy and its methods are `synchronized`, because requests run at the same time.

::: cards
What is the difference between an array and a `List`? || An array has a fixed length. A `List` grows and shrinks with `add` and `remove`.
What do the angle brackets in `List<Receipt>` say? || That every item is a `Receipt`. Java refuses anything else when compiling.
Why `List<Integer>` and not `List<int>`? || A list holds objects, and `int` is not one. `Integer` is the object twin of `int`.
What does `new ArrayList<>()` mean with the empty angle brackets? || Build a list of the same type as the variable on the left.
What does `names.get(3)` do on a list of three items? || It throws `IndexOutOfBoundsException`: the places are 0, 1 and 2.
Why does `OrderStore.all()` return a copy? || The reply is written while other requests may add orders; a copy cannot change under the reader.
:::
:::

## 5.2 Maps: finding one order
{id=maps teaches=map,path-variable needs=list,generics,controller,handler-method,exception,problem-detail time=30}

::: already
Can you write `Map<Integer, Receipt>`, say what `get` returns for a missing map key, and write
`@GetMapping("/orders/{id}")` with `@PathVariable`? Then [skip to 5.3](#design).
:::

::: question
The `201` reply of Lunchbox says `Location: /orders/101`, and when Asha's phone asks for that address it gets a `404`
(the last request of the run above). The phone should get her receipt back.

With a list, finding order 101 means looking at the receipts one by one until the `id` matches. How much work is that on
a busy day? Is there a shape that finds an order without looking at the others? And how does the `101` in the address
reach a Java method?
:::

::: breath
A `Map` stores pairs: a **map key** (the order number; we also say just *key*) and the **value** it leads to (the receipt). Give it a key and
you get the value back at once, without looping. A `{id}` in an address is a hole that `@PathVariable` fills into a
method parameter.
:::

::: build
**Step 1: a map of prices.** The kitchen already knows one pair: a dish name and its price. Here it is as a `Map`:

::: piece Piece 27: a map of prices
::: code code/ch5/c2/Maps.java title=Maps.java
:::

::: steps
`Map<String, Integer> prices` | Two types in the angle brackets. The first is the type of the **map key** (`String`: the dish name). The second is the type of the **value** (`Integer`: the price).
`new HashMap<>()` | `HashMap` is the class we build. `Map` is the type we talk to, as `List` and `ArrayList` in 5.1 (3.2: we name the interface, not the class).
`prices.put("Idli", 30);` | Store a pair. The map key goes first.
`prices.get("Dosa")` | Give the map key, get its value. No loop.
`prices.get("Pizza")` | There is no such map key, so the answer is `null`: "nothing here".
`prices.containsKey("Vada")` | Ask whether a map key is present. Answers `true` or `false`.
`prices.put("Dosa", 45);` | Putting an existing map key *replaces* its value. A map never holds the same key twice, so `size()` did not grow.
:::
:::

::: run ch5-c2-maps
:::

Two things to see. A missing map key gives **`null`**, not an error. And the first line shows that a `HashMap` prints its
pairs in an order of its own, not the order we put them in.

**Step 2: why not just loop over a list?** The same 600 receipts, once in a list and once in a map. We look for the
last one:

::: piece Piece 28: a list against a map
::: code code/ch5/c2/Lookup.java title=Lookup.java
:::

::: steps
`Map<Integer, Receipt> map` | The order number is the map key, so `id` goes first and `Receipt` second.
`list.add(receipt); map.put(id, receipt);` | The same 600 receipts go into both. `id` is an `int`; Java turns it into an `Integer` for the map key, as in 5.1.
`for (Receipt receipt : list) { comparisons++; … break; }` | The search loop: look at one receipt at a time and stop at the first match. `comparisons` counts how many were looked at.
`map.get(wanted)` | One call, no loop.
:::
:::

::: run ch5-c2-lookup
:::

The list needed **{= grab("ch5-c2-lookup", r"after (\d+) comparisons", 0) =}** comparisons for the last receipt. The map needed
no loop. Why can a map jump straight to the answer?

**The picture: shelves.** A map keeps its pairs on numbered shelves. The map key decides the shelf. The same map key
always gives the same shelf. So to find a key you look at one shelf only, whatever the number of pairs. To choose the shelf, Java first turns any
key into a number. For an `Integer` key, that number is the value itself (a `String` key gets a number worked out from
its letters). A new `HashMap` has 16 shelves, and the shelf is "that number divided by 16, remainder":

::: example id=ex-shelf kind=shelf title="Which shelf holds an order?"
var: id = 101 | 100..999
ask: A new `HashMap` has 16 shelves, numbered 0 to 15. An order with map key {id} goes on the shelf given by "the key divided by 16, remainder". Which shelf is that?
step: Divide {id} by 16. 16 fits {= floor(id/16) =} times, because 16 × {= floor(id/16) =} = {= 16*floor(id/16) =}. | The whole part of the division is thrown away.
step: The remainder is {id} − {= 16*floor(id/16) =} = {= id % 16 =}. | A remainder is always from 0 to 15, so it is always a real shelf.
final: Shelf {= id % 16 =}.
practice: A made-up new `HashMap` has 16 shelves, numbered 0 to 15. An order with map key **{id}** is stored. Which shelf holds it?
try: id = 100..999
start: id = 250
answer: id % 16
mistake: floor(id/16) => That is how many times 16 fits in. The shelf is what is *left over* after dividing.
mistake: id => The shelf number must be from 0 to 15, and there are only 16 shelves.
hint: Divide the map key by 16 and keep only the remainder.
hint: The remainder of {id} divided by 16: first find the biggest multiple of 16 that is not above {id}.
:::

**Step 3: counting a list's comparisons.** A list has no shelves, so we count comparisons:

::: example id=ex-compare kind=list-lookup title="How many comparisons does a list need?"
var: n = 600 | 10..1000
var: k = 7 | 1..9
ask: A list holds the receipts with ids 1 to {n}, in that order. The search loop stops at the first receipt whose id matches. How many comparisons does it make to find id {k}?
step: Id 1 is in place 0: 1 comparison. | The loop looks at one receipt each time round.
step: Id 2 needs 2 comparisons, id 3 needs 3. | Each id is one place further in.
step: So id {k} needs {k} comparisons. | The number of comparisons equals the id here, because the ids are in order from 1.
final: {k} comparisons.
practice: A list holds the receipts with ids 1 to **{n}**, in that order. The search loop stops at the first match, or at the end. How many comparisons does it make to learn that **id {= n+1 =}** is *not* in the list?
try: n = 10..1000
start: n = 40
answer: n
mistake: n + 1 => The loop looks at each receipt in the list once. It never looks at a receipt that is not there.
mistake: 1 => One comparison is enough only if the first receipt matches.
hint: Nothing matches, so the loop never stops early.
hint: How many receipts are there to look at?
:::

**Step 4: Lunchbox finds one order.** The store changes from a list to a map. The order number is the map key. A new
method `find` looks it up. For a missing order, `find` throws `OrderNotFoundException`, a class we write ourselves,
and `ApiErrors` (4.3) turns it into a `404`:

::: piece Piece 29: Lunchbox finds one order
::: try
goal: Make `GET /orders/101` answer with order 101's receipt, and make an unknown number answer 404 with a problem detail.
expect: `curl -i http://localhost:8080/orders/101` answers `200` with one receipt (not an array). A number that was never used answers `404` with `application/problem+json`.
hint: In `OrderStore`, replace the list by `Map<Integer, Receipt>`. `save` becomes `put(receipt.id(), receipt)`.
hint: `Receipt found = orders.get(id);` is `null` when there is no such order: throw your own `OrderNotFoundException` then, with a message like `No such order: 999`.
hint: In the controller, `@GetMapping("/orders/{id}")` and a parameter `@PathVariable int id`. In `ApiErrors`, one more `@ExceptionHandler` makes the `404`.
:::

::: code code/ch5/s2/src/main/java/com/example/lunchbox/OrderStore.java title=OrderStore.java from=code/ch5/s1/src/main/java/com/example/lunchbox/OrderStore.java
:::
::: code code/ch5/s2/src/main/java/com/example/lunchbox/OrderNotFoundException.java title=OrderNotFoundException.java
:::
::: code code/ch5/s2/src/main/java/com/example/lunchbox/ApiErrors.java title=ApiErrors.java from=code/ch5/s1/src/main/java/com/example/lunchbox/ApiErrors.java
:::
::: code code/ch5/s2/src/main/java/com/example/lunchbox/OrderController.java title=OrderController.java from=code/ch5/s1/src/main/java/com/example/lunchbox/OrderController.java
:::

::: steps
`Map<Integer, Receipt> orders = new LinkedHashMap<>();` | The map. A `LinkedHashMap` is a `HashMap` that also remembers the order in which pairs were put in. We want `GET /orders` to list orders as they arrived.
`orders.put(receipt.id(), receipt);` | The receipt's own number is its map key.
`new ArrayList<>(orders.values())` | `values()` gives all the receipts, without their keys. A new `ArrayList` copies them into a list, which is what `all()` returns.
`Receipt found = orders.get(id);` | `id` is an `int`; Java turns it into an `Integer` for `get`. The result is `null` when there is no such order.
`throw new OrderNotFoundException(id);` | The missing order is reported by throwing `OrderNotFoundException`, the class we wrote (4.2), so the controller stays free of `if` and error text.
`@ExceptionHandler(OrderNotFoundException.class)` | In `ApiErrors`: this kind of exception becomes a `404` problem detail with the title "No such order".
`@GetMapping("/orders/{id}")` | The curly braces mark a changing part of the address. `/orders/101` and `/orders/102` both match this one method.
`one(@PathVariable int id)` | **`@PathVariable`** fills the parameter with the part of the address at `{id}`. The names must be the same (`id`). Spring also converts the text `101` into the `int` 101.
:::
:::

::: run ch5-s2-run show=steps step=3
:::

::: run ch5-s2-run show=steps step=4
:::

Order 102 is answered with one receipt, and order 999 with a `404` in the same problem-detail shape as every other
error of Lunchbox: `title`, `status`, `detail`. The last request of the run asks for all orders:

::: run ch5-s2-run show=steps step=6
:::

They come back in the order they arrived, which is why the store uses a `LinkedHashMap`.

::: analogy
A map is a cupboard of numbered boxes at the canteen counter. Each tray has an order number; you go straight to the
box with that number. You do not read every tray.
**Where it stops being true:** a real cupboard has one box for each possible number. A `HashMap` has far fewer shelves than
possible keys, so several keys can share a shelf, and Java compares keys there (see "Under the hood").
:::
:::

::: names
::: define map
term: Map
plain: A group of pairs, each a map key and the value it leads to. Give the map key to `get` and the value comes back at once, without looping.
textbook: A map is an object that associates keys with values, with at most one value per key. In Java it is the `Map<K, V>` interface; `HashMap` stores the pairs by the hash code of the key, so that `get` and `put` take about the same time however many pairs it holds.
letters: *K* is the type of the map key and *V* the type of the value, as in `Map<K, V>`.
read: `Map<Integer, Receipt>` is read "map from Integer to Receipt".
confused: Not the same as the English verb in "Spring maps an address to a method", and not a map of places. Also not the same as a JSON object, though a JSON object is also pairs of names and values.
:::

::: define path-variable
term: Path variable (`@PathVariable`)
plain: A changing part of an address, written in curly braces in the pattern (`/orders/{id}`), and the label that hands that part to a method parameter.
textbook: A URI template variable. `@PathVariable` binds the segment of the request path that matches `{name}` in the mapping to a method parameter of the same name, converting the text to the parameter's type.
read: "path variable", or "at Path Variable" for the label.
confused: Not the same as a query string (`?id=101`, after the question mark) and not the same as the body of the request (4.1). It is part of the path itself.
:::
:::

::: watch
::: seq title="GET /orders/102, then GET /orders/999"
lanes: curl | Router | OrderController | OrderStore | ApiErrors
curl -> Router: GET /orders/102 // The same address pattern as for 101 or 999.
@ Router: matches @GetMapping("/orders/{id}"); id = 102 // The text "102" becomes the int 102.
Router -> OrderController: one(102) // The path variable is the parameter.
OrderController -> OrderStore: find(102) // One call.
@ OrderStore: orders.get(102) finds the receipt // No loop through the other orders.
OrderStore -> OrderController: Receipt // Found.
OrderController -> curl: 200 + one receipt as JSON // Through Router and Jackson.
curl -> Router: GET /orders/999 // A number that was never used.
Router -> OrderController: one(999) // Same route.
@ OrderStore: orders.get(999) gives null // No such map key.
OrderStore -> ApiErrors: throws OrderNotFoundException // It climbs the call stack (4.2) and `ApiErrors` catches it.
ApiErrors -> curl: 404 + problem detail // Same shape as every other error.
:::
:::

::: why
**Why is a map fast?** `get` does not look at the pairs one by one. It works out the shelf from the map key, goes to
that shelf, and compares keys there. A shelf holds very few pairs, because the map makes more shelves when it holds
more pairs than three-quarters of the number of shelves (over 12 pairs on 16 shelves): it doubles the shelves and moves
each pair to its new shelf. So the cost does not grow
with the number of orders. The list's cost does: {= grab("ch5-c2-lookup", r"after (\d+) comparisons", 0) =} comparisons for the last of the same 600 receipts.

**Why `id % 16` for the shelf, and why does it always find the order again?** The calculation depends only on the key, so
the same key always gives the same shelf. That is the whole trick.

**Why `LinkedHashMap`?** A plain `HashMap` prints its pairs in an order of its own (see the first line of the run of
`Maps`). `GET /orders` should show orders as they came, so we use the variant that remembers the order.

**Why `null` from `get` and not an exception?** A map's `get` has to answer something for a missing map key, and
`null` means "nothing here". Our code turns it into a meaningful exception *at once* in `find`, so no `null` travels
further.

**Why a `404` here and a `400` for an unknown dish (4.3)?** An unknown dish was a wrong *value in the body* the sender
wrote. A missing order is a wrong *address*: the thing the address names is not there. The first digit is the same, 4
(the sender's side), and the code says which part was wrong.

**Why must `{id}` and `@PathVariable int id` use the same name?** Spring finds the parameter by name. (A parameter with a
different name needs it written inside the label, which we will not use.)
:::

::: worked kind=map-get title="What does get return?"
**Question.** `Map<String, Integer> stock` holds `"Idli"` → 12 and `"Dosa"` → 5. What do `stock.get("Idli")`,
`stock.get("Chai")`, and `stock.put("Dosa", 9)` followed by `stock.get("Dosa")` give? What is `stock.size()` at the end?

::: steps
`stock.get("Idli")`: the map key "Idli" is on a shelf with the value 12. | `get` looks the map key up and returns its value.
`stock.get("Chai")`: no such map key. | A missing map key has no value.
A missing map key gives `null`, and does not throw. | `null` is the "nothing here" of Java.
`stock.put("Dosa", 9)`: the map key "Dosa" already exists, so its value 5 is replaced by 9. | A map never holds the same map key twice.
`stock.get("Dosa")` is now 9. The size is still 2, since no pair was added. | Replacing is not adding.
**Final:** 12, `null`, 9, and `size()` is 2. |
:::
:::

::: turn
::: q from=ex-shelf
:::

::: q from=ex-compare
:::

::: q type=choice kind=map-get
q: `Map<String, Integer> stock` holds "Idli" → 12. What does `stock.get("Vada")` return?
choice: 0
choice: `null`
choice: it throws an exception
answer: 2
mistake: 1 => A map does not invent a value. `0` would be an invented answer.
hint: What does a map say when the map key is not there?
hint: Look at what `prices.get("Pizza")` printed in the real run.
solution: `null`. A missing map key has no value, and `get` answers `null` instead of throwing.
:::

::: q type=number kind=map-get
q: A `Map<String, Integer>` is empty. The program runs `put("Idli", 30)`, `put("Dosa", 40)`, `put("Idli", 35)` and `put("Vada", 25)`. What is `size()` afterwards?
answer: 3
mistake: 4 => The second `put("Idli", …)` used a map key that was already there, so it replaced a value and added nothing.
hint: Count the different map keys, not the number of `put` calls.
hint: The third `put` repeats a map key.
solution: The map keys are Idli, Dosa and Vada: three. The second Idli replaced the first value.
:::
:::

::: change
**Ask for an order that does not exist.** Send `GET /orders/999`, a number that was never handed out:

::: run ch5-s2-run show=steps step=4
:::

`404`, with `application/problem+json` and a `detail` that names the number. The phone can show the sentence as it is.
:::

::: wrong
::: trap
**A `null` where a number is expected.** `get` answers `null` for a missing map key, and `null` cannot go into an `int`,
so Java crashes:

::: run ch5-c2-nullprice show=steps
:::

The first line worked (the map key "Idli" is there). The second crashed with a `NullPointerException`; the message says
which call gave the `null`: `Map.get(Object)`. The cure is to keep the answer in an `Integer`, and test it for `null` before using it.
:::

::: trap
**A path variable that is not a number.** The parameter is an `int`, and the address says `abc`:

::: run ch5-s2-run show=steps step=5
:::

::: run ch5-s2-run show=server from="Failed to convert" cut=2
:::

A `400`, with the reason in the server log. But the body is Spring's own shape (`timestamp`, `error`, `path`), not our
problem detail. `ApiErrors` handles only the kinds of exception we named. Chapter 8 returns to making *every* error
look alike.
:::
:::

::: real
Start your Lunchbox, place three orders with `curl`, and open `http://localhost:8080/orders/102` in a browser. Which
HTTP method did the browser use? Then change `102` to `abc` and to a number you never used, and compare the two replies.
:::

::: hood Two keys on one shelf
Many map keys can land on one shelf: with 16 shelves, 101 and 117 both have remainder 5. The shelf then holds both pairs,
and `get` compares the wanted map key with each key on that shelf, using `equals`. Because the map grows its shelves, a
shelf is almost always nearly empty.

This only works if a map key's shelf never changes. For `String` and `Integer` that is guaranteed. If you used an
object whose fields change as a map key, it could move to another shelf while sitting on the old one, and `get` would
look in the wrong place. Keys should not change. That is also why records are good map keys.

**The real calculation.** `HashMap` also mixes the bits of the key's number before it takes the remainder. For the small
order numbers of Lunchbox the mixing changes nothing, so the shelf is still `id % 16`.
:::

::: keep
- A **map** stores pairs: `put(key, value)`, `get(key)`, `containsKey`, `size()`. A map key appears once; a missing key gives `null`. `LinkedHashMap` remembers the order of arrival.
- A map goes straight to a shelf chosen by the key, so a lookup does not slow down as the map grows. A list must be searched item by item.
- A **path variable** is the changing part of an address: `@GetMapping("/orders/{id}")` and `@PathVariable int id`. A missing order is a `404`.

::: cards
What does `Map<Integer, Receipt>` mean? || A map whose keys are whole numbers (`Integer`) and whose values are receipts.
What does `get` return for a map key that is not there? || `null`.
What happens when you `put` a map key that already exists? || Its value is replaced; the size does not change.
Why is a map's lookup fast? || The key decides one shelf, and only that shelf is searched.
What does `@PathVariable` do? || Hands the part of the address at `{name}` to the parameter of that name, converted to its type.
Why `404` and not `400` for an unknown order number? || The address names something that does not exist; the sender's value in the body was fine.
:::
:::

## 5.3 Designing the addresses
{id=design teaches=resource,idempotent needs=http-method,status-code,path,response-entity,list,map time=30}

::: already
Can you say why `POST /cancelOrder?id=101` is a poor design, which HTTP method and status code a good one uses, and what
makes an HTTP method "idempotent"? Then [skip to the lab](#ch5-lab).
:::

::: question
Asha placed an order by mistake and wants to cancel it. One teammate proposes `POST /cancelOrder?id=101`. Another
proposes `GET /orders/101/delete`, since "a GET is easy to try in a browser". Which address and which HTTP method should
cancelling have? And what should the phone get back when the order is gone and there is nothing left to send?
:::

::: breath
Put the **thing** in the address as a noun, and the **action** in the HTTP method. So `DELETE /orders/101` cancels order
101, and the status code tells how it went.
:::

::: build
**Step 1: two bad designs, and what goes wrong.** Both proposals put the *action* in the address (`cancelOrder`, `delete`).
Two problems follow.

First, the `GET` one. 4.1 said that a `GET` must change nothing, which makes it safe to repeat: browsers retry it, and caches and programs fetch
it on their own. A program that follows every link on a page would cancel every order it can reach. Anything behind a
`GET` address must never change anything.

Second, both invent words. The next API says `/removeOrder`, the next `/orders/7/cancel`. A reader has to learn every
API's words. The HTTP method is already in every request (1.6): `GET` to read, `POST` to create, `DELETE` to remove. If
the action lives there, there is one set of words for every API in the world.

**Step 2: the design.** The address names a thing, and the grid of this chapter shows what each address offers:

| Goal | Address | HTTP method | Success | Failure |
|---|---|---|---|---|
| see all orders | `/orders` | `GET` | `200` + array | |
| place an order | `/orders` | `POST` | `201` + `Location` | `400` bad body |
| see one order | `/orders/101` | `GET` | `200` + receipt | `404` no such order |
| cancel an order | `/orders/101` | `DELETE` | `204`, no body | `404` no such order |

`/orders` is the **collection** (all orders); `/orders/101` is one **item**. The nouns are plural, so that an address
reads the same whether there are three orders or three hundred.

**Step 3: the new cell.** Cancelling is one new method in the controller and one in the store:

::: piece Piece 30: Lunchbox cancels an order
::: try
goal: Add `DELETE /orders/101`. It removes order 101 and answers `204` with no body; an unknown number answers `404` as in 5.2.
expect: `curl -i -X DELETE http://localhost:8080/orders/101` answers `204`. Asking for `/orders/101` afterwards answers `404`.
hint: `OrderStore.remove(int id)`: `orders.remove(id)` returns the removed value, or `null` if there was none. Throw `OrderNotFoundException` for `null`.
hint: A controller method for it: `@DeleteMapping("/orders/{id}")` with `@PathVariable int id`.
hint: Return `ResponseEntity.noContent().build()`. Its type is `ResponseEntity<Void>`: `Void` means "no body".
:::

::: code code/ch5/s3/src/main/java/com/example/lunchbox/OrderStore.java title=OrderStore.java from=code/ch5/s2/src/main/java/com/example/lunchbox/OrderStore.java
:::
::: code code/ch5/s3/src/main/java/com/example/lunchbox/OrderController.java title=OrderController.java from=code/ch5/s2/src/main/java/com/example/lunchbox/OrderController.java
:::

::: steps
`orders.remove(id) == null` | `Map.remove` takes the pair out and returns the value that was there, or `null` if the map key was missing. One call both removes and tells whether there was anything.
`throw new OrderNotFoundException(id);` | Cancelling an order that is not there is the same mistake as asking for it: `404`, through the same handler.
`@DeleteMapping("/orders/{id}")` | The sister of `@GetMapping`: this method answers `DELETE /orders/101`. The address is the same as for `GET`; only the HTTP method differs.
`ResponseEntity<Void>` | A reply with no body. `Void` is Java's "nothing" for a type in angle brackets.
`ResponseEntity.noContent().build()` | `204 No Content`: it worked, and there is nothing to send back. `build()` finishes the reply, because there is no `body(...)`.
:::
:::

Start this version. Place the same order twice, list the orders, cancel order 101 twice, list them again, and try two
HTTP methods the addresses do not offer:

::: run ch5-s3-run show=steps
:::

::: analogy
The grid is a counter with labelled windows. The address is the window ("orders", "one order"), the HTTP method is
what you ask for there ("show me", "take away"). A window that does not do some job has a sign saying so: that is `405`,
with the sign's text in the `Allow` header.
**Where it stops being true:** a real counter has a person who might say "come back later". A server answers the same way
every time, until the data changes.
:::
:::

::: names
::: define resource
term: Resource
plain: A thing an API lets you use, named by a noun in the address: the menu, the orders, one order. `/orders` is a collection of orders, and `/orders/101` is one item of it.
textbook: A resource is anything of interest that a server identifies by a URI. A client acts on a resource by sending a request whose HTTP method says what to do: the address identifies *what*, the HTTP method says *which action*.
letters: *URI* is the general name for the address of a resource; a URL (1.5) is a URI that also says how to reach it.
read: "resource".
confused: Not the same as a file (a resource may be built from many rows, and exist in no file) and not a Spring *resource* folder. Also not an action: `cancelOrder` is an action, `orders` is a resource.
:::

::: define idempotent
term: Idempotent
plain: An HTTP method is idempotent when sending the same request twice leaves the server in the same state as sending it once.
textbook: A method is idempotent if the intended effect on the server of several identical requests is the same as the effect of a single one. `GET`, `PUT` and `DELETE` are idempotent; `POST` is not. The *replies* may differ between the first and the repeat.
read: "eye-dem-POH-tent".
confused: Not the same as "safe". A safe HTTP method changes nothing (`GET`); `DELETE` is idempotent but not safe.
:::
:::

::: watch
A phone sends an order, and the reply is lost on the way back (the phone's signal drops). The phone cannot know whether
the order arrived. A phone app will try again.

::: seq title="A retry: POST against DELETE"
lanes: Phone | Lunchbox
Phone -> Lunchbox: POST /orders (Asha) // The first try.
@ Lunchbox: stores receipt 101 // The order arrived.
Lunchbox --x Phone: 201 + receipt 101 // The reply is lost.
@ Phone: no answer, so it asks again // It cannot tell what happened, and it never saw the number 101.
Phone -> Lunchbox: POST /orders (Asha) // The same request.
Lunchbox -> Phone: 201 + receipt 102 // A second order. POST is not idempotent.
Phone -> Lunchbox: GET /orders // Did the first try arrive too? The phone looks.
Lunchbox -> Phone: 200 + receipts 101 and 102 // Both are Asha's. Now the phone knows the number 101.
Phone -> Lunchbox: DELETE /orders/101 // Cancel the extra one.
@ Lunchbox: order 101 is removed // The state changed.
Lunchbox --x Phone: 204 // This reply is lost too.
Phone -> Lunchbox: DELETE /orders/101 // Asks again.
Lunchbox -> Phone: 404 // The reply differs, but the state is the same: no order 101.
:::
:::

::: why
**Why nouns in the address and the action in the HTTP method?** The address says *what*, the HTTP method says *which
action*. A few HTTP methods then serve every resource. A client that has never seen Lunchbox can guess that `GET /orders`
reads and `POST /orders` creates. When the action is inside the address, nobody can guess.

**Why plural nouns, `/orders` and `/orders/101`?** One rule for both addresses: `/orders` is the group, and what follows
it picks one. A singular noun for one and a plural for the other would be a second rule to remember. This is a habit of
public APIs, not a law. What matters is to follow one rule everywhere.

**Why does it matter that an HTTP method is idempotent?** Networks lose replies (the sequence above). A client that does not know whether its
request arrived must either try again or give up. For an idempotent HTTP method, trying again is safe. For `POST` it
is not: the order is placed twice. Real systems add a unique number to a `POST` so the server can spot the repeat.
Chapter 14 returns to this.

**Why does the second `DELETE` answer 404 and not 204, if the state is the same?** Both are defended. Being idempotent is about
the *state*, which is the same: order 101 is not there. The reply may differ. Lunchbox answers `404` because it tells the
truth about the second request: there was nothing to remove. Some APIs answer `204` again, to keep the repeat quiet.
Choose one, write it down, and keep it the same everywhere.

**Why is `DELETE /orders` (the whole collection) not offered?** One address typed wrongly (the number forgotten) would then
delete every order. A grey `405` cell is a deliberate choice: do not offer what you do not want to happen by accident.

**Why does an empty `GET /orders` answer `200` and not `404` (5.1)?** The address `/orders` names the collection, and the
collection exists even when it holds no orders, so the reply is `200` with `[]`. A `404` is for an address that names
nothing, such as `/orders/999`.

**Why a status code for each outcome?** The phone's code reads the first digit (4.2): 2 worked, 4 the sender must
change something, 5 the server failed. The exact code tells it more: `201` has a `Location`, `204` has no body to read,
`404` says the address named nothing, and `405` says the address exists but not for that HTTP method. A phone that
only got `200` with an error text inside would have to read and guess.
:::

::: example id=ex-orders kind=order-count title="How many orders are left?"
var: n = 5 | 1..20
var: p = 3 | 1..8
var: d = 2 | 1..6
ask: The store holds {n} orders, and order 101 is one of them. A phone with a bug sends the same `POST /orders` {p} times, and then `DELETE /orders/101` {d} times. How many orders are in the store at the end?
step: Each `POST` places a new order, even for the same student and dishes. So {p} posts add {p}: {n} + {p} = {= n+p =}. | `POST` is not idempotent: every request has an effect.
step: The first `DELETE /orders/101` removes order 101: {= n+p =} − 1 = {= n+p-1 =}. | The order exists, so it is removed (204).
step: The other {= d-1 =} `DELETE`s find no order 101. They answer 404 and change nothing. | `DELETE` is idempotent: the state after the first is the state after all.
final: {= n+p-1 =} orders.
practice: A made-up store holds **{n} orders**, and order 101 is one of them. A buggy phone sends the same `POST /orders` **{p} times**, then `DELETE /orders/101` **{d} times**. How many orders are in the store at the end?
try: n = 1..20, p = 1..8, d = 1..6
start: n = 6, p = 2, d = 3
answer: n + p - 1
mistake: n + p - d => Only the first `DELETE` removes anything. The repeats find no order 101.
mistake: n + p => That ignores the `DELETE` requests. The first one removes order 101.
hint: Each `POST` adds an order. Count the orders after the posts.
hint: Which of the `DELETE` requests actually remove something?
:::

::: worked kind=api-design title="Design the addresses for the menu"
**Question.** The canteen staff want to (a) see one dish, (b) add a dish, (c) remove a dish. Give the HTTP method, the
address and the success status for each. Use `Idli` as the dish.

::: steps
Find the noun. The thing is the menu, and its items are dishes. | The address names things, not actions: `/menu`.
(a) One dish: `GET /menu/Idli`. If there is no such dish: `404`. | Reading is `GET`. The dish is picked by its name, as an order is picked by its number.
Success for (a): `200` with the dish as JSON. | `200`: it worked, and a body follows.
(b) Add a dish: `POST /menu`, with the dish as the body. | Creating a new item is `POST` on the collection. The server decides the item's address.
Success for (b): `201` with a `Location` of `/menu/Chai`, say. | Something new exists, and the `Location` says where (4.2).
(c) Remove a dish: `DELETE /menu/Idli`. | Removing is `DELETE` on the item's address.
Success for (c): `204`, no body; `404` if no such dish. | Nothing is left to send. The same reasoning as for orders.
**Final:** (a) `GET /menu/Idli` → 200; (b) `POST /menu` → 201; (c) `DELETE /menu/Idli` → 204. |
:::
:::

::: turn
::: q from=ex-orders
:::

::: q type=choice kind=api-design
q: Which design cancels order 7 in the way public APIs do?
choice: `POST /cancelOrder?id=7`
choice: `GET /orders/7/cancel`
choice: `DELETE /orders/7`
answer: 3
mistake: 2 => A `GET` must never change anything: caches, browsers and link-following programs call `GET` addresses by themselves.
mistake: 1 => It works, but the action is in the address. The action belongs in the HTTP method.
hint: Where do the noun and the action each go?
hint: Which HTTP method means "remove this thing"?
solution: `DELETE /orders/7`. The address names the order, and the HTTP method `DELETE` is the action.
:::

::: q type=text kind=api-design
q: A `DELETE` works, and there is nothing to send back. Which status code does the reply carry?
answer: 204
accept: 204 no content|no content
mistake: 200 => `200` means OK with a body to read. Here there is nothing to read; there is a code for that.
mistake: 201 => `201` is for something that was *created*, not removed.
hint: The reply has no body.
hint: The name of the code says "no content".
solution: `204 No Content`: it worked, and the reply has no body.
:::

::: q type=choice kind=api-design
q: Which of these HTTP methods is **not** idempotent?
choice: `GET`
choice: `POST`
choice: `DELETE`
answer: 2
hint: Which one, sent twice, creates two things?
hint: Look at the retry in the sequence above.
solution: `POST`. Sent twice, it creates two orders. `GET` changes nothing, and a repeated `DELETE` leaves the same state as the first.
:::
:::

::: change
**Ask for an HTTP method the address does not offer.** `PUT /orders/102`, and then `DELETE /orders` (the whole collection):

::: run ch5-s3-run show=steps step=7
:::

::: run ch5-s3-run show=steps step=8
:::

Both are `405`. The `Allow` header lists what the address *does* offer: `GET, DELETE` for one order and `GET, POST`
for the collection. Those are exactly the green cells of the grid in each row.
:::

::: wrong
::: trap
**The second `DELETE` answers 404, and that is not a bug.** The first `DELETE /orders/101` answered `204`. Sending it again:

::: run ch5-s3-run show=steps step=5
:::

The order is gone, so there is nothing to remove, and Lunchbox says so. The state is the same as after the first
request, which is what *idempotent* means. A client should read `404` after a `DELETE` as "the order is not there",
which is what it wanted.
:::

::: trap
**`DELETE` on the collection.** `DELETE /orders` was refused with `405` and `Allow: GET, POST` (above). If it had
worked, an address typed wrongly would have emptied the store. Not offering it is a design decision.
:::

::: trap
**A `204` with nothing to read.** The `204` reply has headers and no body. `curl` without `-i` prints nothing at all,
and a beginner may think the request failed. Check with `-i`, as the run above did.
:::
:::

::: real
Start your own Lunchbox with the `DELETE` added. Before each request, write the status code you expect. Place three
orders, cancel the middle one, ask for all orders, ask for the cancelled one, and cancel it again. Compare your list
of codes with the replies.
:::

::: hood PUT, PATCH, and the methods Lunchbox does not use yet
Two more HTTP methods change data. `PUT /orders/101` replaces the whole order at that address with the body sent; it is
idempotent, since replacing twice with the same body gives the same state. `PATCH /orders/101` changes only some fields;
it is not guaranteed to be idempotent ("add one more Idli" is not). Lunchbox has neither yet. An order, once placed, is
never edited: the canteen cancels it and the student orders again.

`HEAD` asks for the headers a `GET` would give, with no body. The field study of this chapter uses it. `OPTIONS` asks
which HTTP methods an address offers, and it is what the `Allow` header of a `405` answers in advance.
:::

::: keep
- A **resource** is a noun in the address (`/orders` is the collection, `/orders/101` one item). The HTTP method is the action: `GET` read, `POST` create, `DELETE` remove. Never put the action in the address, and never change data on a `GET`.
- Choose the status code for each outcome: `200` read, `201` created (+ `Location`), `204` done with no body, `404` no such thing, `405` the address does not offer that HTTP method (`Allow` lists the ones it does).
- **Idempotent**: repeating the request leaves the same state. `GET` and `DELETE` are, `POST` is not, so a repeated `POST` makes a duplicate.

::: cards
What goes in the address and what in the HTTP method? || The noun (the thing) in the address; the action in the HTTP method.
Give the HTTP method and address for "cancel order 7". || `DELETE /orders/7`.
What does `204` mean? || It worked, and there is no body to send back.
What does a `405` reply's `Allow` header say? || Which HTTP methods that address does offer.
What does idempotent mean? || Sending the request twice leaves the same state as sending it once.
Why is a `POST` retry dangerous? || It is not idempotent: the order may be placed twice.
:::
:::

## Lab: how slow is a list?
{id=ch5-lab kind=end}

::: lab The average cost of finding one order in a list
**Goal.** Measure how many comparisons a list needs on average for 600 orders, and explain the number.

**Safety.** Only a small program on your own computer.

**1. Run it.** `Average.java` looks up every id from 1 to 600 once, each time with the search loop of 5.2, and adds up
all the comparisons:

::: code code/ch5/c2/Average.java title=Average.java
:::

::: run ch5-c2-average
:::

(`(double)` in the last line makes Java keep the decimals of the division; two whole numbers would give a whole number.)

**2. Explain it.** Id 1 needs 1 comparison, id 2 needs 2, and id 600 needs 600. The total is 1 + 2 + … + 600. Pair the
first and last, 1 + 600, then 2 + 599, and so on: every pair adds to {= 600+1 =}, and there are {= 600/2 =} pairs. So the total is
{= 600*(600+1)/2 =}, and the program printed **{= grab("ch5-c2-average", r"together: (\d+)", 0) =}**. The average is that
divided by 600: **{= (600+1)/2 =}**. It is half of the 600, plus a half.

**3. Predict, then check.** Change 600 to 6000 in both places. Before you run it, predict the *average* and the *total*.
The average should be {= (6000+1)/2 =}; the total {= 6000*(6000+1)/2 =}. Ten times as many orders gave about ten times the average,
and about a hundred times the total. A map does one `get` per lookup whatever the size.

**What you learned:** looking something up in a list costs about half the list's length; in a map it costs about one
step. For 600 orders that is only a little work. For 600,000 it is not, and that is why the store uses a map.
:::

## Field study: how a big API hands out a long list
{id=ch5-field kind=end}

::: field A real API does not send everything at once
**The case.** `GET /orders` in Lunchbox returns *every* order. On a busy day that is a long reply, and tomorrow it is
longer. Large public APIs avoid this. The next run asks GitHub for the issues of the Spring Boot project, but with
`per_page=1`, and with `-I`: the `HEAD` HTTP method, which answers with headers only (the body of the first page is not
needed). Only the lines about the design are kept:

::: run ch5-field-github
:::

*(Run on 10 December 2026.)* The status is `200`. The address is a noun in the plural (`issues`), under the project's
own path. The reply carries a `Link` header with `rel="next"`: the address of the *next page* of results. The client
follows it until no `next` is left. The numbers (`per_page`, the page) are in the address after `?`, because they only
describe *how much* to show, not *which thing*.

A second header, `X-RateLimit-Limit`, is the number of requests a client may make in one period without signing in
(GitHub's documentation says one hour; not checked here). The server protects itself from a client that asks too much.

**How would I build this?** Questions, not answers:

1. Which design would you give Lunchbox for "the orders of one student": a path (`/students/Asha/orders`) or the
   collection with a filter after `?`? What does each say about what a *resource* is?
2. How would you tell the phone that there are more orders than fit in one reply? What does the phone do with that?
3. If `GET /orders` showed 600 orders to everyone, who should be allowed to see which ones? (Chapter 9.)
:::

## Your piece of Lunchbox
{id=ch5-project kind=end}

::: project Lunchbox 0.5: a memory and an address for every order
**What you have now:** `POST /orders` stores the receipt; `GET /orders` lists all receipts; `GET /orders/{id}` finds one
(`404` if there is none); `DELETE /orders/{id}` cancels one (`204`, then `404`); every other HTTP method on those
addresses answers `405`.

**Finish it:**

1. In `NormalPrices`, replace the chain of `if` lines by a `Map<String, Integer>`. Fill it in the constructor with `put`.
   `priceOf` does `Integer price = prices.get(dish);` and throws `UnknownDishException` when the answer is `null`.
   Add Chai at ₹10 on the way. **Predict first:** does `/menu` still list the dishes in the same order? Why or why not?
2. Add `GET /students/{name}/orders`: all orders of one student, using `@PathVariable String name` and a loop over
   `orderStore.all()` (the `Receipt` has the `student`). **Decide first:** what should it answer for a student who has no
   orders, an empty array with `200` or a `404`? Write one sentence defending your choice.
3. Draw the grid of Lunchbox 0.5 on paper, with the new address as a third row. Which cells are green?

**Done when:** `curl http://localhost:8080/students/Asha/orders` shows only Asha's receipts, a Chai order totals correctly,
and your grid matches `curl -i -X PUT` replies (`405` where grey).

**Still wrong:** orders vanish when the program stops (chapter 6 stores them in a database); `GET /orders` returns every
order to every caller (chapter 9: who may see what); the store is `synchronized` by hand (chapter 13 shows why, and the
better tools); the errors Spring itself makes (`/orders/abc`) are not in our problem-detail shape (chapter 8).
:::

## The whole picture
{id=ch5-whole kind=end}

::: whole
Lunchbox had to remember the orders it accepted and to let clients ask for them again. A single array is a poor place to
keep them, since its length is fixed when it is made. Java's answer is the **list**: an ordered series of items,
reached by position, that grows when an item is added at the end and shrinks when one is removed. The type to use is the
interface `List`, and `ArrayList` is the class that implements it with an array inside, replaced by a larger one when
it is full. A list is not written with a fixed length or with square brackets, but with the methods `add`, `get`,
`size` and `remove`, and it is read with the same `for` loop as an array.

The kind of item a list holds is written in angle brackets: `List<Receipt>`. This is **generics**: a class is written
once, with a type parameter, and each use supplies a type argument that the compiler checks, so that a wrong item is
refused when the program is compiled and no conversion by hand is needed. The type argument must be an object type,
so `Integer` takes the place of `int`, and Java converts between the two as needed. At run time the angle brackets are
no longer present.

To find one order by its number, a list must be searched item by item, at a cost that grows with its length. A **map**
stores pairs of a key and a value, and a `HashMap` uses the key to choose the place where the pair is kept, so that `get`
takes about the same time however many pairs there are. `get` answers `null` for an absent key, and `put` on an
existing key replaces the value. Lunchbox keeps its receipts in a `LinkedHashMap` keyed by order number, which also
keeps the order of arrival. Requests run at the same time, so its methods are `synchronized`.

An address is then designed from **resources**: nouns that name things, in the plural for a collection (`/orders`) and
followed by an identifier for one item (`/orders/101`). The part that changes is written as a template variable in the
mapping, `/orders/{id}`, and handed to the method by a **path variable**: the parameter marked `@PathVariable`. The action
is the HTTP method: `GET` reads and changes nothing, `POST` creates, `DELETE` removes. Each outcome has its own status
code: `200`, `201` with a `Location`, `204` with no body, `404` for a missing resource, and `405`, with an `Allow` header,
for an HTTP method the address does not offer. A method is **idempotent** when repeating the request leaves the same state
as sending it once. `GET` and `DELETE` are; `POST` is not, so a lost reply followed by a retry may create a duplicate.

The result is Lunchbox 0.5: orders are kept while the program runs, `GET /orders` lists them, `GET /orders/{id}` finds
one, `DELETE /orders/{id}` cancels one, and every address answers the HTTP methods it offers and `405` for the rest.
:::

## Reference
{id=ch5-ref kind=end}

::: reference Chapter 5, for looking up
**`List<T>`** (`java.util`)

| Code | Meaning |
|---|---|
| `List<T> x = new ArrayList<>();` | an empty list of items of type `T` |
| `x.add(item)` | put `item` at the end |
| `x.get(i)` | read place `i` (from 0); `IndexOutOfBoundsException` if there is no such place |
| `x.size()` | the number of items |
| `x.remove(item)` | take out the first equal item; later items move down |
| `for (T t : x) { … }` | visit each item in order |
| `new ArrayList<>(other)` | a copy of another list or group of values |

**`Map<K, V>`** (`java.util`)

| Code | Meaning |
|---|---|
| `Map<K, V> m = new HashMap<>();` | an empty map; pairs in an order of its own |
| `new LinkedHashMap<>()` | the same, with pairs in the order they were put in |
| `m.put(k, v)` | store a pair; replaces the value if `k` exists |
| `m.get(k)` | the value, or `null` if `k` is absent |
| `m.containsKey(k)` | `true` if `k` is present |
| `m.remove(k)` | take out the pair; returns the old value or `null` |
| `m.values()` | all the values as a group |
| `m.size()` | the number of pairs |

Inside angle brackets use object types: `Integer` for `int`, `Double` for `double`, `Boolean` for `boolean`.

**Spring**

| Name | Put it on | Meaning |
|---|---|---|
| `@GetMapping("/orders/{id}")` | a handler method | `{id}` is a changing part of the address |
| `@DeleteMapping("/orders/{id}")` | a handler method | runs for `DELETE` on that address |
| `@PathVariable int id` | a parameter | fills it from `{id}` and converts the text |
| `ResponseEntity<Void>` | a return type | a reply with no body |
| `ResponseEntity.noContent().build()` | the return value | `204` |

**The grid of Lunchbox 0.5**

| Address | `GET` | `POST` | `DELETE` | Other |
|---|---|---|---|---|
| `/menu` | `200` | `405` | `405` | `405` |
| `/orders` | `200` | `201`, or `400` | `405` | `405` |
| `/orders/{id}` | `200` or `404` | `405` | `204` or `404` | `405` |

**Failure messages**

| You see | Meaning | Fix |
|---|---|---|
| `no suitable method found for add(int)` | an item of the wrong type for `List<String>` | add the right type, or change the angle brackets |
| `incompatible types: Object cannot be converted to String` | a list with no angle brackets (raw type) | write `List<String>` |
| `IndexOutOfBoundsException: Index 3 out of bounds for length 3` | a place that does not exist | places run from 0 to `size() - 1` |
| `NullPointerException … Map.get(Object) is null` | `get` returned `null` and was put in an `int` | keep it in an `Integer`; test for `null` |
| `405` with `Allow: GET, DELETE` | the address does not offer that HTTP method | use one the `Allow` header lists |
| `400` for `/orders/abc` | a path variable that cannot be converted | send a number |
:::

## Practice paper
{id=ch5-paper kind=end}

::: paper Chapter 5 · 30 marks · 45 minutes
**Q1. (5 marks)** Give two differences between an array and a `List`. Then write the lines that create a list of `String`
called `names` and add "Asha" and "Ravi" to it.

::: fold Model answer and marking
An array has a fixed length, and a list grows and shrinks (1). An array is read with `[ ]` and `.length`; a list with
`get` and `size()` (1). `List<String> names = new ArrayList<>();` (1), `names.add("Asha");` (1) `names.add("Ravi");` (1).
:::

**Q2. (5 marks)** What does `Map<String, Integer> prices` mean? What does `prices.get("Pizza")` return when there is no
Pizza, and what goes wrong in `int p = prices.get("Pizza");`?

::: fold Model answer and marking
A map whose keys are `String` and whose values are `Integer` (2). `get` returns `null` (1). Java tries to turn the missing
`Integer` into an `int`, which throws a `NullPointerException` (2).
:::

**Q3. (6 marks)** A list holds 600 receipts. A student asks for id 600, and the program searches the list from the start.
How many comparisons does it make? A `HashMap` keyed by id holds the same receipts. Explain why `get` does not need
that many.

::: fold Model answer and marking
600 comparisons, since the matching receipt is the last (2). The map uses the key to work out one shelf (2) and
compares only the keys on that shelf (1), so the cost does not grow with the number of receipts (1).
:::

**Q4. (6 marks)** Write the controller method for `GET /orders/{id}`, which returns the `Receipt` for the order
number in the address from `orderStore.find(id)`.

::: fold Model answer and marking
`@GetMapping("/orders/{id}")` (2) `public Receipt one(` (1) `@PathVariable int id) {` (2) `return orderStore.find(id); }` (1).
:::

**Q5. (4 marks)** For a school library, give the HTTP method, the address and the success status for: (a) list all
books; (b) cancel the loan with number 12.

::: fold Model answer and marking
(a) `GET /books`, `200` (2). (b) `DELETE /loans/12`, `204` (2). Any consistent noun is accepted: the action must be in
the HTTP method, not in the address.
:::

**Q6. (4 marks)** Explain what "idempotent" means, and say whether `POST` and `DELETE` are. Give one consequence for a
phone whose reply was lost.

::: fold Model answer and marking
Sending the request twice leaves the server in the same state as sending it once (1). `DELETE` is idempotent (1); `POST` is not
(1). The phone may safely repeat a `DELETE`, but repeating a `POST` may create a second order (1).
:::
:::

## Cheat sheet
{id=ch5-cheat kind=end}

::: cheat Chapter 5 on one page
**The picture:** a grid. Addresses (nouns) down the side, HTTP methods across the top; each cell is a handler and its
status codes, or a `405`.

**Lists:** `List<Receipt> orders = new ArrayList<>();` · `add` · `get(i)` · `size()` · `remove` · same `for` loop as an
array. The angle brackets say the item type; use `Integer` for `int`. A wrong item is a compile error. `get` past the
end: `IndexOutOfBoundsException`.

**Maps:** `Map<Integer, Receipt> m = new LinkedHashMap<>();` · `put(k, v)` · `get(k)` (`null` if absent) · `remove(k)`
· `containsKey` · `values()`. `Map` is the type to talk to; `HashMap` and `LinkedHashMap` are classes to build. A map key
appears once. Lookup does not slow down as the map grows; a list search does.

**The store:** Every store method is `synchronized`: one request at a time runs any of them. `new ArrayList<>(orders)`
builds a new list with the same items, a copy. `all()` returns the copy, so the reply cannot change while it is written.

**Addresses:** `@GetMapping("/orders/{id}")` + `@PathVariable int id` (names must match). Noun in the address, action in the
HTTP method: `GET /orders`, `GET /orders/{id}`, `POST /orders`, `DELETE /orders/{id}`. `@DeleteMapping("/orders/{id}")`
answers `DELETE`. Its method returns `ResponseEntity.noContent().build()`: `204`, no body (the type is `ResponseEntity<Void>`).

**Codes:** `200` read · `201` created + `Location` · `204` done, no body · `400` bad value · `404` no such thing · `405` not offered (`Allow` says what is).

**Idempotent** = same state after one or many. `GET`, `PUT`, `DELETE` yes; `POST` no (a retry makes a duplicate).

**Never:** Put an action in the address. Change data on a `GET`. Offer `DELETE` on a whole collection by accident. Use
`int` inside angle brackets. Use the result of `get` as a number without a `null` test.

**Traps seen:** Adding `42` to a `List<String>` does not compile. A list with no angle brackets gives
`Object cannot be converted`. `get(3)` on a list of three throws `IndexOutOfBoundsException`. `int p = map.get(missing)`
crashes, because `null` cannot go into an `int`. `/orders/abc` gets Spring's own `400` shape. The second `DELETE`
answers `404`, and that is not a bug.
:::
