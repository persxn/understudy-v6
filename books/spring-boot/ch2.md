+++
num = 2
title = "Spring Boot: the same server, done properly"
promise = "After this chapter you can create a Spring Boot project, build and run it with Maven, map web addresses to Java methods with annotations, and answer with JSON, and you know what each piece does for you because you built a small version of it by hand first."
time = "4 hours"
+++

::: open
**The story so far.** Lunchbox 0.1 works, and chapter 1 ended with its list of faults: one visitor at a time;
every route is a hand-written `if`; a badly formed request crashes it; every reply is hand-assembled text. Fixing
each one by hand is weeks of work, and others have done that work already and had it tested by millions of
servers. This chapter moves Lunchbox onto that work: **Spring Boot**.

**The one picture of this chapter: the sandwich.** In chapter 1 *your* code did everything. In Spring Boot, your
code is only the filling:

::: svg caption="The sandwich. The framework accepts the connection and reads the request (top), finds your method from its annotation, calls it, and turns what it returns into a correct HTTP response (bottom). You write only the middle."
<svg viewBox="0 0 360 250" role="img" aria-label="Three layers: framework receives and reads; your method; framework writes the response">
<rect x="10" y="8" width="340" height="70" rx="14" fill="#ffbe0b" stroke="#141414" stroke-width="3"/>
<text x="180" y="34" text-anchor="middle" font-weight="800" font-size="15" style="fill:#141414">Framework (Spring Boot + Tomcat)</text>
<text x="180" y="56" text-anchor="middle" font-size="12.5" style="fill:#141414">accept() · read the request · find the route</text>
<rect x="30" y="90" width="300" height="66" rx="8" fill="#63e6be" stroke="#141414" stroke-width="3"/>
<text x="180" y="116" text-anchor="middle" font-weight="800" font-size="15" style="fill:#141414">Your method</text>
<text x="180" y="138" text-anchor="middle" font-size="12.5" class="mono" style="fill:#141414">@GetMapping("/menu") menu()</text>
<rect x="10" y="168" width="340" height="70" rx="14" fill="#ffbe0b" stroke="#141414" stroke-width="3"/>
<text x="180" y="194" text-anchor="middle" font-weight="800" font-size="15" style="fill:#141414">Framework</text>
<text x="180" y="216" text-anchor="middle" font-size="12.5" style="fill:#141414">status · Content-Type · length · bytes · send</text>
</svg>
:::

Every section asks the same question of the picture: **which layer does this?** By the end you can point at any
line of the startup log, any header in a reply, and any error, and say which layer produced it.

::: readiness
Can you write a class with private fields, a constructor and getters? || `class Dish { private String name; Dish(String n) { name = n; } public String getName() { return name; } }`. Revise it if not: Spring turns getters into JSON. ||
Do you know what a library and a dependency are, and what Maven does? || A library is code written by others that you call; a dependency is a library your project declares; Maven downloads dependencies (and theirs) and builds the project. || libs
Can you explain what an annotation is and how a program can read it? || A label like `@Route("/menu")` attached to code; with `@Retention(RUNTIME)` a program can read it at run time through reflection. || annotations
Do you know what `@RestController` and `@GetMapping` do? || `@RestController` marks a class whose methods answer requests; `@GetMapping("/menu")` maps GET /menu to a method. || controllers
:::
:::

## 2.1 Someone else's code: libraries and Maven
{id=libs teaches=library,dependency,maven needs=class,method time=40 glosses=json}

::: already
Can you read the coordinates `tools.jackson.core:jackson-databind:3.1.8` and say why Maven, not you, should
download it? Then [skip to 2.2](#annotations).
:::

::: question
Phones will want the menu as **JSON**, a text format apps can read (section 2.5 builds it). Writing it by hand
means tricky quotes, commas and special characters, and every developer on earth needs the same thing. Somebody
has written it well already. How do you use code that somebody else wrote, from your program?
:::

::: breath
You download their compiled code as a **library** (a `.jar` file) and tell Java where it is. Because libraries
use other libraries, doing that by hand quickly gets out of control, so a tool called **Maven** does it: you
list what you need, and Maven fetches it and everything *it* needs.
:::

::: build
Let us use a library by hand first, to feel what Maven saves. The best-known Java library for JSON is called
**Jackson**. Our program turns a `Dish` object into JSON with one line, `mapper.writeValueAsString(idli)`:

::: code code/ch2/jar/ToJson.java
:::

`import tools.jackson.databind.ObjectMapper;` is a class we did not write. Its compiled code lives in a file
named `jackson-databind-3.1.8.jar`, published on **Maven Central**, the public store of Java libraries. Download
it with curl, run with `-cp` ("class path": where Java should look for classes), and watch:

::: run ch2-jar step=1
:::

::: run ch2-jar step=2
:::

It does not even compile: `class file for tools.jackson.core.TreeCodec not found`. The library we downloaded
**uses another library** (`jackson-core`), which uses another (`jackson-annotations`). Fetch both and put all
three on the class path (on Windows the separator is `;`, on Linux and macOS `:`):

::: run ch2-jar step=3
:::

::: run ch2-jar step=4
:::

`{"name":"Idli","price":30,"veg":true}`: that is JSON, made by code we did not write. It took three downloads
and one error to find out we needed three. Spring Boot's web support needs dozens. Nobody does this by hand.

**Maven** does it. A Maven project has a file `pom.xml` (Project Object Model) that lists what the project
needs. Here is the part of Lunchbox's `pom.xml` that asks for Spring's web support:

::: src xml title="pom.xml (part)"
<dependencies>
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-webmvc</artifactId>
    </dependency>
</dependencies>
:::

One entry. Maven reads it, downloads that library, reads *its* list, downloads those, and so on, then prints the
whole family tree on request. This is the real tree for that one entry:

::: run ch2-b1-tree
:::

**One line in `pom.xml` brought {= out("ch2-b1-tree").count(":jar:") - 1 =} libraries**, Jackson among them
(find `jackson-databind`), plus Tomcat, a web server (find `tomcat-embed-core`), and Spring itself. Maven keeps
them in a folder in your home directory (`.m2/repository`) so it downloads each one once, for every project.

::: analogy
A recipe that says "use garam masala" assumes you have it; garam masala itself is a mix of a dozen spices. Maven is
the shop assistant who reads your recipe, reads the label on every packet, and brings everything in the right
amounts. **Where it stops being true:** a cook can work with "roughly"; Java cannot. Two libraries that need two
different versions of the same third library is a real conflict, and Maven has a fixed rule for choosing (see
Under the hood).
:::
:::

::: names
::: define library
term: Library
plain: Code someone else wrote and compiled, which your program calls, usually delivered as a `.jar` file.
textbook: A library is a reusable collection of compiled classes, packaged for use by other programs, that provides functionality through an API the program calls.
read: A `.jar` (Java ARchive) is a zip file of compiled `.class` files.
confused: A **framework** (section 2.2) is also someone else's code, but it calls *your* code, not the other way round.
:::

::: define dependency
term: Dependency
plain: A library your project needs and declares in its build file. The libraries *it* needs are called transitive dependencies.
textbook: A dependency is an external artifact, identified by its coordinates, that a project requires to compile or run; transitive dependencies are the dependencies of a project's dependencies.
confused: Chapter 3 uses "dependency" for an *object* another object needs. Same idea (something you need and do not make yourself), different level.
:::

::: define maven
term: Maven
plain: A build tool: it reads `pom.xml`, downloads the dependencies (and theirs), compiles your code, runs tests and packages the result into a `.jar`.
textbook: Apache Maven is a build automation and dependency management tool for Java that builds a project from a declarative description (the POM) using a standard lifecycle of phases.
read: **POM** = Project Object Model, the `pom.xml` file. `mvnw` is the **Maven Wrapper**: a script in the project that downloads the right Maven version itself.
confused: **Gradle** is the other widely used Java build tool; same job, different file (`build.gradle`).
:::
:::

::: watch
::: frames
**Step 1.** You write one dependency: `spring-boot-starter-webmvc`. Maven needs its version: the project's parent
(Spring Boot 4.2.0) supplies it.
---
**Step 2.** Maven downloads that library's own `pom` from Maven Central and reads *its* dependency list:
`spring-boot-starter`, `spring-boot-starter-jackson`, `spring-boot-starter-tomcat`, and more.
---
**Step 3.** For each of those, again: download the `pom`, read its list. `spring-boot-starter-jackson` leads to
`jackson-databind`, which leads to `jackson-core` and `jackson-annotations`: the three we fetched by hand.
---
**Step 4.** When the same library is reached twice, Maven keeps one copy. The finished tree has
{= out("ch2-b1-tree").count(":jar:") - 1 =} libraries.
---
**Step 5.** Maven downloads each `.jar` once into `~/.m2/repository`, compiles your code against them, and
puts them all inside your app's final `.jar` (section 2.3).
:::
:::

::: why
**Why coordinates with three parts?** Every library in the world needs a unique name. A Maven name is
`groupId:artifactId:version`. The **groupId** is usually a domain name written backwards (`org.springframework`
for springframework.org); a domain has one owner, so two organisations can never clash. The **artifactId** names
the library within the group. The **version** pins exactly which release, so the same `pom.xml` builds the same
program next year.

**Why does the starter have no version in Lunchbox's `pom.xml`?** Because the project's parent,
`spring-boot-starter-parent 4.2.0`, lists a version for every library Spring Boot works with, tested together.
You choose one number (Boot's) and get hundreds of compatible ones.

**Why the wrapper `mvnw`?** So everyone who builds the project uses the same Maven version, with nothing to
install. The first time, it downloads Maven itself (the version is written in `.mvn/wrapper/maven-wrapper.properties`).

**Why can the download address be worked out?** Maven Central stores every library at a path built from its
coordinates: dots in the groupId become folders. That is how the curl commands above were written, and how you
can find any library's files yourself.
:::

::: worked kind=coordinates title="From coordinates to a download address"
**Question.** Write the Maven Central address of the jar for `tools.jackson.core:jackson-core:3.1.8`.

::: steps
Split at the colons: groupId `tools.jackson.core`, artifactId `jackson-core`, version `3.1.8`. | Coordinates are always group, artifact, version, in that order.
groupId dots become slashes: `tools/jackson/core`. | Each part of the reversed domain is one folder.
Then the artifactId and the version as folders: `tools/jackson/core/jackson-core/3.1.8/`. | One folder per artifact, one per version.
The file name is `artifactId-version.jar`: `jackson-core-3.1.8.jar`. | Every jar is named the same way.
Put the store's address in front: `https://repo1.maven.org/maven2/`. | The root of Maven Central.
**Final:** `https://repo1.maven.org/maven2/tools/jackson/core/jackson-core/3.1.8/jackson-core-3.1.8.jar`, exactly the address the real run above downloaded. |
:::
:::

::: turn
::: q type=text kind=coordinates
q: Write the Maven Central address of the jar for `org.slf4j:jul-to-slf4j:2.0.20`.
answer: https://repo1.maven.org/maven2/org/slf4j/jul-to-slf4j/2.0.20/jul-to-slf4j-2.0.20.jar
accept: repo1.maven.org/maven2/org/slf4j/jul-to-slf4j/2.0.20/jul-to-slf4j-2.0.20.jar
mistake: https://repo1.maven.org/maven2/org.slf4j/jul-to-slf4j/2.0.20/jul-to-slf4j-2.0.20.jar => The dots in the groupId become slashes: `org/slf4j`.
hint: Split the coordinates at the colons first.
hint: `org.slf4j` becomes `org/slf4j`; then add the artifactId folder, the version folder, and `artifactId-version.jar`.
solution: groupId `org.slf4j` → `org/slf4j`; artifactId `jul-to-slf4j`; version `2.0.20`. **`https://repo1.maven.org/maven2/org/slf4j/jul-to-slf4j/2.0.20/jul-to-slf4j-2.0.20.jar`**.
:::

::: q type=choice kind=coordinates
q: In the coordinates `org.apache.tomcat.embed:tomcat-embed-core:11.0.27`, which part is the **artifactId**?
choice: org.apache.tomcat.embed
choice: tomcat-embed-core
choice: 11.0.27
answer: 2
hint: The order is always the same: group, artifact, version.
hint: It is the middle part.
solution: group `org.apache.tomcat.embed`, **artifact `tomcat-embed-core`**, version `11.0.27`.
:::

::: q type=explain
q: Give two reasons a project uses Maven instead of downloading jar files by hand.
keys: libraries need other libraries (transitive) => transitive|(other|more|their own).{0,20}(librar|dependenc|jar)|needs? (another|other) | Maven downloads them automatically => (download|fetch|get).{0,25}(automatic|for (you|us)|itself)|automatic | the versions are pinned or compatible => version|same build|reproduc|compatib
hint: What went wrong in the by-hand run above?
hint: Think about the libraries' own needs, and about building the same program again next year.
solution: Libraries need other libraries (transitive dependencies), which you only discover by failing, as the by-hand run did; Maven reads each library's own list and downloads everything automatically. It also pins exact, compatible versions, so the same `pom.xml` builds the same program on any machine and next year.
:::
:::

::: change
**Take one jar away.** Run the by-hand example with only `jackson-databind` and `jackson-core` (no
`jackson-annotations`). Predict first: does it compile? Does it run? A missing library can fail when compiling
(as above) *or* only later when the missing class is first needed, as a `NoClassDefFoundError` while running.
:::

::: wrong
::: trap
**`class file for … not found` / `NoClassDefFoundError`.** A library is missing from the class path, nearly
always a transitive one. With Maven this means a broken `pom.xml` or a corrupted download; deleting that library's
folder in `~/.m2/repository` and building again forces a fresh download.
:::

::: trap
**`./mvnw: Permission denied` (Linux, macOS).** The wrapper script lost its "may run" flag. Fix it once with
`chmod +x mvnw`. On Windows, run `mvnw.cmd` instead of `./mvnw`.
:::

::: trap
**`no POM in this directory`.** You ran Maven outside the project folder. `cd` to the folder that has `pom.xml`.
:::
:::

::: real
Open any Spring Boot project on GitHub and find its `pom.xml` (or `build.gradle`). Read the dependency list and
predict what the application does before reading its code. Then, in Lunchbox's folder, run
`./mvnw dependency:tree` yourself.
:::

::: hood When two libraries want different versions
Suppose library A needs `jackson-core 3.1.8` and library B needs `jackson-core 3.0.0`. Only one can be on the
class path. Maven's rule is **nearest wins**: the version declared closest to your project in the tree is used,
and on a tie, the one declared first. That can quietly give B a version it was never tested with. Two defences
are built into Spring Boot projects: the parent `pom` pins one tested version of each common library, and
`./mvnw dependency:tree -Dverbose` shows every version that lost and why. Experts also use the Maven Enforcer
plugin to *fail the build* on such conflicts instead of guessing.
:::

::: keep
- A **library** is someone else's compiled code (a `.jar`); a **dependency** is a library your project declares; libraries have their own (transitive) dependencies.
- **Maven** reads `pom.xml`, downloads every dependency and transitive dependency from Maven Central into `~/.m2`, compiles and packages.
- Coordinates `groupId:artifactId:version` name a library uniquely; the path on Maven Central is built from them.

::: cards
What is a transitive dependency? || A library needed by one of your dependencies, not declared by you.
What does Maven read, and what does it do? || `pom.xml`; it downloads dependencies (and theirs), compiles, tests and packages.
The three parts of Maven coordinates? || groupId (reversed domain), artifactId (library name), version.
Why is the groupId a reversed domain name? || Domains have one owner, so names never clash between organisations.
What is `mvnw`? || The Maven Wrapper: a script that downloads and uses the project's chosen Maven version.
Where does Maven keep downloaded libraries? || `~/.m2/repository`, shared by all your projects.
Maven's rule when two versions of a library are wanted? || Nearest to your project in the tree wins; on a tie, the first declared.
:::
:::

## 2.2 Labels a program can read: annotations
{id=annotations teaches=annotation,reflection,framework needs=library,route,path time=40 code=annotations,reflection}

::: already
Can you write your own annotation, read it with reflection, and explain "a framework calls you"? Then
[skip to 2.3](#first-app).
:::

::: question
In piece 6, every route was a line in one long `if`–`else`. Fifty pages means fifty branches in one method, and
every new page means editing the router. Could each page's method carry its own address, so the server finds
the methods by itself?
:::

::: breath
Yes: Java lets you attach a label, called an **annotation**, such as `@Route("/menu")`, to a method. A program
can read those labels while it runs (that is **reflection**), so the server can look through the methods, find
the one labelled with the requested path, and call it.
:::

::: build
First, make a label and read it. Three new things appear, each one line:

::: piece Piece 7: make a label, then read it
::: code code/ch2/annot1/Scan.java
:::

::: steps
`@interface Route { String value(); }` | Declares a new annotation type named `Route`, holding one `String`. `@interface` means "annotation type"; `value` is its only setting.
`@Retention(RetentionPolicy.RUNTIME)` | Keep the label in the compiled program so it can be read **while the program runs**. (Leave this out and see "Change one thing".)
`@Route("/menu") static String menu()` | Attaches a label to a method. `("/menu")` fills in `value`.
`Pages.class.getDeclaredMethods()` | `Pages.class` is an object describing the class `Pages`. It can list the class's methods as `Method` objects.
`m.getAnnotation(Route.class)` | Asks one method: "do you carry a `Route` label?" Returns the label, or `null`.
`r.value()` | Reads what was written inside the label.
:::
:::

::: run ch2-scan
:::

The program found which methods carry a label and what each label says, without any `if` that names them.
`secretRecipe()` has no label, so it is no page. Now give piece 6 this ability: instead of an `if`–`else`
chain, look for the method whose label equals the path, and **call it**.

::: piece Piece 8: a router that reads labels
::: try
goal: Combine ch1's piece 5 with `Scan`. For each request, loop over `Pages`' methods; if a method's `Route` value equals the path, call it to get the body. If none matched, answer 404.
expect: $ curl http://localhost:8080/hours
Open 12:40 to 13:00
hint: Get the methods once, before the `while (true)` loop: `Method[] methods = Pages.class.getDeclaredMethods();`
hint: Inside the loop: `String body = null;` then `for (Method m : methods)` with the `getAnnotation` test from `Scan`.
hint: To call a static method you found: `body = (String) m.invoke(null);`. After the loop, `if (body == null)` means 404.
:::

::: code code/ch2/annot2/Server.java from=code/ch1/p6/Server.java
:::

::: steps
`Method[] methods = Pages.class.getDeclaredMethods();` | Find the labelled methods once, at the start.
`if (r != null && r.value().equals(path))` | The routing decision: the label decides, not an `if` naming each page.
`body = (String) m.invoke(null);` | **Call the method we found.** `invoke` runs it; `null` because it is `static` (no object needed); `(String)` because `invoke` returns a general `Object`.
`if (body == null) … 404` | No label matched: not found.
:::
:::

::: run ch2-annot
:::

Look at what changed. To add `/hours`, we **only added a labelled method to `Pages`**. The server code did not
change at all; it found the new page by itself. The server is now a small **framework**: we write the pages,
and *it* calls them.
:::

::: names
::: define annotation
term: Annotation
plain: A label starting with `@` that you attach to a class, method or field, and that tools or the program itself can read.
textbook: An annotation is a form of metadata attached to a program element (class, method, field, parameter) that does not change the element's code but can be read by the compiler, by tools, or at run time through reflection.
read: "at-Route" for `@Route`.
confused: A comment is for people and disappears when compiling; an annotation is for programs and (with `RUNTIME` retention) stays.
:::

::: define reflection
term: Reflection
plain: A program examining its own classes while running: listing their methods, reading their annotations, and calling methods it found by looking.
textbook: Reflection is the ability of a running program to inspect and manipulate its own structure, such as classes, methods, fields and annotations, through objects that represent them (`Class`, `Method`, `Field`).
confused: Ordinary calls are decided when you write the code (`Pages.menu()`); a reflective call is decided while running (`m.invoke(null)` for whichever `m` matched).
:::

::: define framework
term: Framework
plain: Someone else's code that runs your program's structure and calls *your* code at the right moments. You call a library; a framework calls you.
textbook: A framework is a reusable software structure that defines the flow of control of an application and calls application-specific code at defined extension points.
read: "Don't call us, we'll call you" is the old nickname for this. The general idea is called **inversion of control** (chapter 3).
confused: A **library** is called by your code. Spring contains many libraries but is used as a framework.
:::
:::

::: watch
::: seq title="Piece 8: the label decides"
lanes: curl | Router | Pages
@ Router: getDeclaredMethods() // At start: list Pages' methods: home, menu, hours.
curl -> Router: GET /hours HTTP/1.1 // A request. Path = /hours.
@ Router: home: @Route("/") ≠ /hours // Check the first method's label. No match.
@ Router: menu: @Route("/menu") ≠ /hours // Next. No match.
@ Router: hours: @Route("/hours") = /hours ✓ // Match.
Router -> Pages: invoke hours() // Reflection calls the method it found. Nobody wrote `Pages.hours()` anywhere.
Pages -> Router: "Open 12:40 to 13:00" // The method returns its text, knowing nothing about HTTP.
Router -> curl: 200 OK + body // The router builds the four-part reply.
:::
:::

::: why
**Why an annotation and not a list of routes in a separate file?** The address sits *next to the code it
belongs to*, so you cannot forget to update one when you change the other, and the compiler checks the label's
name and type (`@Rote` would not compile).

**Why `@Retention(RUNTIME)`?** Java keeps an annotation for one of three audiences: only the compiler (`SOURCE`),
the compiled file but not the running program (`CLASS`, the default), or the running program (`RUNTIME`). Most
labels only matter to tools, so keeping them all in memory would waste it; you must ask for `RUNTIME` when the
running program will read the label.

**Why is this the heart of Spring?** Because it lets a framework call methods it has never heard of. Spring's
authors could not know your class is called `Pages` and your method `hours`; they only know to look for their
labels. **What it costs:** your code runs without any line calling it, which is confusing until you know where to
look. Now you do: a label, and a reflective call.

**Why do our methods return plain text instead of writing HTTP?** Division of work. `hours()` only knows the
canteen's hours; the router alone knows HTTP. When the reply format changes, `Pages` does not.
:::

::: worked kind=route-scan title="Which method runs?"
**Question.** Piece 8's `Pages` has `@Route("/") home()`, `@Route("/menu") menu()` and `@Route("/hours")
hours()`. What does the server print in terminal 1, and what status does curl get, for `GET /menu HTTP/1.1`?
And for `GET /secret HTTP/1.1`?

::: steps
Request 1: path = `/menu`. | `split(" ")[1]` of the request line.
Loop over the methods: `home`'s label `/` ≠ `/menu`; `menu`'s label `/menu` = `/menu` → match. | Labels are compared with `equals`.
The server prints `/menu -> menu()` and calls `menu()`; body is the menu; status **200**. | The print line is inside the match branch.
Request 2: path = `/secret`. No label equals it. | Unlabelled methods are invisible to the router, whatever their names.
`body` stays `null`, nothing is printed, status **404**. | The `if (body == null)` branch.
**Final:** `/menu` → prints `/menu -> menu()`, 200. `/secret` → prints nothing, 404. |
:::
:::

::: turn
::: q type=choice kind=route-scan
q: Piece 8's `Pages` gains a method `static String secret()` **without** any label. A visitor requests `GET /secret HTTP/1.1`. What does the visitor get?
choice: 200 and the secret
choice: 404 Not Found
choice: 405 Method Not Allowed
choice: The server crashes
answer: 2
hint: How does the router decide which method answers?
hint: Does it ever look at method names?
solution: The router only matches **labels**; `secret()` has none, so nothing matches and the visitor gets **404**. Method names never matter.
:::

::: q type=choice
q: `Scan.java` is run with the `@Retention(RetentionPolicy.RUNTIME)` line deleted. What does it print?
choice: The same three lines as before
choice: `(no label)` for every method
choice: A compile error
answer: 2
hint: What is the default retention, and who can see a label kept that way?
hint: The default keeps the label in the compiled file but not in the running program.
solution: Without `RUNTIME`, the default (`CLASS`) keeps the label out of the running program, so `getAnnotation` returns `null` for every method: **`(no label)` three times**. The real run below shows it.
:::

::: q type=explain
q: Explain "You call a library; a framework calls you", using piece 8 as the example.
keys: a library is called by your code => (library|jackson).{0,40}(call|use)|(call|use).{0,30}library | the framework calls your methods => (framework|router|server).{0,40}(call|invoke)s?.{0,30}(your|our|page|method|hours|menu) | found through annotations/reflection => annot|label|reflect|invoke
hint: In 2.1, who called `writeValueAsString`? In piece 8, who calls `hours()`?
hint: How did the router know `hours()` existed?
solution: With a library, our code makes the call (we called Jackson's `writeValueAsString`). In piece 8 we never call `hours()`: the router (the framework) finds it through its `@Route` label using reflection and calls it when a matching request arrives. We supply the methods; the framework decides when they run.
:::
:::

::: change
**Delete `@Retention`.** The label is still in the source code, but this is what the running program sees:

::: run ch2-scan-noret
:::

Every method reports `(no label)`: the labels were dropped before the program ran. The same mistake in piece 8
would answer 404 to everything, with no error message at all: the hardest kind of bug. Remember it when a
Spring app ignores your annotation: is the label really visible at run time?
:::

::: wrong
::: trap
**`m.invoke(null)` on a non-static method** throws `NullPointerException`: a non-static method needs an object
to run on. Our pages are `static` to keep this simple. Spring's methods are *not* static; Spring creates the
object first (chapter 3 is about exactly that).
:::

::: trap
**A typo in the label value** (`@Route("/hour")`) compiles fine and gives 404. The compiler checks the
annotation's name and types, never what you write inside the quotes.
:::
:::

::: real
Spring's own annotation for our `@Route` is `@GetMapping`. Its source code is public: search for
"GetMapping.java spring-framework github" and find `@Retention(RetentionPolicy.RUNTIME)` near the top. You have
now written the same kind of thing.
:::

::: hood The real thing does it once, and faster
Piece 8 loops over every method for every request. With fifty routes that is fifty comparisons per visitor.
Spring scans all labels **once at startup** and builds a lookup table from paths to methods, so each request is
one look-up. (Also, `getDeclaredMethods()` returns methods in **no guaranteed order**; ours came out in source
order, but code must never rely on it, which is another reason to build a table.) Reflective calls are also
slower than direct ones; modern Java and Spring narrow the gap with method handles and generated code, and Spring
Boot can even do the whole scan before the program runs (ahead-of-time processing, used for native images).
:::

::: keep
- An **annotation** is a label (`@Route("/menu")`) on code; with `@Retention(RUNTIME)` the running program can read it.
- **Reflection** lets a program list its methods, read their labels and call them with `invoke`.
- A **framework** calls your code (you call a library); Spring finds your methods by their annotations.

::: cards
What does `@Retention(RetentionPolicy.RUNTIME)` do? || Keeps an annotation readable by the running program (the default, CLASS, does not).
What does `m.invoke(null)` do? || Calls the method `m` found by reflection; `null` because it is static.
Library vs framework? || You call a library; a framework calls your code.
How did piece 8 add `/hours` without changing the router? || A new method labelled `@Route("/hours")`; the router finds labels by reflection.
Symptom of forgetting RUNTIME retention? || The label is silently invisible: every lookup returns null, no error.
:::
:::

## 2.3 Your first Spring Boot application
{id=first-app teaches=spring-boot,starter,embedded-server needs=framework,annotation,maven time=40}

::: already
Can you create a Spring Boot project, run it as a jar, and read its startup log line by line? Then
[skip to 2.4](#controllers).
:::

::: question
Spring is a framework that does what piece 8 does, and every item on Lunchbox 0.1's fault list as well. How do
you start a Spring Boot project, run it, and know it really is running?
:::

::: breath
A website, start.spring.io, generates a ready project: a `pom.xml` and one Java class with `@SpringBootApplication`.
Build it with `./mvnw package`, run the `.jar` with `java -jar`, and the log tells you a web server (Tomcat) is
waiting at port 8080, inside your own program.
:::

::: build
**Make the project.** Open start.spring.io and choose: *Maven*, *Java*, Spring Boot *4.2.0*, Group
`com.example`, Artifact `lunchbox`, Java *25*, and add the dependency **Spring Web**. Press *Generate*, unzip.
(This book's project was made by sending the same choices to start.spring.io with curl.) You get:

::: src text title="the project"
lunchbox/
├── pom.xml                  ← what to build, with which dependencies
├── mvnw, mvnw.cmd           ← the Maven Wrapper (2.1)
├── .mvn/wrapper/…           ← which Maven version the wrapper uses
└── src/
    ├── main/java/com/example/lunchbox/
    │   └── LunchboxApplication.java   ← your program starts here
    ├── main/resources/
    │   └── application.properties     ← settings (the lab uses it)
    └── test/java/…                    ← tests (chapter 10)
:::

The whole program is one class:

::: code code/ch2/boot1/src/main/java/com/example/lunchbox/LunchboxApplication.java title=LunchboxApplication.java
:::

::: steps
`package com.example.lunchbox;` | Classes are grouped into packages, named like Maven groups: your reversed domain plus the project. Spring searches *this package and below* for your classes.
`@SpringBootApplication` | One annotation that says "this is a Spring Boot application: start from here, look for my other classes beside me, and set things up automatically".
`SpringApplication.run(LunchboxApplication.class, args);` | Hand control to Spring. From this line on, the framework runs the show and calls your code.
:::

**Build it and run it.** `./mvnw package` compiles everything and packs your code **and all
{= out("ch2-b1-tree").count(":jar:") - 1 =} libraries** into one file in `target/`. (`-q` keeps Maven quiet;
`-DskipTests` skips the tests until chapter 10.)

::: run ch2-b1-package
:::

::: run ch2-b1-run
:::

Read terminal 1 from the top; you can now name every important line:

::: steps
The big `Spring` banner and `(v4.2.0)` | Which Spring Boot is running.
`Starting LunchboxApplication … using Java 25…` | Your class, the Java version, and the process number (PID).
`Tomcat initialized with port 8080 (http)` | Spring found Tomcat in the dependencies and set up a web server at port 8080: the `new ServerSocket(8080)` of chapter 1.
`Starting Servlet engine: [Apache Tomcat/11.0.27]` | The exact Tomcat version (it matches the dependency tree).
`Tomcat started on port 8080 (http) with context path '/'` | The server is waiting. `accept()` has begun.
`Started LunchboxApplication in {= grab("ch2-b1-run", r"in ([\d.]+) seconds") =} seconds` | Ready. Everything before this line was start-up work.
`Initializing Spring DispatcherServlet 'dispatcherServlet'` | Printed when the first request arrives: Spring's router getting ready (piece 8's "find the methods").
:::

And curl? We wrote **no routes at all**, yet the reply is a proper HTTP response: status `404`, a
`Content-Type`, and a JSON body explaining the error. The framework's two slices of the sandwich are working with
no filling.
:::

::: names
::: define spring-boot
term: Spring Boot
plain: A way of using the Spring framework that sets almost everything up for you, from your dependencies, and runs your app as one jar with its own web server inside.
textbook: Spring Boot is a project built on the Spring Framework that provides auto-configuration, starter dependencies and an embedded server, so that a production-ready Spring application can be created with minimal configuration and run with `java -jar`.
read: The **Spring Framework** (version 7.1.0 here) is the framework itself: object creation, web routing, data access. Spring Boot (4.2.0) is the layer that configures it automatically.
confused: "Spring" usually means the whole family. Spring Boot is not a different framework; it is Spring, pre-assembled.
:::

::: define starter
term: Starter
plain: One dependency that brings a tested set of libraries for one job, such as `spring-boot-starter-webmvc` for web apps.
textbook: A Spring Boot starter is a dependency descriptor that aggregates a curated, version-compatible set of dependencies for a particular capability.
confused: A starter has almost no code of its own; it is a list. The work is done by the libraries it brings and by Boot's auto-configuration.
:::

::: define embedded-server
term: Embedded server
plain: A web server (here Tomcat) that runs *inside* your program, started by your `main` method, instead of being a separate program you install.
textbook: An embedded server is a web server library started and managed by the application process itself, so the application can be run as a self-contained executable.
read: **Tomcat** is the web server Spring Boot embeds by default: it accepts connections, reads HTTP and hands each request to Spring. It is a **servlet container**: "servlet" is Java's standard name for a piece of code that answers HTTP requests.
confused: Tomcat is not Spring; it is a separate project (from the Apache Software Foundation) that Spring Boot starts for you.
:::
:::

::: watch
::: frames
**1. `main` runs.** `SpringApplication.run` takes over.
---
**2. Scan.** Spring looks in `com.example.lunchbox` and below for classes with its annotations. (Now: just one
class. In 2.4, your controller.)
---
**3. Auto-configure.** Spring Boot checks what is on the class path. *Tomcat's classes are there* (the starter
brought them), so it creates and configures a Tomcat web server. Jackson is there, so it prepares JSON support.
---
**4. Tomcat starts.** Port 8080 is taken; Tomcat waits: `Tomcat started on port 8080`.
---
**5. Ready.** `Started LunchboxApplication in {= grab("ch2-b1-run", r"in ([\d.]+) seconds") =} seconds`. The
`main` thread's work is done; Tomcat's own threads now wait for visitors.
---
**6. A request.** Tomcat accepts it, reads the HTTP, hands it to Spring's router (`DispatcherServlet`), which finds
no route and asks Spring Boot's error handling to send a 404 with a JSON body.
:::
:::

::: why
**Why put the server inside the app?** The older way was to install Tomcat on a machine, then copy your app into
it as a `.war` file. Two things to install, configure and keep in step. With an embedded server, your app *is*
the server: one jar, `java -jar`, on any machine with Java. That is also exactly what containers (chapter 11)
want.

**Why does Boot configure things from the class path?** Because the dependencies already say what you want.
Spring Web on the class path almost always means "I want a web server". So Boot assumes it, and you only write
settings where your choice differs from the usual. This is called **auto-configuration**, built on the idea of
**convention over configuration**.

**Why did curl get `HTTP/1.1 404` with no words after it?** Tomcat stopped sending reason phrases years ago:
chapter 1 explained that clients must use only the number, so the words are optional. Here is a real server
relying on that rule.

**Why does the 404 reply have `Transfer-Encoding: chunked` instead of `Content-Length`?** A second way to mark
where a body ends: the body is sent in pieces, each preceded by its own length, and a piece of length 0 means
"the end". The server can start sending before it knows the total length. curl puts the pieces back together
for you.
:::

::: worked kind=read-log title="Read a startup log"
**Question.** From these two real lines, give the port, the protocol, the Tomcat version, and how long start-up
took:<br>`Starting Servlet engine: [Apache Tomcat/11.0.27]`<br>`Tomcat started on port 8080 (http) with context path '/'`<br>`Started LunchboxApplication in {= grab("ch2-b1-run", r"in ([\d.]+) seconds") =} seconds (process running for {= grab("ch2-b1-run", r"running for ([\d.]+)\)") =})`

::: steps
`port 8080` → port **8080**. | The number after "port".
`(http)` → plain **HTTP**, not encrypted HTTPS. | The protocol is in brackets.
`Apache Tomcat/11.0.27` → Tomcat **11.0.27**. | After the slash is the version.
`Started … in {= grab("ch2-b1-run", r"in ([\d.]+) seconds") =} seconds` → Spring's start-up took {= grab("ch2-b1-run", r"in ([\d.]+) seconds") =} s. | "process running for" is longer because it also counts Java's own start before Spring began.
**Final:** port 8080, HTTP, Tomcat 11.0.27, {= grab("ch2-b1-run", r"in ([\d.]+) seconds") =} s (on the machine that built this book). |
:::
:::

::: turn
::: q type=number kind=read-log
q: A Spring Boot app logs `Tomcat started on port 9090 (http) with context path '/'`. Which port must curl use to reach it?
answer: 9090
mistake: 8080 => 8080 is only the default. Read the number in the log line.
hint: The log says exactly where Tomcat is waiting.
hint: It is the number after "port".
solution: Tomcat is waiting at **9090**: `curl http://localhost:9090/`.
:::

::: q type=choice
q: Which dependency in the tree made Spring Boot start Tomcat?
choice: tools.jackson.core:jackson-databind
choice: org.apache.tomcat.embed:tomcat-embed-core
choice: ch.qos.logback:logback-classic
answer: 2
hint: Auto-configuration starts a server when that server's classes are on the class path.
hint: Which artifact has "tomcat" in its name?
solution: **`tomcat-embed-core`** (brought by `spring-boot-starter-tomcat`). Its classes on the class path are what makes Boot start Tomcat. Jackson is for JSON; Logback writes the log.
:::

::: q type=explain
q: Why does Spring Boot run its web server inside your application instead of you installing one?
keys: one jar / self-contained => (one|single|self).{0,15}(jar|file|program|contained)|java -jar | nothing separate to install or configure => (install|set up|configure|copy|deploy).{0,40}(separate|server|tomcat)|separately|two things | same everywhere / any machine => (any|every) machine|everywhere|anywhere|container
hint: What did you need to run Lunchbox: how many programs, how many files?
hint: Compare with installing Tomcat and copying your app into it.
solution: With an embedded server the app is one self-contained jar run with `java -jar`; there is no separate server to install, configure and keep in step with the app, so it runs the same on any machine with Java (and fits containers).
:::
:::

::: change
**No dependencies, no server.** If you removed `spring-boot-starter-webmvc` from `pom.xml`, Tomcat's classes
would not be on the class path, so auto-configuration would start no web server: the app would start and
immediately end, since there is nothing to wait for. Same `main`, different class path, different program. That
is auto-configuration in one sentence.
:::

::: wrong
::: trap
**`release version 25 not supported`** while building: your Java is older than the project asks for. Check
`java -version`; install Java 25, or set `<java.version>` in `pom.xml` to the version you have (17 or newer for
Spring Boot 4).
:::

::: trap
**`Web server failed to start. Port 8080 was already in use.`** Spring's version of chapter 1's BindException.
The [lab](#ch2-lab) causes it and fixes it.
:::

::: trap
**Putting your classes outside `com.example.lunchbox`.** Spring searches the main class's package and below. A
controller in `com.example.other` is never found: no error, just 404. Chapter 3 explains the search.
:::
:::

::: real
Generate your own project on start.spring.io with your own group and artifact, build it, run it, and read your
log line by line using the steps above. Then press Ctrl+C and read the last lines: Spring logs a tidy shutdown.
:::

::: hood What `@SpringBootApplication` is made of
It is three annotations in one: `@Configuration` (this class may define objects for Spring to manage, chapter 3),
`@EnableAutoConfiguration` (look at the class path and set things up) and `@ComponentScan` (search this package
and below for my classes). Run the jar with `--debug` and Boot prints its **condition evaluation report**: every
piece of auto-configuration it considered, whether it applied, and why ("`@ConditionalOnClass` found required
class `org.apache.catalina.startup.Tomcat`"). That report is how professionals answer "why did Spring do that?".
:::

::: keep
- **Spring Boot** = the Spring Framework, set up automatically from your dependencies; start.spring.io makes the project.
- A **starter** brings a tested set of libraries; Tomcat on the class path makes Boot start an **embedded server**.
- `./mvnw package` builds one jar with everything inside; `java -jar target/….jar` runs it; the log says where it waits.

::: cards
What does `SpringApplication.run(...)` do? || Hands control to Spring: scan, auto-configure, start the embedded server.
What is an embedded server? || A web server (Tomcat) running inside your app, started by your main method.
What is auto-configuration? || Boot setting things up from what is on the class path (Tomcat there → start a web server).
Which log line says the server is waiting? || `Tomcat started on port 8080 (http) …`
What three annotations make up `@SpringBootApplication`? || `@Configuration`, `@EnableAutoConfiguration`, `@ComponentScan`.
What does `Transfer-Encoding: chunked` mean? || The body comes in pieces, each with its own length; a 0-length piece ends it.
:::
:::

## 2.4 Controllers: one Java method per route
{id=controllers teaches=controller,request-mapping,handler-method needs=spring-boot,annotation,route,http-method time=35}

::: already
Can you write a `@RestController` with two `@GetMapping` methods and predict Spring's 404 and 405 replies?
Then [skip to 2.5](#json).
:::

::: question
Lunchbox on Spring answers every path with 404, because it has no routes. Piece 6 had `/` and `/menu`, with 404
and 405 for everything else. How do you give the Spring version the same routes?
:::

::: breath
Write a class marked `@RestController`, and in it one method per route marked `@GetMapping("/path")`. Spring
finds them by their labels, exactly like piece 8, and does all of the HTTP work, including 404 and 405.
:::

::: build
::: piece Piece 9: the menu, on Spring
::: try
goal: In `com.example.lunchbox`, write a class `MenuController` marked `@RestController`, with a method for `GET /` that returns the welcome text, and one for `GET /menu` that returns the menu text.
expect: $ curl http://localhost:8080/menu
Idli ₹30
Dosa ₹40
Vada ₹25
hint: The imports are `org.springframework.web.bind.annotation.GetMapping` and `…RestController`.
hint: A route is `@GetMapping("/menu") public String menu() { return "…"; }` — like piece 8's `@Route`, but not static.
hint: Put the file next to `LunchboxApplication.java`, so Spring's search finds it.
:::

::: code code/ch2/boot2/src/main/java/com/example/lunchbox/MenuController.java title=MenuController.java
:::

::: steps
`@RestController` | "This class answers web requests, and what its methods return is the body of the reply."
`@GetMapping("/menu")` | Spring's version of `@Route("/menu")`, with the method built in: GET only.
`public String menu()` | Not static: Spring creates one `MenuController` object and calls the method on it (chapter 3).
`return "Idli ₹30\n…";` | Only the content. No status line, no headers, no byte counting.
:::
:::

Rebuild and run, and send it piece 6's three requests:

::: run ch2-b2-run show=steps
:::

Compare with piece 6's run in chapter 1, line by line:

| | Piece 6 (by hand) | Piece 9 (Spring) |
|---|---|---|
| `GET /menu` | 200, our three headers | 200, `Content-Type: text/plain;charset=UTF-8`, **`Content-Length: 33` (bytes, counted by Spring)** |
| `GET /pizza` | 404, our text | 404, JSON describing the error |
| `POST /menu` | 405 from our `if` | 405 **and an `Allow: GET` header** telling the client what *is* allowed |
| Code | 50 lines of HTTP | 17 lines, no HTTP at all |

Every hard thing from chapter 1 is still happening: the four-part letter, the byte count, the charset, the
method check. The bottom slice of the sandwich does it now.
:::

::: names
::: define controller
term: Controller
plain: A class whose methods answer web requests. In Spring, marked `@RestController` (or `@Controller`).
textbook: A controller is a component that receives requests routed to it, invokes the application logic, and produces the response; in Spring MVC it is a class annotated with `@Controller` or `@RestController`.
read: **MVC** = Model–View–Controller, an old pattern for splitting a program into data (model), display (view) and request handling (controller). Spring's web part is called Spring MVC.
confused: `@RestController` = `@Controller` + "return values are the reply body". A plain `@Controller` method returns the *name of a page template* to show instead.
:::

::: define request-mapping
term: Request mapping
plain: The rule connecting a method and a path to a Java method: `@GetMapping("/menu")` maps GET /menu to `menu()`.
textbook: A request mapping associates request criteria (HTTP method, path pattern, and optionally headers or parameters) with a handler method; in Spring it is declared with `@RequestMapping` or its shortcuts `@GetMapping`, `@PostMapping`, `@PutMapping`, `@DeleteMapping`.
confused: It is chapter 1's **route**, declared as an annotation. `@GetMapping("/menu")` is shorthand for `@RequestMapping(method = GET, path = "/menu")`.
:::

::: define handler-method
term: Handler method
plain: The method that a request mapping points to: the method Spring calls to answer the request.
textbook: A handler method is a controller method selected by request mapping to process a matching request and produce the response.
read: Also called a "controller method" or "endpoint method". The address it answers is often called an **endpoint**.
confused: You never call a handler method yourself; the framework does (2.2).
:::
:::

::: watch
::: seq title="GET /menu through Spring"
lanes: curl | Tomcat | Spring | YourCode
curl -> Tomcat: GET /menu HTTP/1.1 … // Tomcat accepts the connection on a worker thread and reads the HTTP.
Tomcat -> Spring: request: GET, /menu, headers // Tomcat hands the parsed request to Spring's router, the DispatcherServlet.
@ Spring: lookup table: GET /menu → menu() // Built once at start-up from every @GetMapping (2.2's Under the hood).
Spring -> YourCode: menu() // Spring calls your handler method on the object it created.
YourCode -> Spring: "Idli ₹30\n…" // Your method returns a String. It knows nothing about HTTP.
@ Spring: String → text/plain; UTF-8 → 33 bytes // The bottom slice: choose the Content-Type, turn the text into bytes, count them.
Spring -> curl: 200 · Content-Length: 33 · body // The complete four-part reply goes back through Tomcat.
:::
:::

::: why
**Why `@GetMapping` instead of `@Route` with a method argument?** GET, POST, PUT and DELETE are so common that
Spring gives each a shortcut annotation. They are all `@RequestMapping` underneath.

**Why can Spring answer 405 with `Allow: GET` and not just 404?** Its lookup table knows *every* mapping for
`/menu`. When the path matches but no mapping has the method, it is a 405, and the table also knows which methods
would have worked. Our piece 6 could not know that without extra code.

**Why are handler methods not static?** Because a controller usually needs other objects to do its work: a
price list, a database, a payment service. Those belong to the controller object. Who creates the controller,
and how it gets those other objects, is the whole of chapter 3.

Type a request and see what this controller and Spring would answer (same mappings as piece 9):

::: widget springroute
{}
:::
:::

::: worked kind=map-request title="Predict Spring's reply"
**Question.** Piece 9 maps only `GET /` and `GET /menu`. Give the status code for (a) `GET /menu`,
(b) `DELETE /menu`, (c) `GET /menu/today`.

::: steps
(a) Path `/menu` has a mapping, and it is for GET. | Path matches and method matches.
So `menu()` is called: **200**. | Spring calls the handler and sends what it returns.
(b) Path `/menu` has a mapping, but only for GET; the method is DELETE. | Path matches, method does not.
**405**, with `Allow: GET`. | Spring knows the path exists for other methods.
(c) Path `/menu/today`: no mapping for that path at all. | `/menu` is a different path; Spring matches whole paths.
**404**. | Nothing to call.
**Final:** (a) 200, (b) 405 with `Allow: GET`, (c) 404. |
:::
:::

::: turn
::: q type=number kind=map-request
q: A controller has only `@GetMapping("/hours")`. A client sends `POST /hours`. What status code does Spring send?
answer: 405
mistake: 404 => The path `/hours` does exist. Which part of the request does not match?
mistake: 200 => The mapping is only for GET.
hint: Does the path match any mapping? Does the method?
hint: Path matches, method does not: which code is that?
solution: `/hours` is mapped, but only for GET, so Spring answers **405 Method Not Allowed** with `Allow: GET`.
:::

::: q type=number kind=map-request
q: A controller has `@GetMapping("/menu")` and `@GetMapping("/hours")`. A client sends `GET /Menu` (capital M). What status code?
answer: 404
mistake: 200 => Paths are compared exactly, letter case included.
mistake: 405 => No mapping exists for the path `/Menu` at all, for any method.
hint: Is `/Menu` the same path as `/menu`?
hint: When no mapping has the path, which code is it?
solution: Paths match exactly, so `/Menu` matches nothing: **404**.
:::
:::

::: change
**Remove `@RestController`.** The class is still there, the `@GetMapping` labels are still there:

::: run ch2-noctl-run show=steps
:::

404. Spring never looked inside the class: without `@RestController`, it is not a controller, so its methods'
labels were never read. Like 2.2's missing `@Retention`, there is **no error message**. When a route gives 404
and you are sure it exists, check: is the class labelled? Is it inside the main class's package?
:::

::: wrong
::: trap
**The class is outside the main package.** `com.example.web.MenuController` is not under
`com.example.lunchbox`, so Spring's search misses it: 404, no error.
:::

::: trap
**`@Controller` instead of `@RestController`.** Spring treats your return value as the name of a page template,
finds no template called `Idli ₹30…`, and answers with an error. Use `@RestController` for data.
:::

::: trap
**Two methods mapped to the same method and path.** Spring refuses to start: `Ambiguous mapping. Cannot map
'menuController' method …`. Every method-and-path pair must be unique.
:::
:::

::: real
Add your own `@GetMapping("/hours")` to piece 9, rebuild, and test it with curl and a browser. Then try a path
with two parts, `@GetMapping("/menu/today")`, and confirm `/menu` still works separately.
:::

::: hood Which thread runs your method?
Look at the log line `[nio-8080-exec-1]`: that is a **Tomcat worker thread**, number 1 of a pool. Tomcat keeps
a pool of threads (200 at most, by default) and gives each incoming request to a free one, so many visitors are
served at the same time: the fault "one visitor at a time" from chapter 1 is gone. The price: your controller
object is shared by all those threads at once. If a handler method changed a field of the controller, two
requests could change it at the same moment. That is why controllers usually keep no changing data in fields
(chapter 13 shows the bug happening).
:::

::: keep
- A **controller** (`@RestController`) holds **handler methods**; each `@GetMapping("/path")` is a **request mapping**.
- Spring calls your method, then builds the reply: status, `Content-Type`, `Content-Length` in bytes, 404, 405 with `Allow`.
- No label, or a class outside the main package, means a silent 404.

::: cards
What does `@RestController` mean? || The class answers web requests, and method return values are the reply body.
`@GetMapping("/menu")` is shorthand for? || `@RequestMapping(method = GET, path = "/menu")`.
When does Spring answer 405 instead of 404? || The path is mapped but not for the request's method; it adds `Allow:`.
Why can a route silently 404 in Spring? || The class lacks `@RestController`, or sits outside the main class's package.
Which thread runs your handler method? || A Tomcat worker thread from its pool (e.g. `nio-8080-exec-1`).
:::
:::

## 2.5 Answering with JSON
{id=json teaches=json,serialization needs=controller,library time=35}

::: already
Can you predict the JSON Spring makes from an object, and say what decides the field names? Then
[skip to the lab](#ch2-lab).
:::

::: question
A phone app wants to show each dish with its price in big letters and a green dot for vegetarian food. From
`"Idli ₹30\nDosa ₹40"` it would have to cut text apart and guess. How can Lunchbox send the menu as *data*:
names, prices and veg flags, each separate?
:::

::: breath
Make a `Dish` class with getters and return an array of `Dish` objects from the handler method. Spring passes
them to Jackson, which writes them as **JSON**, a text format for data that every language can read.
:::

::: build
::: piece Piece 10: the menu as data
::: code code/ch2/boot3/src/main/java/com/example/lunchbox/Dish.java title=Dish.java
:::
::: code code/ch2/boot3/src/main/java/com/example/lunchbox/MenuController.java title=MenuController.java from=code/ch2/boot2/src/main/java/com/example/lunchbox/MenuController.java
:::
::: steps
`public class Dish` with three private fields, a constructor and getters | An ordinary Class X class. Nothing about JSON in it.
`public Dish[] menu()` | The handler returns an **array of objects** instead of a `String`.
`Dish[] dishes = { new Dish("Idli", 30, true), … };` | The same array syntax as `int[] a = {1, 2, 3};`.
:::
:::

::: run ch2-b3-run
:::

That is **JSON**. Read it with the rules, which are few:

::: steps
`[ … ]` | Square brackets: a list (an **array**), items separated by commas. Our `Dish[]` became one.
`{ … }` | Curly brackets: one **object**, a set of `"name": value` pairs. Each `Dish` became one.
`"name":"Idli"` | A key in double quotes, a colon, a value. Text values are in double quotes.
`"price":30` | Numbers have no quotes.
`"veg":true` | `true` and `false` have no quotes.
:::

And look at the headers: `Content-Type: application/json`. Spring chose it because the return value was not a
`String` but objects, so it asked Jackson to write JSON, and said so.

**Where did the names `name`, `price` and `veg` come from?** Not from the fields (they are private): from the
**getters**. `getName()` → `name`, `getPrice()` → `price`, `isVeg()` → `veg` (for `boolean`, `is` replaces
`get`). Jackson takes the getter's name, drops `get` or `is`, and lowers the first letter.
:::

::: names
::: define json
term: JSON
plain: A text format for data: objects in `{ }` with `"key": value` pairs, lists in `[ ]`, text in double quotes, numbers and `true`/`false` bare.
textbook: JSON (JavaScript Object Notation) is a lightweight, language-independent text format for structured data, built from objects (unordered name–value pairs), arrays (ordered lists), strings, numbers, booleans and null.
letters: **J**ava**S**cript **O**bject **N**otation. It came from JavaScript's way of writing objects, but every language reads it now.
read: "JAY-son".
confused: JavaScript is a programming language; JSON is only a data format with no code in it. And JSON is not Java: no `new`, no types.
:::

::: define serialization
term: Serialization
plain: Turning an object in memory into text or bytes that can be sent or saved. The reverse, turning JSON back into an object, is **deserialization**.
textbook: Serialization is the process of converting an in-memory object into a format (such as JSON or a byte stream) suitable for transmission or storage; deserialization reconstructs the object from that format.
confused: Java also has an old, built-in "Java serialization" (`Serializable`) into a binary format; it has security problems and is avoided for web data. Here we always mean JSON.
:::
:::

::: watch
::: frames
**1.** Your method returns `Dish[]`: three objects in memory. Nothing is text yet.
---
**2.** Spring sees the return type is not `String`, and the client accepts anything (`Accept: */*`), so it picks
JSON and hands the array to Jackson.
---
**3.** Jackson writes `[` because it is an array, then for the first `Dish`: `{`.
---
**4.** It finds the getters `getName`, `getPrice`, `isVeg`; calls each one; writes `"name":"Idli"`, `"price":30`,
`"veg":true`, then `}`.
---
**5.** Same for the other two dishes, commas between them, then `]`.
---
**6.** Spring turns the text into UTF-8 bytes, counts them (`Content-Length: {= len(out("ch2-b3-run", 0).encode()) =}`),
sets `Content-Type: application/json`, and sends.
:::
:::

::: why
**Why JSON?** It is text (readable, debuggable with curl, like HTTP itself), small, and every programming language
has a JSON library. It replaced XML for most web data because it has less to write for the same information.

**Why getters and not fields?** The fields are `private`: the class's own business. Getters are what a class
*chooses* to show. Jackson respects that choice, so you control the JSON by what you make public. "Change one
thing" shows what happens to a field without a getter.

**Why does Spring decide between text and JSON?** Your method's return type and the client's `Accept` header
together decide. A `String` is sent as it is; an object needs a converter, and with Jackson on the class path the
converter writes JSON. This choosing is called **content negotiation**, and it is the reason chapter 1's `Accept`
header exists.
:::

::: worked kind=to-json title="Write the JSON Spring will send"
**Question.** A handler method returns `new Dish[] { new Dish("Vada", 25, true) }`. Write the exact body.

::: steps
The return value is an array: the JSON starts with `[` and ends with `]`. | Java array → JSON array.
It holds one `Dish` object: one `{ … }` inside. | Java object → JSON object.
Getters: `getName()` → key `name`, value `"Vada"` (text, so quoted). | Drop `get`, lower the first letter.
`getPrice()` → `"price":25` (number, no quotes). | Numbers are bare.
`isVeg()` → `"veg":true` (boolean, no quotes). | For booleans, the getter starts with `is`.
Keys appear in the same order as in the real run above: name, price, veg. Commas between pairs, no spaces (Jackson writes none). | Matches the real output's style.
**Final:** `[{"name":"Vada","price":25,"veg":true}]` |
:::
:::

::: turn
::: q type=text kind=to-json
q: A handler returns `new Dish[] { new Dish("Samosa", 15, true) }`, where `Dish` has getters `getName()`, `getPrice()` and `isVeg()`. Write the exact JSON body (no spaces), keys in the order name, price, veg.
answer: [{"name":"Samosa","price":15,"veg":true}]
mistake: {"name":"Samosa","price":15,"veg":true} => The method returns an array, even with one item: JSON needs `[ ]` around it.
mistake: [{"name":"Samosa","price":"15","veg":true}] => Numbers have no quotes in JSON.
mistake: [{"name":"Samosa","price":15,"isVeg":true}] => Jackson drops `is` from the getter name: `isVeg` → `veg`.
hint: An array of one object is still an array.
hint: Text in quotes; numbers and true/false without.
solution: An array with one object; keys from the getters: **`[{"name":"Samosa","price":15,"veg":true}]`**.
:::

::: q type=text kind=to-json
q: A class has a getter `public boolean isSpicy()`. What key does Jackson write for it in the JSON?
answer: spicy
accept: "spicy"
mistake: isSpicy => For a boolean getter, Jackson drops the `is`.
mistake: Spicy => After dropping `is`, the first letter is made lower-case.
hint: What happened to `isVeg()`?
hint: Drop `is`, lower the first letter.
solution: `isSpicy` → drop `is` → `Spicy` → lower the first letter → **`spicy`**.
:::
:::

::: change
**Delete `getPrice()`.** The field `price` is still in the class and still set by the constructor:

::: run ch2-noget-run show=steps
:::

The prices vanished from the JSON, with no error. Jackson shows what the getters show; a private field without
one is invisible. The phone app would now show every dish without a price. (Writing `public` on the field instead
would also make Jackson see it, but then any code could change it: the getter is the better door.)
:::

::: wrong
::: trap
**A class with no getters at all** gives `No serializer found for class … and no properties discovered` and a
500 error: Jackson found nothing to write.
:::

::: trap
**Returning `String` when you meant JSON.** `return "{\"name\":\"Idli\"}";` is sent as `text/plain`, and every
quote is yours to escape. Return objects and let Jackson write JSON.
:::

::: trap
**Expecting field names.** A field `private int cost;` with getter `getPrice()` gives the key `price`. The
getter decides.
:::
:::

::: real
Open `http://localhost:8080/menu` in a browser: most browsers show JSON with a "pretty print" option. Then try
`curl -H "Accept: text/plain" -i http://localhost:8080/menu` and read the status code: Spring cannot write a
`Dish[]` as plain text, and content negotiation says so (406 Not Acceptable).
:::

::: hood Records: data classes without the boilerplate
Since Java 16, `public record Dish(String name, int price, boolean veg) {}` declares the same class in one line:
private final fields, a constructor, and accessor methods `name()`, `price()`, `veg()`. Jackson understands
records and writes the same JSON. Most modern Spring code uses records for data it sends and receives; we used a
plain class first because it shows *why* the keys are what they are. Chapter 4 switches to records.
:::

::: keep
- **JSON**: `{ "key": value }` objects, `[ ]` arrays, quoted text, bare numbers and booleans.
- Return objects from a handler method; Spring and Jackson **serialize** them to JSON with `Content-Type: application/json`.
- Keys come from **getters** (`getPrice` → `price`, `isVeg` → `veg`); no getter, no key.

::: cards
What do `{ }` and `[ ]` mean in JSON? || An object (key–value pairs) and an array (a list).
Which are quoted in JSON: text, numbers, booleans? || Only text (and keys). Numbers and true/false are bare.
Where does Jackson get the JSON key names? || From the getters: drop get/is, lower the first letter.
What is serialization? || Turning an object into text or bytes (here JSON) to send or save; the reverse is deserialization.
What decides whether Spring sends text or JSON? || The handler's return type and the client's Accept header (content negotiation).
A field without a getter in the JSON? || Missing, silently.
:::
:::

## Lab: the port is taken, the Spring way
{id=ch2-lab kind=end}

::: lab Spring refuses to start
**Goal.** Meet Spring's version of chapter 1's busy port, read Spring's failure report, and fix it in two ways.

**Safety.** Only your own programs on your own computer; Ctrl+C in each terminal undoes everything.

**1. Break it.** Start piece 9 in terminal 1. In terminal 2, start it again:

::: run ch2-lab-busy show=steps cut=40
:::

**2. Read it.** Spring Boot catches common start-up failures and prints a **failure analysis** with three parts:
the banner `APPLICATION FAILED TO START`, a **Description** (what is wrong: `Port 8080 was already in use`) and an
**Action** (what to do). Read those before the long stack trace above them: they are written for you.

**3. Fix it, way 1: stop the other one.** As in chapter 1: Ctrl+C in terminal 1, or find the process with
`netstat -ano | findstr :8080` (Windows) or `lsof -i :8080` (Linux, macOS).

**4. Fix it, way 2: move this one.** Choose another port. On the command line:
`java -jar target/lunchbox-0.0.1-SNAPSHOT.jar --server.port=8081`, or for good, in
`src/main/resources/application.properties`:

::: src properties title=application.properties
spring.application.name=lunchbox
server.port=8081
:::

**5. Prove it.** With the first copy still on 8080, the second now starts on 8081 and answers there:

::: run ch2-lab-fixed
:::

**What you learned:** Spring reports start-up failures as Description + Action; read those first. And settings
such as the port live outside the code (`application.properties` or `--name=value`), so the same jar can run
differently in different places: the subject of chapter 7.
:::

## Field study: a company moves to Spring Boot
{id=ch2-field kind=end}

::: field Netflix and Spring Boot
**The case.** Netflix runs its streaming service on a very large number of Java services. In December 2018 its
engineering blog announced that Netflix was moving to **Spring Boot as its core Java framework**, after years of
building its own Java libraries (later published as "Netflix OSS"). Coverage at the time:
[DevClass, 20 December 2018](https://devclass.com/2018/12/20/netflix-tries-on-spring-boot-for-size-says-ill-take-it)
(checked 10 December 2026); the original post is titled "Netflix OSS and Spring Boot — Coming Full Circle" on the
Netflix TechBlog.

**What the post gives as reasons** (in our words): Spring's large community and well-supported libraries (data
access, security) meant Netflix did not have to maintain everything itself; Netflix said it would work with the
Spring team and contribute its own work back.

**The problem in numbers you can feel.** Lunchbox has one service. A company with hundreds of services, each
needing a web server, JSON, logging, configuration and security, must keep all of them on compatible versions of
dozens of libraries. Each of your {= out("ch2-b1-tree").count(":jar:") - 1 =} libraries, times hundreds of
services, is a lot of upgrading.

**How would I build this?** Questions, not answers:

1. Why might a company build its own framework first, and later move to a public one? (Think: what existed when
   it started, and who pays to maintain each choice?)
2. Spring Boot's parent `pom` pins one tested version of each library. Why is that worth even more to a
   company with hundreds of services than to you?
3. What would you need to know about every one of those services at 3 a.m. when one fails? (Chapters 11 and 12.)

**Notice the boring details** in your own startup log: the PID, the thread names (`main`, `nio-8080-exec-1`),
the logger names (`o.s.boot.tomcat.TomcatWebServer`, shortened package names). Each one answers a question an
engineer asks during an incident: which process? which thread? which part of the code?
:::

## Your piece of Lunchbox
{id=ch2-project kind=end}

::: project Lunchbox 0.2: on Spring Boot, speaking JSON
**What you have now:** a Spring Boot app with `MenuController`: `GET /` (text) and `GET /menu` (JSON from
`Dish[]`), with correct status codes, headers and byte counts done by Spring.

**Finish it:**

1. Add `GET /hours` returning `Open 12:40 to 13:00` as text.
2. Add a fourth field to `Dish`, `int calories`, with a getter; check the JSON gains a `calories` key.
3. Add `GET /menu/veg` returning only the vegetarian dishes as a `Dish[]` (count them first with a loop, then
   fill a new array of that size).
4. Run it on port 8081 using `application.properties`.

**Done when:** `curl -i` shows `application/json` for `/menu` and `/menu/veg`, and `text/plain` for `/hours`.

**Still wrong** (the next chapters fix it): the menu is typed into the controller; the controller makes its own
data; no way to place an order; nothing is tested.
:::

## The whole picture
{id=ch2-whole kind=end}

::: whole
Lunchbox 0.1 left a list of faults that would take weeks to fix by hand, and Spring Boot is the work others have
already done on them. Using other people's code begins with a **library**: compiled classes packaged as a jar
that your code calls. A project declares the libraries it needs as **dependencies**, and since every library
has dependencies of its own, collecting them by hand fails quickly. **Maven** solves this: from the `pom.xml` it
reads each dependency's coordinates (groupId, artifactId, version), downloads it and all its transitive
dependencies from Maven Central, compiles the project and packages it.

Calling libraries is not enough to avoid hand-written routing, so the next idea is to let code describe itself. An
**annotation** is a label on a class or method; kept with runtime retention, it can be read by the running program
through **reflection**, which lists methods, reads their labels and invokes them. A router built this way calls
methods it has never named, and so becomes a small **framework**: code that calls yours, the opposite of a
library.

**Spring Boot** is such a framework, assembled automatically. A project generated on start.spring.io declares a
**starter**, a tested set of dependencies, and a main class marked `@SpringBootApplication`. When it runs,
auto-configuration notices Tomcat on the class path and starts an **embedded server** inside the application, so
the whole program is one jar run with `java -jar`.

Routes become a **controller**, a class marked `@RestController`, whose **handler methods** each carry a **request
mapping** such as `@GetMapping("/menu")`. Spring builds a table of these mappings at start-up, calls the right
method on a Tomcat worker thread, and produces the response itself, including 404, 405 with `Allow`, and the
byte-exact `Content-Length` that chapter 1 had to compute.

Finally, data leaves as **JSON**, a text format of objects, arrays, strings, numbers and booleans. When a handler
returns objects, Spring hands them to Jackson for **serialization**, and the keys come from the getters, so a class
controls its JSON by what it exposes.

The result is Lunchbox 0.2: the same menu service in a fraction of the code, answering many visitors at once and
speaking JSON, with every layer of the sandwich accounted for.
:::

## Reference
{id=ch2-ref kind=end}

::: reference Chapter 2, for looking up
**Commands**

| Command | Does |
|---|---|
| `./mvnw package` (`mvnw.cmd` on Windows) | Compile, test, and build `target/<artifact>-<version>.jar` |
| `./mvnw -q package -DskipTests` | The same, quietly, without running tests |
| `./mvnw dependency:tree` | Print every dependency and transitive dependency |
| `java -jar target/lunchbox-0.0.1-SNAPSHOT.jar` | Run the app |
| `… --server.port=8081` | Run it on another port; `--debug` for the condition report |

**Annotations**

| Annotation | Meaning |
|---|---|
| `@SpringBootApplication` | Start here; scan this package and below; auto-configure |
| `@RestController` | A controller whose return values are reply bodies |
| `@GetMapping("/p")` | Map GET /p to this method (also `@PostMapping`, `@PutMapping`, `@DeleteMapping`) |
| `@Retention(RetentionPolicy.RUNTIME)` | Make your own annotation readable while running |

**Versions in this chapter** (from the real dependency tree): Spring Boot 4.2.0 · Spring Framework 7.1.0 ·
Tomcat 11.0.27 · Jackson 3.1.8 · Maven 3.10.2 (via the wrapper) · Java 25.

**Errors met:** `class file for … not found` (missing transitive library) · `APPLICATION FAILED TO START … Port
8080 was already in use` · silent 404 (no `@RestController`, class outside the package, retention not RUNTIME) ·
`Ambiguous mapping` · `No serializer found` (no getters) · 406 Not Acceptable.
:::

## Practice paper
{id=ch2-paper kind=end}

::: paper Chapter 2 · 30 marks · 45 minutes
**Q1. (4 marks)** What is a transitive dependency? Explain with the example from this chapter why Maven is needed
to manage them.

::: fold Model answer and marking
A transitive dependency is a library needed by one of your dependencies rather than declared by you (1). Example:
`jackson-databind` needs `jackson-core` and `jackson-annotations`; with only databind on the class path, the
program failed to compile (`class file for tools.jackson.core.TreeCodec not found`) (1). Maven reads each
library's own `pom` and downloads its dependencies automatically (1), with pinned, compatible versions, so builds
are repeatable (1).
:::

**Q2. (6 marks)** Write a Java annotation `@Route` that can be read at run time, and a loop that prints the
value of every `@Route` on the methods of a class `Pages`.

::: fold Model answer and marking
```java
@Retention(RetentionPolicy.RUNTIME)
@interface Route { String value(); }

for (Method m : Pages.class.getDeclaredMethods()) {
    Route r = m.getAnnotation(Route.class);
    if (r != null) System.out.println(r.value());
}
```
Marks: `@interface` with a `value()` element (1) · `RUNTIME` retention (2) · `getDeclaredMethods` (1) ·
`getAnnotation` with a null check (1) · reading `value()` (1).
:::

**Q3. (5 marks)** "You call a library; a framework calls you." Explain, and say which one Spring is when it calls
`menu()`.

::: fold Model answer and marking
A library is code your program calls when it chooses (1–2: example such as Jackson's `writeValueAsString`). A
framework controls the flow and calls your code at defined points (1–2), finding it by annotations and reflection
(1). When a request for `/menu` arrives, Spring calls `menu()`: it is acting as a framework (1).
:::

**Q4. (6 marks)** A controller has `@GetMapping("/")` and `@GetMapping("/menu")`. Give the status code for each and
explain: (a) `GET /menu` (b) `PUT /menu` (c) `GET /order` (d) `GET /menu` when the class has lost its
`@RestController`.

::: fold Model answer and marking
(a) 200: mapped path and method (1). (b) 405 with `Allow: GET`: path mapped, method not (2). (c) 404: no mapping
for the path (1). (d) 404: without `@RestController` the class is not a controller, so its mappings are never read
(2).
:::

**Q5. (5 marks)** A handler returns `new Dish[] { new Dish("Kulfi", 30, true) }`. `Dish` has `getName()`,
`getPrice()` and `isVeg()`. Write the response body and the `Content-Type`, and explain where the keys come from.

::: fold Model answer and marking
`[{"name":"Kulfi","price":30,"veg":true}]` (2), `Content-Type: application/json` (1). Keys come from the getters:
drop `get`/`is`, lower-case the first letter (2).
:::

**Q6. (4 marks)** A Spring Boot app fails with `Web server failed to start. Port 8080 was already in use.` Give two
different fixes.

::: fold Model answer and marking
Stop the process already on 8080 (find it with `netstat -ano` or `lsof -i :8080`) (2). Or run this app on another
port: `--server.port=8081` or `server.port=8081` in `application.properties` (2).
:::
:::

## Cheat sheet
{id=ch2-cheat kind=end}

::: cheat Chapter 2 on one page
**The picture:** framework (accept, read, route) · **your method** · framework (status, headers, bytes, send).

**Maven:** `pom.xml` lists dependencies `groupId:artifactId:version` → downloads them and theirs into `~/.m2` →
`./mvnw package` → `target/*.jar` → `java -jar`. Central path: dots→slashes/artifact/version/artifact-version.jar.

**Annotations:** `@interface X { String value(); }` + `@Retention(RUNTIME)` → read with
`m.getAnnotation(X.class)`; call with `m.invoke(obj)`. Library: you call it. Framework: it calls you.

**Spring Boot:** `@SpringBootApplication` = configuration + auto-configuration + component scan (this package
and below). Tomcat on the class path → embedded server on 8080.

**Controller:** `@RestController class C { @GetMapping("/menu") public Dish[] menu() {…} }`. Spring: 404 no path,
405 + `Allow` wrong method, `Content-Length` in bytes, `text/plain` for String, `application/json` for objects.

**JSON:** `{"key":value}` `[…]`, quoted text, bare numbers/booleans. Keys from getters (`isVeg` → `veg`).

**Silent failures:** no `@RestController` · class outside main package · retention not RUNTIME · missing getter.

**Port taken:** read Description + Action; `--server.port=8081` or `server.port=8081` in `application.properties`.
:::
