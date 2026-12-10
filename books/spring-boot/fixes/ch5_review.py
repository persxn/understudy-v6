"""Fixes to chapter 5 after a reader review (2026-12-10).
Each pair must match exactly once; the script refuses to write if any does not."""
from pathlib import Path

BOOK = Path(__file__).resolve().parent.parent
EDITS = {
"ch5.md": [
# 18: "Class X" read like a class named X
("(Class X: `int`, `double` and `char` are plain values)",
 "(from your school Java: `int`, `double` and `char` are plain values)"),

# 4: why six files change, and why the menu
("`List<Receipt>`. The same change turns the array in `OrderRequest` into a list, and the same loop in `OrderService` keeps\nworking.\n",
 "`List<Receipt>`. The same change turns the array in `OrderRequest` into a list, and the same loop in `OrderService` keeps\n"
 "working. Six files change below. `OrderStore` is new, and `OrderController` uses it. The menu changes only to match: like\n"
 "the orders, it can grow, so it is a list too. Its JSON stays the same.\n"),

# 1: synchronized gets its own plain explanation (all() and find() are synchronized in programs.txt)
("`public synchronized void save(Receipt receipt)` | `synchronized` means: only one request may be inside this method at a time. Tomcat runs each request on its own worker (4.2). Two workers that `add` at the same moment can damage a list. `AtomicInteger` solved the same trouble for one number. Chapter 13 shows the damage happening.",
 "`public synchronized void save(Receipt receipt)` | `synchronized` is a word in front of a method. It means: only one request at a time may run any `synchronized` method of this object. A second request waits until the first one has finished. `all()` is `synchronized` too.\n"
 "`orders.add(receipt);` | Why wait? Tomcat runs each request on its own worker (4.2). Two workers that `add` at the same moment can damage a list. `AtomicInteger` solved the same trouble for one number. Chapter 13 shows the damage happening."),

# 2 + 1: the copy
("`return new ArrayList<>(orders);` | Return a *copy*. While one request writes its reply, another may add to `orders`. A list that changes while it is being read can fail. A copy cannot change.",
 "`return new ArrayList<>(orders);` | `new ArrayList<>(orders)` builds a new list with the same items: a *copy*. While one request writes its reply, another may add to `orders`, and a list that changes while it is being read can fail. `all()` is `synchronized`, so no `save` runs while the copy is made. After that, only this request holds the copy, so it cannot change."),

# 3: @Valid before and after
("`@NotEmpty List<@Valid OrderLine> lines` | `lines` is now a list. `@Valid` sits *inside* the angle brackets: it applies to each `OrderLine` in the list.",
 "`@NotEmpty List<@Valid OrderLine> lines` | `lines` is now a list. Before (chapter 4): `@NotEmpty @Valid OrderLine[] lines`. After: `@Valid` moves *inside* the angle brackets, in front of `OrderLine`. It means: the rules are checked for every `OrderLine` in the list."),

# 4: the menu row
("`List<Dish> menu()` | The menu is a list too. It builds the list with `add`, since the number of dishes is no longer fixed in the code.",
 "`List<Dish> menu()` | Only to match the orders: a menu can grow, so it is a list too. It builds the list with `add`, so there is no length to count. The JSON is the same."),

# 1: the "why" about the copy and about synchronized
("If another\nrequest adds an order during that time, the list changes under Jackson's feet and the reply can fail. A copy cannot\nchange. It costs one copying pass, which is cheap for a canteen.",
 "If another\nrequest adds an order during that time, the list changes while Jackson reads it, and the reply can fail. A copy cannot\n"
 "change, because only this request holds it. `all()` is `synchronized`, so the copy is made while no `save` runs. It costs\none copying pass, which is cheap for a canteen."),
("`synchronized` lets one request in\nat a time. The price",
 "`synchronized` lets only one\nrequest at a time run a `synchronized` method of the store. The price"),

# 17: the promise is kept in 5.3 (see below)
("(5.3\nasks why this is not a `404`.)",
 "(5.3\nsays why this is not a `404`.)"),

# technical: javac message of the wrong-type trap (matches ch5-c1-wrong step 1)
("Java refuses to *compile* the program. The message says what it tried: `add(String)` does not fit an `int`. No\n`Receipt` list can be given a `Dish` by mistake either.",
 "Java refuses to *compile* the program. The message says `no suitable method found for add(int)`: the list has an\n"
 "`add(String)`, and `int cannot be converted to String`. A `List<Receipt>` cannot be given a `Dish` by mistake either."),

# technical: the raw type warning (matches ch5-c1-wrong step 2)
("The warning says the list is a *raw type*: the type has no angle brackets. `Object cannot be converted to String` is\nthe real error. Always write the brackets.",
 "The warning talks about the *raw type* `List`: a list written without angle brackets. The real error is\n"
 "`incompatible types: Object cannot be converted to String`. Always write the brackets."),

# 5: Map against HashMap
("`prices.put(\"Idli\", 30);` | Store a pair. The map key goes first.",
 "`new HashMap<>()` | `HashMap` is the class we build. `Map` is the type we talk to, as `List` and `ArrayList` in 5.1 (3.2: we name the interface, not the class).\n"
 "`prices.put(\"Idli\", 30);` | Store a pair. The map key goes first."),

# 19: define "key" once
("A `Map` stores pairs: a **map key** (the order number) and the **value** it leads to (the receipt).",
 "A `Map` stores pairs: a **map key** (the order number; we also say just *key*) and the **value** it leads to (the receipt)."),

# 6: how a key becomes a shelf
("So to find a key you look at one shelf only, whatever the number of pairs. For an\n`Integer` key in a new `HashMap`, the shelf is \"the key divided by 16, remainder\" (there are 16 shelves at the start):",
 "So to find a key you look at one shelf only, whatever the number of pairs. To choose the shelf, Java first turns any\n"
 "key into a number. For an `Integer` key, that number is the value itself (a `String` key gets a number worked out from\n"
 "its letters). A new `HashMap` has 16 shelves, and the shelf is \"that number divided by 16, remainder\":"),

# 7: "worst case" was never defined
("**Step 3: a list in the worst case.** For a list we count comparisons instead:",
 "**Step 3: counting a list's comparisons.** A list has no shelves, so we count comparisons:"),

# 8: name the exception class
("A new\nmethod `find` looks it up, and a missing order becomes an exception of its own kind, which `ApiErrors` (4.3) turns into\na `404`:",
 "A new\nmethod `find` looks it up. For a missing order, `find` throws `OrderNotFoundException`, a class we write ourselves,\nand `ApiErrors` (4.3) turns it into a `404`:"),
("The missing order is reported by an exception of our own kind (4.2), so the controller stays free of `if` and error text.",
 "The missing order is reported by throwing `OrderNotFoundException`, the class we wrote (4.2), so the controller stays free of `if` and error text."),

# 9: values()
("`values()` gives all the values as a group. A new `ArrayList` copies them into a list, which is what `all()` returns.",
 "`values()` gives all the receipts, without their keys. A new `ArrayList` copies them into a list, which is what `all()` returns."),

# 10: ApiErrors, not "the advice"
("It climbs the call stack (4.2) and the advice catches it.",
 "It climbs the call stack (4.2) and `ApiErrors` catches it."),

# 11: three-quarters full
("because the map makes more shelves when it is\nmore than three-quarters full: it doubles the shelves and moves each pair to its new shelf.",
 "because the map makes more shelves when it holds\nmore pairs than three-quarters of the number of shelves (over 12 pairs on 16 shelves): it doubles the shelves and moves\neach pair to its new shelf."),

# 12: the bit mixing moves into the Under the hood fold
("That is the whole trick. (Real `HashMap` code mixes the key's bits first,\nand it uses the `Integer`'s own value as the starting number. For the small keys of Lunchbox the result is this same\nremainder.)",
 "That is the whole trick."),
("Keys should not change. That is also why records are good map keys.\n:::",
 "Keys should not change. That is also why records are good map keys.\n\n"
 "**The real calculation.** `HashMap` also mixes the bits of the key's number before it takes the remainder. For the small\n"
 "order numbers of Lunchbox the mixing changes nothing, so the shelf is still `id % 16`.\n:::"),

# 13: null into an int
("**A `null` where a number is expected.** Putting the result of `get` straight into an `int` makes Java turn an\n`Integer` that does not exist into an `int`:",
 "**A `null` where a number is expected.** `get` answers `null` for a missing map key, and `null` cannot go into an `int`,\nso Java crashes:"),
("The second crashed with a `NullPointerException`; the message names\nthe culprit: `Map.get(Object)` returned `null`.",
 "The second crashed with a `NullPointerException`; the message says\nwhich call gave the `null`: `Map.get(Object)`."),

# 14: GET changes nothing
("4.1 said that a `GET` must be safe to repeat: browsers retry it,",
 "4.1 said that a `GET` must change nothing, which makes it safe to repeat: browsers retry it,"),

# 15: the phone cannot know 101, so it looks
("@ Phone: no answer, so it asks again // It cannot tell what happened.\n",
 "@ Phone: no answer, so it asks again // It cannot tell what happened, and it never saw the number 101.\n"),
("Lunchbox -> Phone: 201 + receipt 102 // A second order. POST is not idempotent.\nPhone -> Lunchbox: DELETE /orders/101 // Cancel the extra one.\n",
 "Lunchbox -> Phone: 201 + receipt 102 // A second order. POST is not idempotent.\n"
 "Phone -> Lunchbox: GET /orders // Did the first try arrive too? The phone looks.\n"
 "Lunchbox -> Phone: 200 + receipts 101 and 102 // Both are Asha's. Now the phone knows the number 101.\n"
 "Phone -> Lunchbox: DELETE /orders/101 // Cancel the extra one.\n"),

# 16: match the grid
("Four HTTP methods then serve every resource.",
 "A few HTTP methods then serve every resource."),

# 17: the answer, in 5.3's why
("**Why a status code for each outcome?** The phone's code",
 "**Why does an empty `GET /orders` answer `200` and not `404` (5.1)?** The address `/orders` names the collection, and the\n"
 "collection exists even when it holds no orders, so the reply is `200` with `[]`. A `404` is for an address that names\n"
 "nothing, such as `/orders/999`.\n\n"
 "**Why a status code for each outcome?** The phone's code"),

# 20: cheat sheet
("**Maps:** `Map<Integer, Receipt> m = new LinkedHashMap<>();` · `put(k, v)` · `get(k)` (`null` if absent) · `remove(k)`\n· `containsKey` · `values()`. A map key appears once. Lookup does not slow down as the map grows; a list search does.",
 "**Maps:** `Map<Integer, Receipt> m = new LinkedHashMap<>();` · `put(k, v)` · `get(k)` (`null` if absent) · `remove(k)`\n"
 "· `containsKey` · `values()`. `Map` is the type to talk to; `HashMap` and `LinkedHashMap` are classes to build. A map key\n"
 "appears once. Lookup does not slow down as the map grows; a list search does.\n\n"
 "**The store:** Every store method is `synchronized`: one request at a time runs any of them. `new ArrayList<>(orders)`\n"
 "builds a new list with the same items, a copy. `all()` returns the copy, so the reply cannot change while it is written."),
("HTTP method: `GET /orders`, `GET /orders/{id}`, `POST /orders`, `DELETE /orders/{id}`.",
 "HTTP method: `GET /orders`, `GET /orders/{id}`, `POST /orders`, `DELETE /orders/{id}`. `@DeleteMapping(\"/orders/{id}\")`\n"
 "answers `DELETE`. Its method returns `ResponseEntity.noContent().build()`: `204`, no body (the type is `ResponseEntity<Void>`)."),
("**Never:** an action in the address; change data on a `GET`; offer `DELETE` on a whole collection by accident; use\n`int` inside angle brackets; use the result of `get` as a number without a `null` test.",
 "**Never:** Put an action in the address. Change data on a `GET`. Offer `DELETE` on a whole collection by accident. Use\n"
 "`int` inside angle brackets. Use the result of `get` as a number without a `null` test."),
("**Traps seen:** `List<String>.add(42)` · raw `List` (`Object cannot be converted`) · `get(3)` of three ·\n`int p = map.get(missing)` · `/orders/abc` → Spring's own 400 shape · second `DELETE` → 404 (not a bug).",
 "**Traps seen:** Adding `42` to a `List<String>` does not compile. A list with no angle brackets gives `Object cannot be\n"
 "converted`. `get(3)` on a list of three throws `IndexOutOfBoundsException`. `int p = map.get(missing)` crashes, because\n"
 "`null` cannot go into an `int`. `/orders/abc` gets Spring's own `400` shape. The second `DELETE` answers `404`, and that\n"
 "is not a bug."),
],
}

problems = []
results = {}
for name, pairs in EDITS.items():
    path = BOOK / name
    text = path.read_text(encoding="utf-8", newline="")
    for i, (old, new) in enumerate(pairs, 1):
        n = text.count(old)
        if n != 1:
            problems.append(f"{name} pair {i}: matches {n} times: {old[:70]!r}")
        else:
            text = text.replace(old, new)
    results[path] = text

if problems:
    print("REFUSING TO WRITE:")
    print("\n".join(problems))
    raise SystemExit(1)
for path, text in results.items():
    path.write_text(text, encoding="utf-8", newline="")
    print("wrote", path)
