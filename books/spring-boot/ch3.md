+++
num = 3
title = "Objects that build objects"
promise = "After this chapter you can split an app into parts that each do one job, let Spring create and connect them (dependency injection), and read and fix the three classic start-up failures: a missing part, two candidates for one place, and a loop."
time = "4 hours"
+++

::: open
**The story so far.** Lunchbox 0.2 answers `/menu` with JSON, but the prices are typed inside the controller.
The canteen wants **exam-week prices** (₹5 off everything) during exams, and you want to **test** the menu
without the real price list. Both need the same thing: the menu code must stop *making* its own price list, so
that a different one can be put in from outside.

**The one picture of this chapter: plugs and sockets.**

::: svg caption="Plugs and sockets. Each constructor parameter is a socket of some shape (a type). Each part is a plug of a shape. Spring's job is to plug every socket, starting from the parts that need nothing."
<svg viewBox="0 0 360 260" role="img" aria-label="MenuController needs MenuService; MenuService needs a PriceList; NormalPrices and ExamWeekPrices both fit the PriceList socket">
<g font-size="13">
<rect x="96" y="8" width="168" height="48" rx="8" fill="#63e6be" stroke="#141414" stroke-width="3"/>
<text x="180" y="30" text-anchor="middle" font-weight="800" style="fill:#141414">MenuController</text>
<text x="180" y="47" text-anchor="middle" font-size="11.5" class="mono" style="fill:#141414">socket: MenuService</text>
<path d="M180 56 V86" class="stroke" stroke-width="3" fill="none"/><path d="M174 80 l6 8 l6 -8" class="stroke" stroke-width="3" fill="none"/>
<rect x="96" y="90" width="168" height="48" rx="8" fill="#74c0fc" stroke="#141414" stroke-width="3"/>
<text x="180" y="112" text-anchor="middle" font-weight="800" style="fill:#141414">MenuService</text>
<text x="180" y="129" text-anchor="middle" font-size="11.5" class="mono" style="fill:#141414">socket: PriceList</text>
<path d="M180 138 V168" class="stroke" stroke-width="3" fill="none"/>
<rect x="150" y="164" width="60" height="18" rx="3" fill="#ffbe0b" stroke="#141414" stroke-width="2.5"/>
<text x="180" y="177" text-anchor="middle" font-size="11" style="fill:#141414">PriceList</text>
<path d="M180 182 L90 206 M180 182 L270 206" class="stroke" stroke-width="2.5" fill="none" stroke-dasharray="5 4"/>
<rect x="10" y="206" width="160" height="46" rx="8" fill="#ffe066" stroke="#141414" stroke-width="3"/>
<text x="90" y="227" text-anchor="middle" font-weight="800" style="fill:#141414">NormalPrices</text>
<text x="90" y="244" text-anchor="middle" font-size="11.5" style="fill:#141414">plug: PriceList</text>
<rect x="190" y="206" width="160" height="46" rx="8" fill="#ffe066" stroke="#141414" stroke-width="3" stroke-dasharray="6 4"/>
<text x="270" y="227" text-anchor="middle" font-weight="800" style="fill:#141414">ExamWeekPrices</text>
<text x="270" y="244" text-anchor="middle" font-size="11.5" style="fill:#141414">plug: PriceList</text>
</g>
</svg>
:::

Every question in this chapter is a question about the plugs and sockets. Who decides which plug goes in? What
if no plug fits a socket? Two plugs fit? A part's socket needs a part that needs the first part?

::: readiness
Can you write a class whose constructor takes another object and keeps it in a field? || `class MenuService { private PriceList p; MenuService(PriceList p) { this.p = p; } }`. If not, revise constructors and `this`. ||
Do you know why a class should not create its own helpers with `new`? || Because then nothing outside can swap the helper (for exam-week prices or a test); passing it in through the constructor fixes that. || inject
Can you write an interface and two classes that implement it? || `interface PriceList { int priceOf(String d); }` and `class NormalPrices implements PriceList {…}`. || interfaces
Do you know what Spring's container, a bean and `@Component` are? || The container creates and connects objects; each object it manages is a bean; `@Component` marks a class for it to create. || spring-di
:::
:::

## 3.1 Who makes the price list?
{id=inject teaches=coupling,dependency-injection needs=class,object,method time=35}

::: already
Can you explain why `private NormalPrices prices = new NormalPrices();` is a problem and fix it with a
constructor? Then [skip to 3.2](#interfaces).
:::

::: question
Here is Lunchbox's menu code, without the web part so we can see it clearly. During exams the canteen wants
different prices, and for testing you want fixed fake prices. How many places must change, and could the
choice be made *without editing `MenuService` at all*?

::: code code/ch3/c1/Tight.java
:::
:::

::: breath
`MenuService` makes its own price list with `new`, so it is stuck with that one. Instead, let it **ask for** a
price list in its constructor, and let whoever creates the `MenuService` decide which one to give it. That is
**dependency injection**.
:::

::: build
Run the code above. It works:

::: run ch3-c1
:::

The problem is one line: `private NormalPrices prices = new NormalPrices();`. `MenuService` **chooses** its
price list, **makes** it, and **hides** it. To use exam-week prices you would have to open `MenuService` and edit
it, every exam, and again after. Two classes that cannot be changed separately are **tightly coupled**.

Move the choice out. `MenuService` should *say what it needs* and accept it from outside:

::: piece Piece 11: ask for it, don't make it
::: try
goal: Change `MenuService` so that it has no `new NormalPrices()` inside it. It should receive a `NormalPrices` through its constructor. `main` creates the `NormalPrices` and passes it in.
expect: Idli: 30
Dosa: 40
Vada: 25
hint: Replace the field's initialiser with a plain field: `private NormalPrices prices;`
hint: Add a constructor `MenuService(NormalPrices prices) { this.prices = prices; }`.
hint: In `main`: `NormalPrices prices = new NormalPrices(); MenuService menu = new MenuService(prices);`
:::

::: code code/ch3/c2/Injected.java from=code/ch3/c1/Tight.java
:::

::: steps
`private NormalPrices prices;` | The field stays, but `MenuService` no longer fills it itself.
`MenuService(NormalPrices prices) { this.prices = prices; }` | The constructor *asks* for the price list. Anyone creating a `MenuService` must hand one over.
`NormalPrices prices = new NormalPrices();` in `main` | The **choice** now happens outside, in the code that assembles the program.
`new MenuService(prices)` | The price list is **injected**: passed in from outside.
:::
:::

::: run ch3-c2
:::

Same output: nothing broke. But the decision moved. `MenuService` now only says "I need a price list"; `main`
decides which. Half the problem is solved. (Why only half? The constructor still demands exactly a
`NormalPrices`. Section 3.2 fixes that.)

::: analogy
A cook who grows her own vegetables in the kitchen is stuck with whatever grows there. A cook who says "bring me
vegetables" can cook with whatever the supplier brings: fresh, cheap or, for a test run, plastic ones.
**Where it stops being true:** a supplier can bring anything; Java checks the type, so `MenuService` can only be
given something that really is a price list.
:::
:::

::: names
::: define coupling
term: Coupling
plain: How much one class depends on the details of another. Tight coupling: changing or swapping one forces you to edit the other.
textbook: Coupling is the degree of interdependence between software modules; tightly coupled modules cannot be changed, replaced or tested independently of each other.
confused: Some dependence is unavoidable (`MenuService` needs prices). The problem is depending on one *particular* class, made in one particular place.
:::

::: define dependency-injection
term: Dependency injection
plain: Giving an object the other objects it needs (its dependencies) from outside, usually through its constructor, instead of it creating them.
textbook: Dependency injection is a technique in which an object receives the objects it depends on from an external source rather than constructing them itself; constructor injection supplies them as constructor parameters.
letters: Often shortened to **DI**.
read: When it is done through the constructor, as here, it is called **constructor injection**.
confused: Not a Spring feature: piece 11 is DI with no framework at all. Spring only *automates* it (3.4).
:::
:::

::: watch
::: frames
**Before (piece 11's left side).** `main` → `new MenuService()` → *inside*, `MenuService` runs
`new NormalPrices()`. Only `MenuService` knows which price list exists.
---
**After, step 1.** `main` runs `new NormalPrices()`. The price list exists before the menu does.
---
**After, step 2.** `main` runs `new MenuService(prices)`. The constructor stores the price list it was given.
---
**After, step 3.** `menu.print()` uses `prices.priceOf(...)`. `MenuService` does not know or care who made the
price list: only that it has one.
---
**What moved.** The `new NormalPrices()` line moved from inside `MenuService` to `main`. The *choice* moved with
it: from the class that uses the part to the code that assembles the program.
:::
:::

::: why
**Why is "making its own" a problem, if it works?** Because a class that makes its parts can only ever have
those parts. Three things then become impossible without editing it: a different version (exam-week prices), a
fake for testing (fixed prices so a test knows the answer), and a part that is expensive to make and should be
shared (one price list for the whole app, not one per menu).

**Why the constructor, and not a setter method?** A constructor parameter **cannot be forgotten**: Java will not
create a `MenuService` without a price list. With a setter, a `MenuService` could exist with no price list and
crash later, far from the cause. The constructor also lets the field be `final` (it is, in Spring's version):
set once, never changed.

**Why is it called "injection"?** The dependency is put in from outside, like an injection, rather than grown
inside. The name comes from a 2004 article (see the field study).
:::

::: worked kind=find-coupling title="Find the coupling and remove it"
**Question.** `class OrderService { private Printer printer = new Printer(); void place(String dish) { printer.print("Order: " + dish); } }`. Rewrite it with constructor injection and show the line that now assembles it.

::: steps
Find the `new` inside the class: `private Printer printer = new Printer();`. | A `new` for a helper inside a class is where the choice is hidden.
Remove the `new`; keep the field: `private Printer printer;`. | The class will receive the printer instead.
Add a constructor that receives it: `OrderService(Printer printer) { this.printer = printer; }`. | The parameter is the "socket": it states what is needed.
Leave `place` unchanged. | Using the printer does not depend on who made it.
The assembling code now chooses: `OrderService orders = new OrderService(new Printer());`. | The `new Printer()` moved outside.
**Final:** `class OrderService { private Printer printer; OrderService(Printer printer) { this.printer = printer; } void place(String dish) { printer.print("Order: " + dish); } }`, assembled with `new OrderService(new Printer())`. |
:::
:::

::: turn
::: q type=choice kind=find-coupling
q: Which line in this class makes it tightly coupled to one particular helper?<br>`class Bill {`<br>`  private TaxTable tax = new TaxTable();`<br>`  int total(int amount) { return amount + tax.on(amount); }`<br>`}`
choice: class Bill {
choice: private TaxTable tax = new TaxTable();
choice: int total(int amount) { return amount + tax.on(amount); }
answer: 2
hint: Where is a helper object *created*?
hint: Look for `new` applied to a helper class.
solution: **`private TaxTable tax = new TaxTable();`**: `Bill` makes its own `TaxTable`, so no other tax table (or a fake for testing) can ever be used without editing `Bill`.
:::

::: q type=explain kind=find-coupling
q: Why is constructor injection safer than giving the object a setter method like `setPrices(...)`?
keys: cannot create without it => (cannot|can't|must|impossible|won't).{0,40}(without|forget|create|construct)|forget | object is never half-ready / no later crash => (null|crash|later|half|incomplete|missing) | field can be final => final|never change|set once
hint: With a setter, what could someone forget to do?
hint: When would that mistake show up: at creation, or later?
solution: With constructor injection Java cannot create the object without its dependency, so it can never exist half-ready; with a setter you can forget the call and get a crash (often a `NullPointerException`) later, far from the cause. The field can also be `final`, set once and never changed.
:::
:::

::: change
**A fake for testing.** Write `class FakePrices` with the same method `priceOf` returning `1` for everything.
Can you pass it to piece 11's `MenuService`? No: its constructor demands a `NormalPrices`, and a `FakePrices` is
not one. The socket is still shaped like one particular plug. The next section changes the socket's shape.
:::

::: wrong
::: trap
**Calling `new` inside a constructor** (`MenuService() { prices = new NormalPrices(); }`) is the same tight
coupling, moved one line down.
:::

::: trap
**Forgetting `this.`**: `MenuService(NormalPrices prices) { prices = prices; }` assigns the parameter to itself;
the field stays `null` and the first `priceOf` call crashes with `NullPointerException`.
:::
:::

::: real
Find a class you wrote for school with a `new` inside it for a helper object (a `Scanner` is a common one). Ask:
could this class be tested with a different helper? Rewrite it to receive the helper through its constructor.
:::

::: hood The "new" still happens somewhere
DI does not remove `new`; it gathers all of them in one place, the code that assembles the program (here `main`).
That place is called the **composition root**. In a small program it is a few lines. In a program with two
hundred parts it is two hundred lines, in exactly the right order: parts that need nothing first, then the parts
that need them. Writing and maintaining that by hand is the job Spring takes over in 3.4. Some teams prefer to
keep it by hand anyway ("pure DI"): it is explicit, fast, and compiler-checked.
:::

::: keep
- **Tight coupling**: a class that makes its own helpers with `new` can never use a different one without being edited.
- **Dependency injection**: receive what you need (through the constructor); the assembling code decides what to give.
- Constructor injection cannot be forgotten, and the field can be `final`.

::: cards
What makes `MenuService` tightly coupled to `NormalPrices`? || It creates it itself (`new NormalPrices()` inside), so no other price list can be used.
What is dependency injection? || Giving an object its dependencies from outside (usually the constructor) instead of it creating them.
Why prefer constructor injection over setters? || The object can't exist without its dependencies, and the field can be final.
What is the composition root? || The one place where the program's objects are created and connected (here `main`).
Name three things DI makes possible. || Swapping a version, using a fake in tests, sharing one expensive object.
:::
:::

## 3.2 Interfaces: one socket, many plugs
{id=interfaces teaches=interface,implementation needs=dependency-injection time=35 code=interfaces}

::: already
Can you write an interface with two implementations and pass either into one constructor? Then
[skip to 3.3](#container).
:::

::: question
Piece 11's `MenuService` asks for a `NormalPrices`, so it cannot take exam-week prices or a fake. How can a
constructor ask for "any price list at all", whichever class it is?
:::

::: breath
Write an **interface**: a named list of methods with no code, `interface Prices { int priceOf(String dish); }`.
Any class that promises to have those methods (`implements Prices`) can be passed wherever a `Prices` is asked
for.
:::

::: build
::: piece Piece 12: ask for a shape, not a class
::: code code/ch3/c3/Interfaces.java from=code/ch3/c2/Injected.java
:::

::: steps
`interface Prices { int priceOf(String dish); }` | The **shape** of a price list: one method, its name, what it takes and returns. No body.
`class NormalPrices implements Prices` | A promise: "I have every method `Prices` lists." The compiler checks the promise.
`public int priceOf(String dish)` | Interface methods are public, so the implementing method must be `public` too.
`class ExamWeekPrices implements Prices` | A second class with the same shape and different numbers.
`MenuService(Prices prices)` | The socket now has the *interface* shape: any class that implements `Prices` fits.
`new MenuService(new NormalPrices())`, `new MenuService(new ExamWeekPrices())` | Same `MenuService` code, two different plugs.
:::
:::

::: run ch3-c3
:::

`MenuService` was not edited between the two lists. It never says `NormalPrices` or `ExamWeekPrices` any more; it
only knows `Prices`. That is the full fix: **depend on the interface, inject the implementation.**
:::

::: names
::: define interface
term: Interface
plain: A named list of methods with no code: a shape that classes can promise to fit.
textbook: An interface is a reference type that declares a set of abstract methods (and optionally constants and default methods) that implementing classes must provide; a variable of an interface type can refer to an object of any implementing class.
read: "Prices is an interface" is said like "Prices is a contract".
confused: An interface has no fields that change and you cannot `new` it: `new Prices()` does not compile. Not to be confused with a user interface (the screen).
:::

::: define implementation
term: Implementation
plain: A class that provides the code for every method an interface lists (`class NormalPrices implements Prices`).
textbook: An implementation of an interface is a concrete class that declares `implements` for the interface and defines all of its abstract methods.
confused: "Implementation" also means "the code behind something" in general. Here it means a class that fits an interface.
:::
:::

::: watch
::: frames
**1.** `Prices` is declared: one method shape, `int priceOf(String)`. No code.
---
**2.** `NormalPrices implements Prices` and `ExamWeekPrices implements Prices`: the compiler checks each has a
`public int priceOf(String)`.
---
**3.** `MenuService(Prices prices)` accepts anything whose type is `Prices`.
---
**4.** `new MenuService(new NormalPrices())`: the socket gets the normal plug. `priceOf("Idli")` runs
`NormalPrices`' code: 30.
---
**5.** `new MenuService(new ExamWeekPrices())`: same socket, other plug. `priceOf("Idli")` runs
`ExamWeekPrices`' code: 25. `MenuService` itself never changed.
:::
:::

::: why
**Why can a `Prices` variable hold a `NormalPrices` object?** Because `implements Prices` is a promise the
compiler has checked: every method you could call on a `Prices` exists on a `NormalPrices`. So treating it as a
`Prices` is always safe. Java decides which `priceOf` runs *while the program runs*, by looking at the real
object: that is why the same line gave 30 and then 25.

**Why not just write `MenuService(Object prices)`?** Then `prices.priceOf(...)` would not compile: `Object` has
no such method. The interface is exactly as wide as it needs to be: any price list, but only price lists.

**Why does this matter so much for frameworks?** Spring's own parts talk to each other through interfaces, which
is how you can replace almost any piece of Spring with your own implementation, and how Spring can hand you a
"stand-in" object (a proxy, chapter 8) that looks like yours from the outside.
:::

::: worked kind=fits-socket title="Which plugs fit the socket?"
**Question.** `interface Prices { int priceOf(String dish); }`. Which of these can be passed to
`new MenuService(...)` whose constructor is `MenuService(Prices prices)`? (a) `class A implements Prices { public int priceOf(String d) { return 1; } }` (b) `class B { public int priceOf(String d) { return 2; } }` (c) `class C implements Prices { public int price(String d) { return 3; } }`

::: steps
The socket's type is `Prices`, so a plug must be a class that **declares** `implements Prices` and compiles. | Java checks the promise, not just the method names.
(a) declares `implements Prices` and has `public int priceOf(String)`: compiles, fits. | Promise made and kept.
(b) has the right method but never says `implements Prices`: it is not a `Prices`. Does not fit. | Same shape is not enough without the promise.
(c) promises `implements Prices` but its method is called `price`, not `priceOf`: the class itself does not compile. | Promise made, not kept: compile error.
**Final:** only **(a)** fits. (b) made no promise; (c) broke its promise. |
:::
:::

::: turn
::: q type=choice kind=fits-socket
q: `interface Printer { void print(String text); }`. A constructor is `OrderService(Printer printer)`. Which class can be passed in?
choice: class ScreenPrinter { public void print(String text) { System.out.println(text); } }
choice: class SlipPrinter implements Printer { public void print(String text) { System.out.println("[slip] " + text); } }
choice: class FakePrinter implements Printer { public void show(String text) { } }
answer: 2
mistake: 1 => It has the right method, but does it promise to be a `Printer`?
mistake: 3 => It promises `implements Printer` but has no `print(String)` method, so it does not compile.
hint: A plug must declare `implements Printer` *and* keep the promise.
hint: Check each class for both.
solution: Only **`SlipPrinter`** both declares `implements Printer` and has `public void print(String)`. `ScreenPrinter` never promised; `FakePrinter` broke its promise and does not compile.
:::

::: q type=number kind=fits-socket
q: Piece 12 runs `new MenuService(new ExamWeekPrices())` and calls `print()`. `ExamWeekPrices.priceOf` returns 25 for Idli, 35 for Dosa and 20 for anything else. What number is printed after `Vada: `?
answer: 20
mistake: 25 => That is `NormalPrices`' price for Vada. Which object was passed in?
hint: Which class's `priceOf` runs: the variable's type, or the real object's class?
hint: The real object is an `ExamWeekPrices`. What does it return for anything that is not Idli or Dosa?
solution: The object passed in is an `ExamWeekPrices`, so its `priceOf` runs; Vada is "anything else": **20**.
:::
:::

::: change
**Add a fake.** Write `class FakePrices implements Prices { public int priceOf(String dish) { return 1; } }`
and pass it in. Every price prints as 1: a test can now check `MenuService`'s loop with numbers it knows, without
the real price list. Three plugs, one socket, zero edits to `MenuService`.
:::

::: wrong
::: trap
**`priceOf` without `public` in the implementing class** gives "attempting to assign weaker access privileges;
was public". Interface methods are public, so implementations must be too.
:::

::: trap
**`new Prices()`** does not compile: an interface has no code to run. Create an implementation.
:::

::: trap
**Exam trap: "an interface is a class".** It is a type, like a class, but it cannot be instantiated and (apart
from `default` methods) has no method bodies.
:::
:::

::: real
Java's own library is full of this. `List` is an interface; `ArrayList` and `LinkedList` implement it. Write
`List<String> names = new ArrayList<>();` and later change only the right-hand side: the rest of the code never
knew which list it had.
:::

::: hood How Java picks the method at run time
For `prices.priceOf("Idli")`, the compiler only checks that `Prices` has `priceOf`. The running JVM looks at the
actual object's class and calls *its* `priceOf`. This is **dynamic dispatch**. It costs almost nothing: the JVM
keeps a table of methods per class, and its JIT compiler often notices that only one implementation is ever used
at a call site and calls it directly. So "programming to interfaces" is not a speed trade-off in practice.
:::

::: keep
- An **interface** lists method shapes; an **implementation** declares `implements` and provides them.
- Depend on the interface (`MenuService(Prices p)`), inject an implementation: normal, exam-week or fake.
- The running object's class decides which method runs.

::: cards
What is an interface? || A named list of method shapes with no code; a type that classes promise to fit.
Can you write `new Prices()` for an interface `Prices`? || No. Interfaces cannot be instantiated; create an implementing class.
What makes a class fit a `Prices` socket? || Declaring `implements Prices` and providing every listed method (public).
Which `priceOf` runs for `Prices p = new ExamWeekPrices(); p.priceOf("Idli")`? || ExamWeekPrices': the real object's class decides (dynamic dispatch).
"Depend on the ____, inject the ____." || Interface; implementation.
:::
:::

## 3.3 A container you can read
{id=container teaches=inversion-of-control,container,bean needs=interface,reflection,framework time=40 code_glosses=generics}

::: already
Can you explain how a container decides the order to create objects, and what "singleton" means here? Then
[skip to 3.4](#spring-di).
:::

::: question
With DI, `main` must create every object in the right order: the price list before the menu, the menu before the
controller. With 3 parts that is 3 lines; with 200 parts it is 200 lines, and the order matters. Could a program
read the constructors and work out the order itself?
:::

::: breath
Yes. A **container** is given the list of classes. To make one, it looks at its constructor's parameter types,
makes those first (the same way), then calls the constructor. It remembers what it made, so each part is made
**once** and shared.
:::

::: build
This uses chapter 2's reflection: a `Class` object can list its constructors, and a constructor can list its
parameter types and be called with `newInstance`.

::: piece Piece 13: a dependency-injection container in 30 lines
::: code code/ch3/c4/MiniContainer.java
:::

::: steps
`static Class<?>[] components = { MenuService.class, NormalPrices.class };` | The classes the container may create. (`Class<?>` means "a `Class` object for some class".) Spring finds this list by scanning packages; we just write it.
`if (wanted.isInstance(made[i])) return made[i];` | Already made one that fits? Reuse it. Each part is made **once**.
`if (wanted.isAssignableFrom(c))` | Does class `c` fit the wanted type? True if `c` *is* it or *implements* it: `NormalPrices` fits a `Prices` socket.
`Class<?>[] needs = k.getParameterTypes();` | Read the sockets: the constructor's parameter types.
`parts[j] = get(needs[j]);` | **Make each needed part first**, by calling `get` again. This one line decides the order.
`k.newInstance(parts)` | Call the constructor with the parts: constructor injection, done by a program.
`throw new Exception("No component for …")` | No listed class fits the socket.
:::
:::

::: run ch3-c4
:::

Read the first two lines. We asked for a `MenuService`; the container saw its socket wanted a `Prices`, made
`NormalPrices` **first**, then `MenuService`. Nobody wrote that order. And the last line: asking twice gave the
**same object**.

Our `main` no longer contains a single `new` for the program's parts. It asks the container. Control over
creating and connecting objects has moved from our code to the container: that reversal has a name.
:::

::: names
::: define inversion-of-control
term: Inversion of control
plain: Handing control of something your code used to do (calling methods, creating objects) to a framework, which then calls your code.
textbook: Inversion of control (IoC) is a design principle in which the flow of control, or the creation and wiring of objects, is delegated from application code to a framework or container.
letters: Often written **IoC**.
confused: IoC is the general idea (2.2's "a framework calls you" is IoC too); **dependency injection** is one way of doing it, for object creation.
:::

::: define container
term: Container
plain: The part of a framework that creates your objects, gives each one the objects it needs, and keeps them.
textbook: An IoC container is a framework component that instantiates application objects, resolves and injects their dependencies, and manages their lifecycle.
read: Also "DI container" or "IoC container". Spring's is called the **application context** (3.4).
confused: Not Tomcat (a "servlet container", 2.3), and not a Docker container (chapter 11). Three different "containers".
:::

::: define bean
term: Bean
plain: Spring's word for an object its container creates and manages.
textbook: In Spring, a bean is an object that is instantiated, assembled and managed by the Spring IoC container.
read: The name is a Java joke: Java is coffee, and objects are its beans. It has nothing to do with older "JavaBeans" rules.
confused: An object you make with `new` yourself is not a bean, even if its class is labelled: only what the container made and holds.
:::
:::

::: watch
::: seq title="get(MenuService.class), step by step"
lanes: main | Container | Classes
main -> Container: get(MenuService) // We ask for a MenuService.
@ Container: made a MenuService already? no // First, the reuse check.
@ Container: MenuService fits; its socket: Prices // `getParameterTypes()` on MenuService's constructor.
Container -> Container: get(Prices) // **Recursion**: make what is needed first, the same way.
@ Container: NormalPrices fits Prices; no sockets // `isAssignableFrom`: NormalPrices implements Prices. Its constructor needs nothing.
Container -> Classes: new NormalPrices() // `newInstance()` → prints "made NormalPrices".
Container -> Classes: new MenuService(prices) // Back up one level: now the socket can be filled → "made MenuService".
Container -> main: the MenuService // Returned, with its price list plugged in.
main -> Container: get(MenuService) again // A second request…
Container -> main: the same object // …finds it in `made` and returns it: one shared instance.
:::
:::

::: why
**Why does the recursion give the right order?** Because an object cannot be built until its parts exist, and
`get` refuses to call a constructor until it has built every part. So the parts that need nothing are always made
first, whatever order the classes were listed in. (The list said `MenuService` first; `NormalPrices` was still
made first.)

**Why make each part only once?** Most parts are services with no changing data of their own: one price list is
enough for the whole program, and making 600 of them for 600 visitors would waste memory and time. Sharing is
the default. One instance per container is called **singleton** scope.

**Why does the container need the interface to fit?** `isAssignableFrom` is the compiler's "does the plug fit the
socket?" check, asked while running. Interfaces (3.2) are what let one socket accept several plugs, and that is
also where the container's hard questions start: see "Change one thing".
:::

::: worked kind=build-order title="Predict the container's order"
**Question.** Classes: `Controller(Service s)`, `Service(Repo r, Clock c)`, `Repo()`, `Clock()`. The list is
`{ Controller, Service, Repo, Clock }`. You call `get(Controller.class)`. In which order are objects made?

::: steps
`get(Controller)`: its socket is `Service`, so first `get(Service)`. | Nothing is made until its parts exist.
`get(Service)`: sockets `Repo`, `Clock`, in parameter order. First `get(Repo)`. | Parts are made left to right.
`get(Repo)`: no sockets → **made Repo** (1st). | A part that needs nothing is made at once.
Back in `Service`: next socket, `get(Clock)`: no sockets → **made Clock** (2nd). | Second parameter.
Both of `Service`'s parts exist → **made Service** (3rd). | Now its constructor can run.
`Controller`'s part exists → **made Controller** (4th). | The thing you asked for comes last.
**Final:** Repo, Clock, Service, Controller. |
:::
:::

::: turn
::: q type=text kind=build-order
q: Classes: `Shop(Menu m, Till t)`, `Menu(Prices p)`, `Prices()`, `Till()`. You call `get(Shop.class)`. Write the order objects are made, as names separated by commas.
answer: Prices, Menu, Till, Shop
accept: Prices,Menu,Till,Shop|prices, menu, till, shop
mistake: Shop, Menu, Prices, Till => That is the order things are *asked for*. Objects are *made* only after their parts exist.
mistake: Prices, Till, Menu, Shop => `Menu` is the first parameter of `Shop`, so its whole chain finishes before `Till` is started.
hint: Nothing is made until all its parameters exist; parameters are handled left to right.
hint: Shop's first socket is Menu, and Menu needs Prices.
solution: `get(Shop)` → first socket `Menu` → its socket `Prices` → **Prices** made; then **Menu**; back in Shop, second socket → **Till**; finally **Shop**. Order: **Prices, Menu, Till, Shop**.
:::

::: q type=number kind=build-order
q: A container makes each class at most once. `A(B b, C c)`, `B(C c)`, `C()`. You call `get(A.class)`. How many objects are made in total?
answer: 3
mistake: 4 => `C` is needed twice, but the container reuses the one it made.
hint: Which class is needed twice?
hint: A singleton container reuses what it already made.
solution: C is made once (for B) and reused (for A): C, B, A. **3** objects.
:::
:::

::: change
**Two plugs for one socket.** List `ExamWeekPrices` before `NormalPrices` and run the same container:

::: run ch3-c4-two
:::

It silently chose `ExamWeekPrices`, simply because it came first in the list. **Nobody asked for exam-week
prices.** A container that guesses is dangerous: the menu would be wrong and nothing would say so. Spring makes
the opposite choice: it **refuses to start** and tells you (3.5).

**No plug at all.** Remove `NormalPrices` from the list:

::: run ch3-c4-missing
:::

**A loop.** Make `MenuService` need an `OrderService` that needs a `MenuService`. (`| head -8` shows only the first
8 lines; the real error is thousands of lines long.)

::: run ch3-c4-cycle
:::

`get(MenuService)` calls `get(OrderService)`, which calls `get(MenuService)`, which… never finishes, until Java runs
out of room for method calls: `StackOverflowError`. Our container has no idea what went wrong. These three
failures are the three that 3.5 teaches you to read in Spring.
:::

::: wrong
::: trap
**Asking the container for a class it was never given** → `No component for …`. In Spring the class lacks its
annotation, or sits outside the scanned package.
:::

::: trap
**Making a part with `new` yourself** and expecting the container's version: you get a separate object, with
none of the container's wiring. Ask the container (or, in Spring, have it injected).
:::
:::

::: real
Change piece 13's list order and confirm the made-order does not change. Then add a `Clock` class that
`MenuService` needs, and watch the container make it without any change to `main`.
:::

::: hood What a real container adds
Our 30 lines cover the core. Spring's container also: finds the list itself (classpath scanning); detects
ambiguity and cycles and reports them clearly; supports other **scopes** (a new object per request, or per call,
not only singletons); calls start-up and shut-down methods on beans; wraps beans in proxies to add behaviour such
as transactions (chapter 6) and security (chapter 9); and does most of the reflection once, at start-up, so
running the app costs nothing extra.
:::

::: keep
- A **container** creates objects, reads their constructors, makes their dependencies first, and injects them.
- Handing that job to a framework is **inversion of control**; each object Spring's container manages is a **bean**.
- By default each bean is made once and shared (singleton). A container that guesses between two plugs is dangerous.

::: cards
How does a container decide the order to create objects? || It makes each constructor's parameters first (recursively), so parts that need nothing come first.
What does singleton scope mean in a container? || One instance per container, created once and shared.
What is a bean? || An object created and managed by Spring's container.
IoC vs DI? || IoC: hand control to a framework (general). DI: one form of it, for creating and connecting objects.
What did our container do with two matching plugs? || Silently chose the first one listed (Spring refuses instead).
Why did our container hit StackOverflowError? || A cycle: MenuService needs OrderService needs MenuService, so get() recursed forever.
:::
:::

## 3.4 Spring wires Lunchbox
{id=spring-di teaches=component,component-scan,application-context needs=container,bean,controller,spring-boot time=40}

::: already
Can you mark classes for Spring to create, inject them through constructors, and say how many `MenuService`
objects exist? Then [skip to 3.5](#wiring-fails).
:::

::: question
Piece 13 is our container. Spring has a real one, already running inside Lunchbox: it created the
`MenuController` in chapter 2. How do we hand it our parts (`MenuService`, the price list) and let it connect them
to the controller?
:::

::: breath
Mark each part's class with `@Component` (or `@Service`), and give it a constructor that asks for what it needs.
Spring scans the package, finds the marked classes, works out the order and injects everything, exactly like
piece 13.
:::

::: build
Lunchbox becomes four small parts. Each one asks for the next through its constructor:

::: piece Piece 14: Lunchbox, wired by Spring
::: code code/ch3/s1/src/main/java/com/example/lunchbox/PriceList.java title=PriceList.java
:::
::: code code/ch3/s1/src/main/java/com/example/lunchbox/NormalPrices.java title=NormalPrices.java
:::
::: code code/ch3/s1/src/main/java/com/example/lunchbox/MenuService.java title=MenuService.java
:::
::: code code/ch3/s1/src/main/java/com/example/lunchbox/MenuController.java title=MenuController.java
:::

::: steps
`@Component public class NormalPrices implements PriceList` | "Spring: create one of these." The plug.
`@Service public class MenuService` | Same as `@Component`, with a name that says what kind of part it is (business logic).
`public MenuService(PriceList prices)` | The socket, shaped like the interface. Spring fills it.
`private final PriceList prices;` | `final`: set once by the constructor, never changed (3.1).
`public MenuController(MenuService menuService)` | The controller's socket. Chapter 2's controller had no constructor; Spring could create it with no help.
:::

To *see* the container, `main` keeps the object `SpringApplication.run` returns (the container itself) and asks it
two questions:

::: code code/ch3/s1/src/main/java/com/example/lunchbox/LunchboxApplication.java title=LunchboxApplication.java from=code/ch2/boot1/src/main/java/com/example/lunchbox/LunchboxApplication.java
:::
:::

::: run ch3-s1-run show=steps
:::

::: run ch3-s1-run show=server tail=3
:::

Three things to read:

- `/menu` returns prices from `NormalPrices`, through `MenuService`, through the controller: Spring plugged every
  socket. Not one `new` for them anywhere in our code.
- `Same MenuService both times? true`: singleton, exactly as piece 13.
- `Beans in the container: {= grab("ch3-s1-run", r"Beans in the container: (\d+)") =}`. We wrote four parts
  (plus the application class). The rest are Spring's own: Tomcat's settings, the JSON converter, the router.
  **Spring is built out of beans too**, wired by the same container.
:::

::: names
::: define component
term: Component
plain: A class marked for Spring to create and manage as a bean: `@Component`, or one of its named versions `@Service`, `@Repository`, `@Controller` / `@RestController`.
textbook: A component is a class annotated with `@Component` or a stereotype annotation derived from it, which makes it a candidate for automatic detection and registration as a bean.
read: The named versions are called **stereotypes**: `@Service` for business logic, `@Repository` for data access (chapter 6), `@Controller` for web.
confused: `@Service` and `@Component` create beans the same way; the name documents the role (and `@Repository` adds database error translation).
:::

::: define component-scan
term: Component scan
plain: Spring searching your main class's package, and every package below it, for classes marked as components.
textbook: Component scanning is the process by which Spring detects candidate component classes on the class path, within specified base packages, and registers them as bean definitions.
confused: It only looks *below* the main class's package. `com.example.lunchbox.web` is found; `com.example.web` is not.
:::

::: define application-context
term: Application context
plain: Spring's container: the object that holds every bean and wires them together. `SpringApplication.run` creates it and returns it.
textbook: The ApplicationContext is Spring's central IoC container interface, which instantiates, configures and assembles beans, and provides access to them along with application events, resources and environment properties.
read: Often just "the context". In code, `context.getBean(MenuService.class)` asks it for a bean.
confused: You rarely call `getBean` yourself: let beans be injected through constructors. We call it here only to look inside.
:::
:::

::: watch
::: figure caption="What Spring wires for Lunchbox: each arrow is a constructor parameter (a socket); the dashed arrow says which class fits it."
title: Lunchbox's beans
box ctl: `MenuController`
box svc: `MenuService`
round pl: `PriceList` (interface)
box np: `NormalPrices`
ctl -> svc: needs
svc -> pl: needs
np ..> pl: implements
hot: np
:::

::: frames
**1. Scan.** `@SpringBootApplication` includes `@ComponentScan`: search `com.example.lunchbox` and below. Found:
`MenuController` (`@RestController`), `MenuService` (`@Service`), `NormalPrices` (`@Component`).
---
**2. Read the sockets.** `MenuController(MenuService)`, `MenuService(PriceList)`, `NormalPrices()`. `PriceList` is
an interface: which component implements it? `NormalPrices`, and only it. Good.
---
**3. Order.** Like piece 13: `NormalPrices` (needs nothing), then `MenuService`, then `MenuController`.
---
**4. Create and inject.** Each constructor is called with the beans it asked for. Each bean is stored in the
context, once.
---
**5. Routes.** The router (2.4) finds `@GetMapping("/menu")` on the `MenuController` *bean* and will call
`menu()` on that object for every request, from many threads.
---
**6. Ready.** `Started LunchboxApplication…`, then our two lines: the bean count, and `true`.
:::
:::

::: why
**Why annotations and not a list like piece 13's?** The list would have to be maintained by hand in one file,
away from the classes. With `@Component` on the class itself, adding a part is one annotation in the file you are
already editing (the same reason as 2.2).

**Why only the main package and below?** So that Spring does not scan every library on the class path (there are
{= out("ch2-b1-tree").count(":jar:") - 1 =} of them): that would be slow, and would create beans from classes you
never meant to use. Putting the main class at the top of your packages is the convention that makes "everything
of mine, nothing else" automatic.

**Why are beans singletons by default, when 200 Tomcat threads use them at once?** Because services like
`MenuService` hold no changing data: only references to other services (`final` fields). Code that only reads is
safe to share between threads. One instance means no waste and no surprise about "which one did I get?". The
rule that follows: **never keep per-request data in a field of a bean** (chapter 13 shows why).
:::

::: worked kind=bean-count title="Which classes become beans?"
**Question.** Main class in `com.example.lunchbox`. Which become beans? (a) `com.example.lunchbox.MenuService`
with `@Service` (b) `com.example.lunchbox.Dish` with no annotation (c) `com.example.lunchbox.web.MenuController`
with `@RestController` (d) `com.example.tools.Clock` with `@Component`.

::: steps
Rule 1: a class becomes a bean only if it is marked as a component. | Stereotypes count: `@Service`, `@RestController`.
Rule 2: and only if it is in the main package or below. | That is the scan.
(a) marked, in the main package → **bean**. | Both rules hold.
(b) not marked → **not a bean**. `Dish` objects are made with `new` by `MenuService`, as data. | Data objects are not components.
(c) marked, in `com.example.lunchbox.web`, which is below the main package → **bean**. | Sub-packages are scanned.
(d) marked, but `com.example.tools` is not under `com.example.lunchbox` → **not a bean**. | Outside the scan.
**Final:** (a) and (c). |
:::
:::

::: turn
::: q type=choice kind=bean-count
q: The main class is in `com.example.lunchbox`. A class `PaymentService` marked `@Service` is in the package `com.example.payments`. A controller's constructor asks for a `PaymentService`. What happens at start-up?
choice: Spring finds it and injects it
choice: Spring does not find it, and fails to start because the controller's parameter cannot be filled
choice: Spring starts, and the controller gets null
answer: 2
hint: Which packages does the component scan search?
hint: Is `com.example.payments` below `com.example.lunchbox`?
solution: `com.example.payments` is not under `com.example.lunchbox`, so the scan never finds `PaymentService`. The controller's constructor parameter cannot be filled, so **Spring refuses to start** (3.5 shows the exact message). It never injects `null`.
:::

::: q type=text kind=bean-count
q: Spring's container holds a singleton `MenuService` bean. Two controllers both ask for a `MenuService` in their constructors. Is the object they receive the same object? Answer **same** or **different**.
answer: same
accept: the same|same object|yes
mistake: different => Singleton scope: one instance per container, shared by everyone who asks.
hint: How many `MenuService` objects does a singleton container make?
hint: Our real run printed `Same MenuService both times? true`.
solution: Singleton scope means one instance per container, so both controllers receive **the same** object.
:::
:::

::: change
**Swap the plug without touching the code that uses it.** Remove `@Component` from `NormalPrices`, add an
`ExamWeekPrices implements PriceList` with `@Component`. `MenuService` and `MenuController` are not edited; `/menu`
now shows exam prices. The wiring changed by moving one annotation. (Try it in the wiring widget in 3.5 first.)
:::

::: wrong
::: trap
**Field injection.** You will see old code with `@Autowired private MenuService menuService;` on a field and no
constructor. It works, but the field cannot be `final`, the class cannot be created without Spring (for example in
a plain test), and missing dependencies stay hidden. Prefer the constructor; with one constructor, Spring needs
no `@Autowired` at all.
:::

::: trap
**`new MenuService(...)` in your own code** gives a separate, non-Spring object. Ask for it in a constructor
instead.
:::
:::

::: real
Run Lunchbox with `--debug` and search the output for `MenuService`: Spring's report lists your beans among its
own. Then add a `Clock` component that `MenuService` asks for, and watch nothing else need to change.
:::

::: hood How Spring knows the constructor's parameter types
Our container used `getParameterTypes()`; so does Spring, through reflection, but it reads every class **once** at
start-up and stores a *bean definition* for each (class, constructor, scope, dependencies). The bean count we
printed is the number of definitions. Spring Boot can even do this analysis at build time ("ahead-of-time
processing") and generate plain Java code that creates the beans with `new`, in the right order: the composition
root of 3.1, written by a program. That is how Spring apps start in milliseconds as native images.
:::

::: keep
- Mark parts with **`@Component`** (or `@Service`, `@Repository`, `@RestController`); give them constructors that ask for what they need.
- **Component scan** searches the main class's package and below; the **application context** creates, wires and holds the beans.
- Beans are singletons by default: never keep per-request data in their fields.

::: cards
How do you make a class a Spring bean? || Mark it `@Component` (or `@Service`, `@Repository`, `@Controller`/`@RestController`) inside the scanned packages.
Which packages does component scan search? || The main class's package and every package below it.
What is the application context? || Spring's IoC container: holds and wires every bean.
Does a single-constructor bean need `@Autowired`? || No. Spring uses the only constructor automatically.
Why prefer constructor injection over `@Autowired` fields? || Final fields, testable without Spring, missing dependencies fail at start-up.
:::
:::

## 3.5 When wiring fails
{id=wiring-fails teaches=primary,qualifier,circular-dependency needs=component,application-context,interface time=40}

::: already
Can you read Spring's three wiring failures (missing bean, two candidates, a cycle) and fix each one? Then
[skip to the lab](#ch3-lab).
:::

::: question
Our container failed in three ways: no plug, two plugs (silently guessed), a loop (crashed). What does Spring do
in each case, and how do you fix them?
:::

::: breath
Spring refuses to start and prints a **failure analysis** naming the socket and the problem. No plug: add or
scan the component. Two plugs: mark one **`@Primary`**, or name the one you want with **`@Qualifier`**. A loop:
redesign so the two parts do not need each other.
:::

::: build
**Failure 1: no plug.** `NormalPrices` has lost its `@Component`:

::: run ch3-s2-missing-run show=server from="APPLICATION FAILED"
:::

Read the analysis: **which** constructor (`MenuService`'s), **which** parameter (0, the first), **what type** it
needed (`PriceList`), and that **no bean** of that type exists. The Action tells you to define one. Fix: put
`@Component` back (or move the class into the scanned package).

**Failure 2: two plugs.** Both `NormalPrices` and `ExamWeekPrices` are components:

::: run ch3-s3-two-run show=server from="APPLICATION FAILED"
:::

Spring found **two** beans that fit one socket and, unlike our container, **refused to guess**. It lists both
candidates and suggests the fixes. Two ways out:

::: piece Piece 15: choose between two plugs
**Way 1: a default plug.** Mark one implementation `@Primary`: "when in doubt, use me".

::: code code/ch3/s4-primary/src/main/java/com/example/lunchbox/NormalPrices.java title=NormalPrices.java from=code/ch3/s3-two/src/main/java/com/example/lunchbox/NormalPrices.java
:::

::: run ch3-s4-primary-run show=steps
:::

**Way 2: name the plug at the socket.** Leave both plain, and let the socket say which one it wants, by the bean's
name (a class's bean name is its name with a lower-case first letter):

::: src java title="MenuService.java (the other way)"
public MenuService(@Qualifier("examWeekPrices") PriceList prices) {
    this.prices = prices;
}
:::
:::

**Failure 3: a loop.** `MenuService` needs an `OrderService` (to check orders), and `OrderService` needs a
`MenuService` (to look up dishes):

::: run ch3-s5-cycle-run show=server from="APPLICATION FAILED"
:::

Spring drew the loop for you: `menuController` → `menuService` → `orderService` → back to `menuService`. It
refused to start rather than recurse forever like piece 13. The lab fixes this one.
:::

::: names
::: define primary
term: @Primary
plain: An annotation on one of several beans of the same type, meaning "use this one unless told otherwise".
textbook: `@Primary` indicates that a bean should be given preference when multiple candidates qualify to be autowired to a single-valued dependency.
confused: It does not remove the other bean: a socket can still ask for the other one by `@Qualifier`.
:::

::: define qualifier
term: @Qualifier
plain: An annotation on a socket (a constructor parameter) that names exactly which bean to plug in.
textbook: `@Qualifier` narrows the set of candidate beans for an injection point, typically by bean name, when more than one bean of the required type exists.
read: A bean's default name is its class name with a lower-case first letter: `ExamWeekPrices` → `examWeekPrices`.
confused: `@Primary` is set on the **plug** (one default for everyone); `@Qualifier` is set on the **socket** (this one socket's choice). A qualifier wins over primary.
:::

::: define circular-dependency
term: Circular dependency
plain: Two or more beans that need each other through their constructors, so none can be created first.
textbook: A circular dependency exists when bean A requires bean B, directly or through a chain of other beans, and bean B in turn requires bean A.
confused: It is a design problem, not a Spring bug: the two parts are each doing part of the other's job. Since Spring Boot 2.6 such loops are refused by default.
:::
:::

::: watch
::: frames
**Missing.** Socket `MenuService(PriceList)`. Candidates of type `PriceList`: none. → *required a bean of type
PriceList that could not be found*. Fix: create or scan one.
---
**Two plugs.** Candidates: `normalPrices`, `examWeekPrices`. Is either `@Primary`? No. Does the socket have a
`@Qualifier`? No. → *required a single bean, but 2 were found*. Fix: `@Primary` on one, or `@Qualifier` on the
socket.
---
**Two plugs, with `@Primary` on `NormalPrices`.** Candidates: two; one is primary → use `normalPrices`.
`ExamWeekPrices` still exists as a bean, unused here.
---
**Loop.** To make `menuService`, first make `orderService`; to make `orderService`, first make `menuService`,
which is "currently in creation". Spring notices the repeat and stops. → *form a cycle*.
:::

Try all four yourself. Tick which parts exist and watch what Spring would do (the widget follows the same rules
as the real runs above):

::: widget wiring
{}
:::
:::

::: why
**Why refuse to start instead of guessing?** A wrong guess gives a running app with wrong prices: a bug found by
customers, maybe weeks later. A refusal gives a clear message on your screen in the first second. **Fail fast,
fail at start-up** is a rule good systems follow, and constructor injection is what makes it possible: every
socket is known before anything runs.

**Why is a loop a design problem?** If `MenuService` needs `OrderService` and `OrderService` needs `MenuService`,
then neither can be understood, tested or changed alone: they are really one tangled part. The usual fix is to
find what both actually need (here, the prices) and depend on *that* instead, or to move the shared piece into a
third bean.

**Why does `@Qualifier` use a name and not the class?** The socket's type stays the interface, so `MenuService`
still does not mention `ExamWeekPrices` in its code: only a name, which configuration can change. Depending on
the interface keeps its value.
:::

::: worked kind=diagnose-wiring title="Diagnose a failure from its message"
**Question.** Lunchbox refuses to start with: `Parameter 0 of constructor in com.example.lunchbox.OrderService
required a single bean, but 2 were found: - cardPayment … - upiPayment …`. What is wrong, and give two fixes.

::: steps
"required a single bean, but 2 were found" → two plugs fit one socket. | The phrase names the failure type.
Which socket? Parameter 0 (the first) of `OrderService`'s constructor. | The message names it exactly.
Which plugs? Beans `cardPayment` and `upiPayment`: both implement whatever type that parameter is (a payment interface). | The candidates are listed.
Fix 1: `@Primary` on the one that should be the default (say `UpiPayment`). | A default for every socket of that type.
Fix 2: `@Qualifier("upiPayment")` on `OrderService`'s parameter. | This socket's own choice.
**Final:** two beans fit `OrderService`'s first parameter; mark one `@Primary`, or qualify the parameter by bean name. |
:::
:::

::: turn
::: q type=choice kind=diagnose-wiring
q: Start-up fails with: `Parameter 0 of constructor in com.example.lunchbox.ReceiptService required a bean of type 'com.example.lunchbox.Printer' that could not be found.` Which fix is right?
choice: Mark a Printer implementation @Primary
choice: Make sure a class implementing Printer exists, is marked @Component, and is inside com.example.lunchbox or below
choice: Add @Qualifier("printer") to the parameter
answer: 2
mistake: 1 => @Primary chooses between several existing beans; here there are none.
mistake: 3 => A qualifier picks among existing beans; it cannot create one.
hint: "could not be found" means how many candidates?
hint: Zero candidates: the problem is that no bean exists, not which one to choose.
solution: Zero beans of type `Printer` exist. **Create (or fix) an implementation**: marked `@Component`, inside the scanned packages. `@Primary` and `@Qualifier` only choose between beans that already exist.
:::

::: q type=text kind=diagnose-wiring
q: Two beans implement `PriceList`: `NormalPrices` and `ExamWeekPrices`. Write the exact annotation to put on a constructor parameter so that it receives the exam-week one.
answer: @Qualifier("examWeekPrices")
mistake: @Qualifier("ExamWeekPrices") => The default bean name starts with a lower-case letter.
mistake: @Primary => @Primary goes on the class, and makes it the default for every socket. The question asks for this one parameter.
hint: Which annotation names a bean at the socket?
hint: The bean's name is the class name with a lower-case first letter.
solution: **`@Qualifier("examWeekPrices")`**: the default bean name of `ExamWeekPrices`.
:::

::: q type=explain kind=diagnose-wiring
q: Why is it better that Spring refuses to start when two beans fit one constructor parameter, instead of picking one?
keys: a guess could be wrong => (guess|pick|choose).{0,30}(wrong|incorrect)|wrong (one|bean|prices)|silent | the error appears immediately at start-up => (start|startup|start-up|immediately|early|first second|at once|fail fast) | instead of a hidden bug later => (later|customers?|users?|weeks|hidden|unnoticed|production)
hint: What did our own container do with two plugs, and what did the menu show?
hint: When would anyone notice a wrong guess?
solution: A guess could silently pick the wrong bean (our container showed exam-week prices that nobody asked for), and the bug would only be noticed later, perhaps by customers. Refusing at start-up fails fast: the problem is reported clearly in the first second, where it is cheapest to fix.
:::
:::

::: change
**Qualifier beats primary.** In the widget: keep both price lists, mark `NormalPrices` `@Primary`, *and* set the
socket's qualifier to `examWeekPrices`. The socket gets exam-week prices: the socket's own choice wins over the
general default.
:::

::: wrong
::: trap
**Misspelt qualifier name**: `@Qualifier("examweekPrices")` → "required a bean of type … that could not be
found", with the qualifier shown. Names are exact.
:::

::: trap
**"Fixing" a loop with `spring.main.allow-circular-references=true`.** It only works for field or setter
injection, hides a design problem, and is off by default for good reason. Redesign instead.
:::

::: trap
**Exam trap: "@Autowired is needed for injection".** Not for a class with one constructor (Spring uses it
automatically); `@Autowired` is needed only to choose between several constructors, or on fields and setters.
:::
:::

::: real
Use the wiring widget to predict, then cause each failure in your own Lunchbox: remove an annotation, add a second
implementation, add a loop. Read each message *before* reading this section's explanation, and say what it means.
:::

::: hood Why the loop check catches constructors but field injection "worked"
With field injection, Spring could create `MenuService` *empty*, put the unfinished object aside, create
`OrderService` with that half-made `MenuService`, then fill in `MenuService`'s field. That trick ("early
references") is why loops used to start without complaint, and why bugs from half-built objects used to appear
later. With constructor injection, an object cannot exist before its parts, so the trick is impossible and the
loop must be fixed. That is one more reason the Spring team recommends constructors, and why Boot 2.6 turned the
trick off by default.
**The hint in the "2 were found" message.** It also says *"This may be due to missing parameter name
information"*. When two beans fit, Spring makes one last attempt before giving up: it compares the **parameter's
name** with the bean names. Had the parameter been called `normalPrices` instead of `prices`, Spring would have
quietly chosen `normalPrices`. That only works if the compiler keeps parameter names (the `-parameters` flag, which
Spring Boot's Maven parent turns on), and it makes a variable rename change which bean you get. Treat it as a
curiosity; say what you mean with `@Primary` or `@Qualifier`.
:::

::: keep
- No bean of the type → *could not be found*: add `@Component` or fix the package.
- Two beans fit → *required a single bean, but 2 were found*: **`@Primary`** on one, or **`@Qualifier("name")`** on the socket (qualifier wins).
- A **circular dependency** → *form a cycle*: redesign so neither needs the other (depend on what both need).

::: cards
Spring's message for zero candidates? || "…required a bean of type 'X' that could not be found."
Spring's message for two candidates? || "…required a single bean, but 2 were found:" with both listed.
@Primary vs @Qualifier? || Primary: on a bean, the default for all sockets. Qualifier: on a socket, names its bean. Qualifier wins.
Default bean name of class `ExamWeekPrices`? || `examWeekPrices`.
How do you fix a circular dependency? || Redesign: make both depend on what they really need (or a third bean), not on each other.
Why "fail fast at start-up"? || A clear error in the first second is cheaper than a silent wrong guess found later.
:::
:::

## Lab: break the loop
{id=ch3-lab kind=end}

::: lab Lunchbox will not start: a cycle
**Goal.** Take the looping version (3.5, failure 3), find the real need, redesign, and prove the fix.

**Safety.** Only code in your own project. Keep a copy of the broken version (or commit it in Git) so you can
compare.

**1. The symptom.** `The dependencies of some of the beans in the application context form a cycle`, with the
diagram `menuController → menuService ⇄ orderService` (see 3.5).

**2. Ask what each really needs.** `MenuService` takes an `OrderService`, but its code never uses it (it only
builds the menu). `OrderService` takes a `MenuService`, but only to find prices. **What both really need is the
price list.**

**3. Redesign.** `MenuService(PriceList prices)` as before; `OrderService(PriceList prices)` with a method that
totals an order. Now both depend on `PriceList` and neither on the other:

::: code code/ch3/s6-fixed/src/main/java/com/example/lunchbox/OrderService.java title=OrderService.java
:::

**4. Prove it.** The app starts, and `/menu` answers with prices:

::: run ch3-s6-fixed-run show=steps
:::

::: run ch3-s6-fixed-run show=server tail=3
:::

A quick script that
confirms the fix: `curl -s http://localhost:8080/menu | grep -q '"price"' && echo PASS || echo FAIL`.

**What you learned:** a cycle is two parts each doing a piece of the other's job. Follow what each part actually
*uses*, and the loop usually disappears.
:::

## Field study: where "dependency injection" comes from
{id=ch3-field kind=end}

::: field The article that named it, and what a real container holds
**The case.** In January 2004 Martin Fowler published
["Inversion of Control Containers and the Dependency Injection pattern"](https://www.martinfowler.com/articles/injection.html)
(dated 23 January 2004; checked 10 December 2026). Several containers already existed that "inverted control" of
object creation. Fowler argued "inversion of control" was too general a name (every framework inverts some
control) and, after discussion with people building those containers, proposed **dependency injection** for this
specific kind. Spring's own 1.x reference documentation cites the article as background. The article also
compares DI with the main alternative, the **service locator**, where an object asks a global registry for what
it needs; read that part and decide which `MenuService` would be easier to test.

**What a real container holds.** Lunchbox has four beans of its own, yet its container held
**{= grab("ch3-s1-run", r"Beans in the container: (\d+)") =}**. Every other bean is a part of Spring itself, wired
by the same rules you learned: the web server factory, the JSON converter, the router, the error handler.

**How would I build this?** Questions, not answers:

1. If a company's app has 2,000 beans, how long might start-up take, and which part of piece 13's work would you
   move to build time to make it faster? (Spring Boot's ahead-of-time processing does this.)
2. A test wants `MenuService` with `FakePrices` but everything else real. With constructor injection, how short
   can that test be? (Chapter 10.)
3. Two teams each add a `PriceList` bean in separate libraries. Whose fails at start-up, and who should fix it?
:::

## Your piece of Lunchbox
{id=ch3-project kind=end}

::: project Lunchbox 0.3: parts with one job each
**What you have now:** `MenuController` → `MenuService` → `PriceList` (`NormalPrices`), wired by Spring through
constructors; no `new` for any part in your code.

**Finish it:**

1. Add `ExamWeekPrices` as a second `PriceList` and make `NormalPrices` `@Primary`.
2. Add `OrderService(PriceList prices)` with `int total(String[] dishes)`, and a `@GetMapping("/total")` in a new
   `OrderController` that returns the total for Idli, Dosa and Vada (fixed list for now; chapter 4 reads the
   order from the request).
3. Write `FakePrices` (all 1) and, *without Spring*, in a plain `main`, create `new MenuService(new FakePrices())`
   and print its menu. That is a unit test in disguise (chapter 10).

**Done when:** the app starts, `/menu` and `/total` work, and your plain `main` prints prices of 1.

**Still wrong:** prices and dishes are typed into code; orders cannot be sent in; nothing is stored; the canteen
cannot switch to exam week without rebuilding (chapter 7's configuration fixes that).
:::

## The whole picture
{id=ch3-whole kind=end}

::: whole
Lunchbox needed exam-week prices and testable code, and both were blocked by one line in which `MenuService`
created its own price list. A class that makes its own helpers is tightly bound to them; this degree of
interdependence is called **coupling**, and tight coupling means a helper cannot be changed, replaced or faked
without editing the class that uses it.

The remedy is **dependency injection**: an object receives the objects it needs from outside, through its
constructor, and the code that assembles the program decides which ones to give. Constructor injection cannot be
forgotten and allows final fields. However, a constructor that demands one concrete class still accepts only that
class.

An **interface** removes that limit. It declares the shape of a service, such as `int priceOf(String dish)`,
without code, and any **implementation** that declares `implements` and provides the methods can be passed where
the interface is required. The program depends on the interface and receives an implementation: normal prices,
exam-week prices or a fake.

With many parts, creating them all in the right order becomes a task of its own, which a **container** automates.
Given a list of classes, it reads each constructor's parameter types through reflection, creates the required
objects first, injects them, and keeps one shared instance of each. Handing object creation to a framework in this
way is **inversion of control**, and Spring calls every object its container manages a **bean**.

In Spring, classes marked as a **component** (`@Component`, `@Service`, `@RestController` and similar) are found by
**component scan** in the main class's package and below, and the **application context**, Spring's container,
creates and wires them as singletons. Because every dependency is known before anything runs, Spring can refuse to
start when wiring is wrong: when no bean fits a parameter; when several fit and none is marked **@Primary** or
selected by a **@Qualifier** naming the bean; and when beans form a **circular dependency**, a design fault fixed by
making each part depend on what it truly needs.

The result is Lunchbox 0.3: a controller, a menu service and a replaceable price list, each with one job, created
and connected by Spring, with every wiring mistake reported at start-up.
:::

## Reference
{id=ch3-ref kind=end}

::: reference Chapter 3, for looking up
**Annotations**

| Annotation | Put it on | Meaning |
|---|---|---|
| `@Component` | a class | Spring should create one of these (a bean) |
| `@Service`, `@Repository`, `@RestController` | a class | `@Component` with a role name |
| `@Primary` | a bean class | The default when several beans fit |
| `@Qualifier("name")` | a constructor parameter | Inject exactly the bean with this name |
| `@Autowired` | a constructor (only if there are several), field or setter | Inject here (not needed for a single constructor) |

**Java**: `interface I { … }` · `class C implements I` · `private final I x;` set in the constructor ·
`ConfigurableApplicationContext ctx = SpringApplication.run(…)` · `ctx.getBean(C.class)` (to look, not in app code) ·
`ctx.getBeanDefinitionCount()`.

**Failure messages**

| Message contains | Meaning | Fix |
|---|---|---|
| `required a bean of type '…' that could not be found` | no plug | add `@Component`, or move the class into the scanned packages |
| `required a single bean, but 2 were found` | two plugs | `@Primary` on one, or `@Qualifier` on the parameter |
| `form a cycle` | a loop | redesign: depend on what both need |
:::

## Practice paper
{id=ch3-paper kind=end}

::: paper Chapter 3 · 30 marks · 45 minutes
**Q1. (5 marks)** What is dependency injection? Rewrite `class Bill { private TaxTable tax = new TaxTable(); }` to
use constructor injection, and give two benefits.

::: fold Model answer and marking
DI: an object receives its dependencies from outside rather than creating them (1).
`class Bill { private final TaxTable tax; Bill(TaxTable tax) { this.tax = tax; } }` (2). Benefits (1 each, any
two): a different implementation can be used without editing `Bill`; a fake can be used in tests; the dependency
cannot be forgotten; one instance can be shared.
:::

**Q2. (5 marks)** Explain, with an example, why `MenuService(Prices p)` (an interface) is better than
`MenuService(NormalPrices p)`.

::: fold Model answer and marking
With the interface type, any implementation fits: `NormalPrices`, `ExamWeekPrices` or `FakePrices` (2), so the
choice is made outside without editing `MenuService` (1). With the concrete type, only `NormalPrices` (and its
subclasses) can be passed (1). Example of passing two implementations to the same constructor (1).
:::

**Q3. (6 marks)** Classes: `A(B b, C c)`, `B(D d)`, `C(D d)`, `D()`. A singleton container is asked for `A`. Give
the order of creation and the number of objects created. Explain.

::: fold Model answer and marking
D, B, C, A (3): A's first parameter B needs D, so D then B; A's second parameter C needs D, which exists and is
reused, so C; then A. 4 objects (2): D is created once and shared (singleton) (1).
:::

**Q4. (6 marks)** For each start-up message, name the problem and one fix: (a) `…required a bean of type
'Printer' that could not be found.` (b) `…required a single bean, but 2 were found: slipPrinter, screenPrinter`
(c) `…form a cycle: orderService ⇄ menuService`.

::: fold Model answer and marking
(a) no bean implements `Printer` in the scanned packages; add `@Component` to an implementation or move it (2).
(b) two candidates; `@Primary` on one or `@Qualifier("slipPrinter")` on the parameter (2). (c) circular dependency;
redesign so neither needs the other, e.g. both depend on the shared dependency (2).
:::

**Q5. (4 marks)** Why are Spring beans singletons by default, and what rule must you follow because of it?

::: fold Model answer and marking
Most beans are stateless services, so one shared instance saves memory and creation time (2). Because one instance
is used by many request threads at once, never store per-request (changing) data in a bean's fields (2).
:::

**Q6. (4 marks)** "Inversion of control" and "dependency injection": are they the same? Explain.

::: fold Model answer and marking
No (1). IoC is the general principle of handing control (of flow or creation) to a framework (1); e.g. a framework
calling your handler methods (1). DI is one specific form of IoC, for creating and connecting objects (1).
:::
:::

## Cheat sheet
{id=ch3-cheat kind=end}

::: cheat Chapter 3 on one page
**The picture:** constructor parameters are sockets (typed); components are plugs; the container plugs every
socket, parts-that-need-nothing first.

**DI:** don't `new` your helpers; ask for them: `MenuService(PriceList prices) { this.prices = prices; }` with a
`final` field. Depend on the **interface**, inject an **implementation**.

**Interface:** `interface PriceList { int priceOf(String d); }` · `class NormalPrices implements PriceList` (methods
`public`) · cannot `new` an interface.

**Container:** reads constructor types (reflection) → creates dependencies first → injects → keeps one (singleton).
IoC = framework takes control; DI = IoC for object creation; bean = object Spring manages.

**Spring:** `@Component` / `@Service` / `@Repository` / `@RestController` + constructor. Scan = main package and
below. One constructor → no `@Autowired` needed. Application context = Spring's container.

**Failures:** *could not be found* → no bean: annotate / fix package · *2 were found* → `@Primary` on a bean or
`@Qualifier("beanName")` on the parameter (qualifier wins) · *form a cycle* → redesign. Default bean name:
`ExamWeekPrices` → `examWeekPrices`.

**Rules:** fail fast at start-up; no per-request data in bean fields; avoid field injection.
:::
