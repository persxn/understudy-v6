+++
num = 1
title = "A server is a program that answers"
promise = "After this chapter you can write a web server in plain Java, read every line a browser sends and every line a server answers, and test your server with a browser and with `curl`."
time = "4 hours"
+++

::: open
**The story.** Your school canteen has one counter, about 600 students and a 20-minute break. Each order
takes about 30 seconds at the counter. So serving everyone takes 600 × 30 = {=600*30=} seconds, which is
{=600*30/60=} minutes. The break is 20. Even ten counters would need {=600*30/60/10=} minutes.

The queue cannot be fixed by working faster at the counter. It can be fixed by **ordering before the bell**: from
a phone, during class change, and having the food packed when the bell rings. You are going to build that
service. It is called **Lunchbox**, and in this chapter you write the first version with nothing but the Java
you already know.

**The one picture of this chapter.** Every message on the web, in both directions, has the same four parts.
A *request* is what a phone sends to Lunchbox; a *response* is what Lunchbox sends back. You do not need the
words inside the boxes yet: just notice that there are four boxes.

::: svg caption="The four-part letter. A request (left) and a response (right) are both: a first line, labelled lines, one empty line, then the content."
<svg viewBox="0 0 360 230" role="img" aria-label="Two letters, each with four zones: first line, labelled lines, empty line, content">
<g font-size="12">
<rect x="6" y="6" width="166" height="216" rx="8" class="paper stroke" stroke-width="3"/>
<rect x="14" y="16" width="150" height="30" rx="4" fill="#ffbe0b" stroke="#141414" stroke-width="2"/>
<text x="89" y="36" text-anchor="middle" class="mono" fill="#141414" style="fill:#141414">GET /menu HTTP/1.1</text>
<rect x="14" y="52" width="150" height="66" rx="4" fill="#74c0fc" stroke="#141414" stroke-width="2"/>
<text x="20" y="70" class="mono" style="fill:#141414">Host: localhost</text>
<text x="20" y="88" class="mono" style="fill:#141414">Accept: */*</text>
<text x="20" y="106" class="mono" style="fill:#141414">User-Agent: curl</text>
<rect x="14" y="124" width="150" height="16" rx="4" fill="#dee2e6" stroke="#141414" stroke-width="2" stroke-dasharray="4 3"/>
<rect x="14" y="146" width="150" height="66" rx="4" fill="#d3f9d8" stroke="#141414" stroke-width="2" stroke-dasharray="5 4"/>
<text x="89" y="183" text-anchor="middle" style="fill:#141414">(often empty)</text>
<rect x="188" y="6" width="166" height="216" rx="8" class="paper stroke" stroke-width="3"/>
<rect x="196" y="16" width="150" height="30" rx="4" fill="#ffbe0b" stroke="#141414" stroke-width="2"/>
<text x="271" y="36" text-anchor="middle" class="mono" style="fill:#141414">HTTP/1.1 200 OK</text>
<rect x="196" y="52" width="150" height="66" rx="4" fill="#74c0fc" stroke="#141414" stroke-width="2"/>
<text x="202" y="76" class="mono" style="fill:#141414">Content-Type: …</text>
<text x="202" y="100" class="mono" style="fill:#141414">Content-Length: 33</text>
<rect x="196" y="124" width="150" height="16" rx="4" fill="#dee2e6" stroke="#141414" stroke-width="2" stroke-dasharray="4 3"/>
<rect x="196" y="146" width="150" height="66" rx="4" fill="#d3f9d8" stroke="#141414" stroke-width="2"/>
<text x="202" y="170" class="mono" style="fill:#141414">Idli ₹30</text>
<text x="202" y="188" class="mono" style="fill:#141414">Dosa ₹40</text>
<text x="202" y="206" class="mono" style="fill:#141414">Vada ₹25</text>
</g>
</svg>
:::

Everything in this chapter is a question about one of those four zones. Which first line? Which labels? Why the
empty line? How long is the content? Once you can draw the letter, you can work out the rest.

::: readiness
Can you write a `while` loop that stops when a `String` is empty, using `break`? || `while (true) { String s = sc.nextLine(); if (s.isEmpty()) { break; } }` If this looks new, revise loops first: everything else here builds on them. ||
Do you know what a server, a client and a port are? || A server waits for others to connect and answers them; a client connects; a port is the number that picks which program on a computer gets the connection. || wait
Can you read an HTTP request line such as `GET /menu HTTP/1.1`? || Method `GET`, path `/menu`, version `HTTP/1.1`, separated by single spaces. || request
Do you know why `Content-Length` must count bytes and not characters? || Because the receiver reads exactly that many bytes, and a character such as ₹ takes three bytes in UTF-8. || bytes
:::

**What you need:** a computer with Java 25 (the [setup note](#setup) shows how), a terminal, and a browser.
A phone is enough for reading, the widgets and the practice; the programs need a computer.
:::

## Setup: Java and two terminals
{id=setup kind=end}

You need the Java Development Kit (JDK), version 25 or newer. Check with `java -version` in a terminal. If the
command is missing, install a JDK (for example Eclipse Temurin from adoptium.net, chosen because it is free and
needs no account), then open a new terminal and check again.

You will often need **two terminals at once**: one runs the server, which sits waiting and keeps that window busy;
the other is where you act as the visitor. On Windows, open two "Terminal" or "Command Prompt" windows; on macOS
or Linux, two Terminal windows. `curl` is already on Windows 10 and later, macOS and most Linux systems.

Every program in this chapter is a single file run with `java Server.java`. Since Java 11, `java` can compile and
run a one-file program in one step, so there is no separate `javac` step yet.

## 1.1 A program that waits
{id=wait teaches=server,client,port needs=class,object,method time=30 glosses=http code_glosses=exceptions}

::: already
Already know client, server and port? Read the [Keep it](#wait-keep) box and [skip to 1.2](#request).
:::

::: question
Six hundred phones want to send orders to Lunchbox, which runs on a laptop in the canteen. A phone cannot call
a Java method that lives on another computer. So how does an order get from a phone into your program at all?
:::

::: breath
A **server** is an ordinary program that sits waiting for other programs to connect to it, and answers them.
The program that connects is the **client**, and the numbered door it connects through is a **port**.
:::

::: build
First, two plain words. A **network** is computers joined together (by Wi-Fi or cables). To **connect** means
two programs open a line to each other, like a phone call, so they can send text back and forth; the two
programs can be on two computers or on the same one.

Let us build the waiting part first, and name it afterwards. Here is the smallest program that waits for a
visitor. It uses two classes from Java's library: `ServerSocket`, which waits, and `Socket`, which is one
connection.

::: piece Piece 1: open a door and wait
::: code code/ch1/p1/Server.java
:::

Read it one line at a time:

::: steps
`import java.net.ServerSocket;` | The networking classes live in the package `java.net`, like `Scanner` lives in `java.util`.
`throws Exception` on `main` | Network calls can fail (the door may already be taken). When something fails, Java stops with an *exception*: the red error text you have seen for a wrong array index. `throws Exception` says "this method may stop like that"; chapter 4 handles failures properly.
`ServerSocket door = new ServerSocket(8080);` | Ask the operating system for door number 8080 on this computer. From now on, anyone who connects to 8080 is handed to *this* program.
`Socket visitor = door.accept();` | **The program stops on this line** and waits, for a second or for a week, until someone connects. Then `accept()` returns a `Socket`: the connection to that one visitor.
`System.out.println("Someone connected!");` | Proof on our screen that the visitor arrived.
`visitor.close(); door.close();` | Hang up on the visitor and give door 8080 back to the operating system.
:::
:::

Now run it. In **terminal 1** start the server; it prints one line and then sits there, waiting. In **terminal
2** be the visitor with `curl`, a program that connects to a server and prints whatever comes back.
`http://localhost:8080/` means: talk the web's language (HTTP, section 1.2) to *this same computer*
(`localhost`), door 8080. (`-sS` hides curl's progress bar but keeps its error messages; `-i` is explained in 1.3.)

::: run ch1-p1
:::

Read both windows. The server did exactly what the code says: it waited, someone connected, it printed
`Someone connected!` and it hung up. And curl? It connected, waited for an answer, and got nothing:
**Empty reply from server**. Our program never said a word. Connecting is not the same as talking; talking
is section 1.2.

::: analogy
A big school building has many numbered windows: the canteen is window 8080, the library is window 5432. You
walk to a window number, not to a person. Whoever has been given that window answers.
**Where the comparison stops being true:** a canteen window serves one person at a time, but one real port can
hold thousands of conversations at once (see Under the hood). And a port is not a place at all: it is just a
number the operating system uses to decide which program gets the connection.
:::
:::

::: names
::: define server
term: Server
plain: A program that waits for other programs to connect to it, and answers them.
textbook: A server is a program that listens on a network port and provides a service to clients that connect to it.
confused: People also say "server" for the *computer* that runs such programs. In this book, a server is the program unless we say "server machine".
:::

::: define client
term: Client
plain: The program that makes the connection and asks for something: a browser, `curl`, a phone app.
textbook: A client is a program that initiates a connection to a server in order to request a service.
confused: Client and server are *roles in one conversation*, not kinds of computer. The same program can be a server in one conversation and a client in another.
:::

::: define port
term: Port
plain: A number from 0 to 65535 that picks which program on a computer gets an incoming connection.
textbook: A port is a 16-bit number that identifies a communication endpoint on a host, so that the operating system can deliver incoming connections to the right program.
read: "port eighty-eighty" for 8080.
confused: An *IP address* picks the computer; the port picks the program on it. Also not a "USB port" or any hardware socket.
:::
:::

::: watch
Step through what happened in the run above. Press ▶ (or swipe) to move one step.

::: seq title="Piece 1: connect, then hang up"
lanes: curl | Lunchbox
@ Lunchbox: new ServerSocket(8080) // Lunchbox asks the operating system for port 8080. From now on, connections to 8080 come to it.
@ Lunchbox: accept() … waiting // The program is frozen on `accept()`. Nothing happens until someone connects.
curl -> Lunchbox: connect to port 8080 // You run `curl http://localhost:8080/`. curl connects to port 8080, so the operating system hands the connection to Lunchbox.
@ Lunchbox: prints "Someone connected!" // `accept()` returns a `Socket`. The program moves on to the next line.
Lunchbox --x curl: close() without a word // Lunchbox hangs up. It never sent anything.
@ curl: Empty reply from server // curl reports what it saw: a connection, then nothing.
:::
:::

::: why
**Why do ports exist?** One computer runs many programs that use the network at the same time: a browser, a
music app, Lunchbox, later a database. When a connection arrives, the operating system must decide which
program gets it. The port number is the label it uses. No port, no way to choose.

**Why 0 to 65535?** A **bit** is one digit that is either 0 or 1. The port number is stored in 16 bits, inside
the label every connection carries (that label belongs to TCP, the delivery system under the web, and was fixed
in 1981 in the document RFC 793). Each bit has 2 choices, so 16 bits give
2 × 2 × … (16 times) = 2¹⁶ = {=2**16=} different numbers. Counting starts at 0, so the largest is
{=2**16-1=}.

**Why 8080?** The standard port for the web is 80: when you type a web address without a port, the browser
uses 80. On Linux and macOS, ports below 1024 traditionally need administrator rights, so developers pick a
number above 1024 that is easy to remember. 8080 is "80, twice". Nothing in Java requires it.

**Why is a client "the one who connects"?** Because only one side can wait. If both programs waited, nothing
would ever happen; if both dialled at once, nobody would be there to pick up. So every conversation has one
waiting side (server) and one dialling side (client).

Try it with your own numbers: type a port and see which program the operating system would hand the
connection to.

::: widget ports
{"listening": [[8080, "Lunchbox (your Java server)"], [5432, "PostgreSQL (a database, chapter 6)"], [631, "the printer service"]]}
:::
:::

::: example id=ex-ports kind=port-count title="How many ports, and the largest one"
var: bits = 16 | 1..32
ask: A port number is stored in {bits} bits. How many different port numbers are there, and what is the largest one?
step: One bit has 2 values: 0 or 1. | Start from the smallest case and grow it.
step: 2 bits have 2 × 2 = 4 patterns: 00, 01, 10, 11. | Each new bit doubles the count: every old pattern appears once with a 0 added and once with a 1.
step: So {bits} bits have 2^{bits} = {= 2^bits =} patterns. | Doubling {bits} times from 1.
step: The patterns are the numbers 0, 1, 2, … in order: 00 is 0, 01 is 1, 10 is 2, 11 is 3. | This is counting in base 2 (binary), which starts at 0.
step: The largest is {= 2^bits =} − 1 = {= 2^bits - 1 =}. | {= 2^bits =} numbers starting at 0 end one short of {= 2^bits =}.
final: {= 2^bits =} port numbers, from 0 to {= 2^bits - 1 =}.
practice: A made-up network stores its port numbers in **{bits} bits**. How many different port numbers does it have?
try: bits = 3..20
start: bits = 12
answer: 2^bits
mistake: 2^bits - 1 => That is the *largest* port number. Counting starts at 0, so there is one more number than the largest one.
mistake: 2*bits => You multiplied {bits} × 2. Each extra bit *doubles* the count: 2 × 2 × … {bits} times.
mistake: bits^2 => That is {bits} × {bits}. The count is 2 multiplied by itself {bits} times, not {bits} multiplied by itself.
hint: Start small: 1 bit gives 2 numbers, 2 bits give 4, 3 bits give 8. What happens each time you add a bit?
hint: {bits} bits give 2^{bits} numbers. Work it out by doubling from 2.
:::

::: worked kind=who-is-client title="Who is the client?"
**Question.** A student's phone asks Lunchbox for the menu. To answer, Lunchbox asks a database program for
today's prices. Name the client and the server in each of the two conversations.

::: steps
Conversation 1: the phone connects to Lunchbox. | The client is whoever connects (dials) first.
So in conversation 1 the phone is the client and Lunchbox is the server. | Lunchbox was waiting at its port.
Conversation 2: Lunchbox connects to the database. | Again: who dials?
So in conversation 2 Lunchbox is the client and the database is the server. | The database waits at its own port (5432 for PostgreSQL).
**Final:** phone → Lunchbox: client = phone, server = Lunchbox. Lunchbox → database: client = Lunchbox, server = database. Lunchbox is a server *and* a client. |
:::
:::

::: fast
**Client = whoever dials first. Server = whoever was already waiting.** This works because those are the
definitions: the roles come from who opens the connection, not from the size of the machine or who has the data.
It never fails, but beware the word "server" meaning a *machine* in everyday talk.
:::

::: turn
::: q from=ex-ports
:::

::: q type=choice kind=who-is-client
q: Lunchbox needs to take a payment, so it connects to the bank's server and sends the amount. In **that** conversation (Lunchbox and the bank), which program is the client?
choice: The student's phone
choice: Lunchbox
choice: The bank's server
answer: 2
hint: The client is decided by one thing only. What is it?
hint: Who opens the connection in the Lunchbox–bank conversation?
solution: Lunchbox opens the connection to the bank, so **Lunchbox is the client** and the bank is the server. The phone is not part of this conversation at all.
:::

::: q type=explain
q: In two or three sentences: why does a computer need port numbers at all?
keys: many programs on one computer => (many|several|more than one|multiple) (program|app)|other programs | the operating system must choose => (choose|decide|pick|deliver|hand|which program|right program) | the port is the label => (port|number).*(label|identif|tells|picks|choose|which)|(which|right) program
hint: Think about your laptop: how many programs might be using the network right now?
hint: When a connection arrives, someone has to decide which of those programs gets it. What does that someone look at?
solution: A computer runs many programs that use the network at once. When a connection arrives, the operating system must decide which program gets it, and the port number is the label it uses to choose. Without ports there would be no way to tell the programs apart.
:::
:::

::: change
**Connect twice.** Piece 1 accepts one visitor and then closes the door and ends. So what does a second visitor
get? Here is the real run: two `curl` commands, one after the other.

::: run ch1-p1-twice
:::

The first curl got an empty reply, as before. The second got **Could not connect**: by then the program had
ended and nobody was waiting at 8080. That one change of situation (a second visitor) tells you exactly what
the program is missing: a loop around `accept()`. We add it in piece 5.
:::

::: wrong
::: trap
**`Could not connect to server` / "connection refused".** Nobody is waiting at that port. Either the server is
not running, it has already ended (like piece 1 after one visitor), or you typed a different port.
:::

::: trap
**`java.net.BindException: Address already in use`.** Another program already holds that port, usually *your
own server from earlier*, still running in another terminal. The [lab](#lab) at the end of the chapter causes this
on purpose and fixes it.
:::

::: trap
**"The terminal froze."** It did not: your server is waiting on `accept()`, as designed. Use a second
terminal to be the client. Stop a server with **Ctrl+C**.
:::

**What examiners expect:** "client" and "server" are roles, so a question such as "Is a database a client or a
server?" has the answer "it depends on the conversation; usually it is the server for the application".
:::

::: real
Every website you have opened was a program like this one, waiting at port 80 or 443. You can see which ports
your own computer is waiting on. Start any server from this chapter and, in the other terminal, ask the
operating system for its list of waiting ports:

::: run ch1-netstat
:::

`LISTENING` means "a program is waiting here": find the lines ending in `:8080`. The numbers before the colon
are network addresses; you can ignore them for now (`0.0.0.0` and `[::]` both mean "every address this computer
has"). On Linux or macOS the command is
`ss -ltn` or `lsof -iTCP -sTCP:LISTEN` (not run here: this book was built on Windows).
:::

::: hood One port, thousands of conversations
`accept()` returns a **new** `Socket` for each visitor, and the `ServerSocket` keeps waiting at the port. A
connection is identified by **four numbers**: the client's address, the client's port, the server's address and
the server's port. The client's port is picked by the client's operating system at random from a high range
(it is called an *ephemeral* port). So two visitors to port 8080 differ in their client port, and one server
port can hold as many conversations as the machine has memory for.

**A misconception even working developers hold:** "each new connection uses up a new server port". It does not;
all of them share 8080. What runs out under heavy load is usually the *client's* supply of ephemeral ports, or
memory, never the server's port.

**Visitors who arrive while you are busy** wait in a queue kept by the operating system until your program calls
`accept()` again. For `new ServerSocket(8080)`, Java's documentation sets that queue's maximum length to 50.
:::

::: keep
- A **server** waits at a **port**; a **client** connects to it. The roles come from who dials first.
- A port is a 16-bit number (0 to {=2**16-1=}) that tells the operating system which program gets a connection.
- `new ServerSocket(port)` takes the port; `accept()` waits and returns one connection as a `Socket`.

::: hook
**8080 = "80, twice".** Port 80 is the web's standard; 8080 is the developers' copy.
:::

::: cards
What is a server? || A program that waits at a port for others to connect, and answers them.
Client or server: who decides the role? || Whoever opens the connection (dials first) is the client.
Why do port numbers exist? || One computer runs many network programs; the port tells the operating system which program gets a connection.
How many port numbers are there, and why? || {=2**16=} (0 to {=2**16-1=}), because the port field is 16 bits.
What does `accept()` do? || Waits until a client connects, then returns a `Socket` for that one connection.
`Could not connect` / connection refused means? || Nobody is waiting at that port: server not started, already ended, or wrong port.
:::
:::

## 1.2 What the browser says
{id=request teaches=http,request-line,header needs=server,client,port time=35 glosses=http-method}

::: already
Can you name the parts of `GET /menu HTTP/1.1` and say what the empty line after the headers is for? Then
[skip to 1.3](#response).
:::

::: question
When you type `localhost:8080/menu` into a browser and press Enter, the browser connects to Lunchbox (section
1.1) and then *sends something*. It is not a Java object and not a method call; Lunchbox is a separate program.
So what exactly arrives, and how will Lunchbox know when the browser has finished sending?
:::

::: breath
The browser sends a few **plain lines of text**: the first line says what it wants, the next lines are labelled
extras like `Host: localhost:8080`, and an empty line says "I have finished". That agreed format is called
**HTTP**.
:::

::: build
We do not have to guess what the browser sends: we can print it. You already know how to read lines with
`Scanner`. A `Scanner` can read from any stream of text, not only the keyboard: `visitor.getInputStream()` is
the stream of text arriving from the visitor (a *stream* is like a pipe: data flows through it one piece after
another).

::: piece Piece 2: print what the visitor sends
::: try
goal: Change piece 1 so that, after `accept()`, it prints every line the visitor sends, numbered from 1, and stops at the first **empty** line. Write it yourself before you read ours.
expect: 1: GET /menu HTTP/1.1
2: Host: localhost:8080
3: User-Agent: curl/8.21.0
4: Accept: */*
(blank line: the request is over)
hint: `Scanner in = new Scanner(visitor.getInputStream());` reads from the visitor instead of the keyboard.
hint: Loop with `while (in.hasNextLine())`, read with `in.nextLine()`, and keep a counter `int number = 1;`.
hint: Inside the loop: `if (line.isEmpty()) { break; }` comes *before* the print, so the empty line is not printed.
:::

::: code code/ch1/p2/Server.java from=code/ch1/p1/Server.java
:::

::: steps
`new Scanner(visitor.getInputStream())` | The same `Scanner` you use for `System.in`, aimed at the network instead of the keyboard.
`while (in.hasNextLine())` | Keep reading while the visitor still has lines to send.
`if (line.isEmpty()) { break; }` | An empty line means "the visitor has finished". Stop *before* printing it.
`System.out.println(number + ": " + line);` | Number the lines so we can talk about "line 1", "line 2".
:::
:::

Run it and make `curl` ask for `/menu`:

::: run ch1-p2
:::

curl still says *Empty reply*: we read the request but never answered (that is 1.3). But look at terminal 1:
**that is the request**, exactly as it arrived. Four lines, then an empty line.

A browser sends more. Here is the same server visited by a real web browser (Microsoft Edge):

::: run ch1-p2-browser show=server
:::

Fifteen lines instead of four, but the same shape: **line 1 says what is wanted; every other line is
`Name: value`; an empty line ends it.** The extra labels tell Lunchbox things such as which languages the reader
prefers (`Accept-Language`) and which compressed formats the browser can unpack (`Accept-Encoding`).

The shape is the top half of the chapter's picture, the four-part letter: **first line**, **labelled lines**,
**empty line**, **content**. A request that only asks for something has no content, so its letter ends at the
empty line.

::: analogy
It is a form letter to the canteen. The first line: "I want: the menu (form version 1.1)". Then labelled extras:
"Address: canteen, window 8080", "Written by: Edge on Windows", "I read: English". Then a blank line, which
means "end of letter". **Where it stops being true:** a human reader can guess past a blot of ink; a program cannot. One
missing space or a wrong line ending can make the whole letter unreadable to the server.
:::
:::

::: names
::: define http
term: HTTP
plain: The agreed format of the text that browsers and servers send each other: which lines, in which order, meaning what.
textbook: HTTP (HyperText Transfer Protocol) is an application-level protocol in which a client sends a request message to a server and the server returns a response message.
letters: **H**yper**T**ext **T**ransfer **P**rotocol. *Hypertext*: text with links to other text. *Transfer*: moving it. *Protocol*: the agreed rules of a conversation.
read: "aitch-tee-tee-pee", letter by letter.
confused: **HTML** is the language web *pages* are written in; HTTP is the *delivery* format that carries them (and anything else). **HTTPS** is HTTP sent through an encrypted connection (chapter 9).
:::

::: define request-line
term: Request line
plain: The first line of a request: what to do, to which thing, in which version of HTTP.
textbook: The request line is the first line of an HTTP request, consisting of the method, the request target and the protocol version, separated by single spaces.
confused: It holds only the *path* (`/menu`), not the full web address; the computer's name goes in the `Host` header.
:::

::: define header
term: Header
plain: One labelled line after the first line, in the form `Name: value`, carrying extra information.
textbook: A header field is a name–value pair in an HTTP message that carries metadata about the message or the sender.
read: Also called a "header field". The block of all of them is "the headers".
confused: The **headers** are the labelled lines; the **body** is the content after the empty line (section 1.3). In everyday talk "header" also means the top of a web page; unrelated.
:::
:::

::: watch
::: seq title="How curl sends its request"
lanes: curl | Lunchbox
curl -> Lunchbox: connect to port 8080 // As in 1.1: first the connection.
curl -> Lunchbox: GET /menu HTTP/1.1 // The **request line**: `GET` (what to do: "give me"; called the HTTP *method*, a word in the message, not a Java method), `/menu` (the *path*: which thing), `HTTP/1.1` (the version).
curl -> Lunchbox: Host: localhost:8080 // A **header**: which computer-and-port the client thinks it is talking to.
curl -> Lunchbox: User-Agent: curl/8.21.0 // A header: which program is asking.
curl -> Lunchbox: Accept: */* // A header: which kinds of content the client can handle. `*/*` means "anything".
curl -> Lunchbox: (empty line) // The empty line: "my request is complete".
@ Lunchbox: isEmpty() → break // Lunchbox's loop sees the empty line and stops reading. Now it could answer.
:::
:::

::: why
**Why an empty line, and not "always 3 headers"?** A request may carry any number of headers: curl sent 3,
Edge sent 14. Lunchbox reads line by line and cannot know in advance how many will come. It needs a marker that
can never be mistaken for a header. A header always has a name, so it is never empty: an **empty line can only
mean "the end"**. That is why it was chosen.

**Why text at all?** Because people could read it and test it with the simplest tools, as you just did. That
made the early web easy to build and debug. (HTTP/2 and HTTP/3 later packed the same fields into a compact
binary form for speed; the *meaning* — method, path, headers — stayed the same.)

**Why a `Host` header, when the browser already connected to that computer?** Because one computer can run
hundreds of websites behind one port. The connection only reaches the computer; `Host` says *which site* on it.
HTTP/1.1 requires every request to carry it.

Build a request yourself and see how a server would read it. Try removing the empty line, or putting two
spaces in the request line.

::: widget request
{}
:::
:::

::: worked kind=read-request title="Read a real request"
**Question.** Here are the first five lines Edge sent in the run above, followed by more headers and an empty
line. Name the method, the path and the version, and say how many headers the whole request had. (Lunchbox
printed 15 numbered lines before the empty line.)

```
GET /menu HTTP/1.1
Host: localhost:8080
Connection: keep-alive
sec-ch-ua: "Chromium";v="158", …
sec-ch-ua-mobile: ?0
```

::: steps
Take line 1 only: `GET /menu HTTP/1.1`. | The request line is always the first line, and it alone holds method, path and version.
Split it at the single spaces: `GET`, `/menu`, `HTTP/1.1`. | The request line is exactly three parts separated by single spaces.
Method `GET`, path `/menu`, version `HTTP/1.1`. | In that order, always.
Lunchbox printed 15 numbered lines before the empty line. | Count from the real run, not from memory.
Headers = 15 − 1 = {=15-1=}. | Line 1 is the request line, not a header.
**Final:** method `GET`, path `/menu`, version `HTTP/1.1`, {=15-1=} headers. |
:::
:::

::: turn
::: q type=text kind=read-request
q: A request starts like this:<br>`GET /menu/today HTTP/1.1`<br>`Host: lunchbox.school.example`<br>`Accept-Language: hi, en`<br>What is its **path**?
answer: /menu/today
mistake: /menu => Read the whole middle part of the request line, up to the next space.
mistake: lunchbox.school.example/menu/today => That joins the `Host` header to the path. The path is only what is in the request line.
mistake: get => That is the method. The path is the second part.
hint: The path is in the first line only. Which part of it?
hint: Split `GET /menu/today HTTP/1.1` at the spaces and take the middle part.
solution: The request line splits into `GET`, `/menu/today` and `HTTP/1.1`. The path is the middle part: **`/menu/today`**.
:::

::: q type=number kind=read-request
q: A request arrives as these lines, then an empty line:<br>`GET / HTTP/1.1`<br>`Host: localhost:8080`<br>`User-Agent: curl/8.21.0`<br>`Accept: */*`<br>How many **headers** does it have?
answer: 3
mistake: 4 => The first line is the request line, not a header.
mistake: 5 => The empty line ends the headers; it is not one of them. And the first line is the request line.
hint: Which line is not of the form `Name: value`?
hint: Count only the `Name: value` lines.
solution: Line 1 is the request line. The `Name: value` lines are `Host`, `User-Agent` and `Accept`: **3 headers**.
:::

::: q type=explain
q: Why does an HTTP request end its headers with an empty line?
keys: the server reads line by line => line by line|one line at a time|reads lines|each line | the number of headers is not fixed => (any|different|unknown|not fixed|varies|vary).{0,20}(number|count|how many)|(how many|number of) headers|can't know|cannot know|doesn't know | an empty line can never be a header => (header|it).{0,30}(never|cannot|can't|always).{0,20}(empty|name)|unambiguous|can only mean
hint: Could the server know how many headers are coming before it reads them? Compare curl's request with Edge's.
hint: What does every header have that an empty line does not?
solution: The server reads the request line by line and cannot know how many headers will come (curl sent 3, Edge 14). It needs an end marker that can never be mistaken for a header. Every header has a name, so it is never empty; an empty line can only mean "the headers are over".
:::
:::

::: change
**Lose the empty line.** In the request builder above, clear the tick on "end with an empty line". The server's loop never
sees `isEmpty()`, so it keeps waiting for more headers. The client, meanwhile, waits for an answer. Both wait
for each other until one gives up. (A real server gives up after a timeout; ours would wait forever.)
:::

::: wrong
::: trap
**Thinking the full address is in the request line.** `http://lunchbox.example:8080/menu` is *split*: the
computer and port were used to connect, the name goes in `Host`, and only `/menu` is in the request line.
:::

::: trap
**Header names are not case-sensitive.** `Host`, `host` and `HOST` are the same header. Curl writes `Host`;
Edge wrote `sec-ch-ua` in lower case. Compare names ignoring case.
:::

::: trap
**Strict servers reject sloppy lines.** Two spaces in the request line, or a header with no colon, can get a
`400 Bad Request` from a real server. Our tiny server is lenient; do not rely on that.
:::
:::

::: real
Run piece 2 and open `http://localhost:8080/menu` in your own browser. Compare its lines with Edge's above:
which headers does your browser add? On a laptop, every browser also shows requests in its developer tools
(press F12, open **Network**, reload the page, click the first row).
:::

::: hood What the browser's extra headers are for
- `sec-ch-ua…` are **client hints**: the browser volunteering its brand and platform in a structured way,
  instead of the long, messy `User-Agent` string.
- `Sec-Fetch-Site`, `Sec-Fetch-Mode`, `Sec-Fetch-Dest` are **fetch metadata**: they tell the server *why* the
  request was made (typed by the user, a link from another site, an image on a page). Servers use them to
  refuse suspicious cross-site requests: a security tool you will meet in chapter 9.
- `q=0.9` in `Accept` and `Accept-Language` is a **preference weight** from 0 to 1: "English, but I'd rather
  have something else first".
- Edge's run ended with `ERR_CONNECTION_REFUSED`, not "empty response": the browser connected **again**, and by
  then our one-visitor server had ended. Browsers open extra connections and retry in ways a simple client like
  curl does not. A real server must survive visitors it did not expect: that is piece 5.
:::

::: keep
- An HTTP request is lines of text: a **request line** (`method path version`), then **headers**
  (`Name: value`), then an **empty line**.
- The empty line is the end marker, because the number of headers varies and a header is never empty.
- The request line has only the path; the site's name is in the `Host` header.

::: cards
What are the three parts of a request line, in order? || Method, path, version: `GET /menu HTTP/1.1`.
What is a header? || A `Name: value` line after the request line, carrying extra information.
How does a server know the headers are finished? || An empty line. It can never be a header, because every header has a name.
Where is the website's name in a request? || In the `Host` header, not in the request line.
What does HTTP stand for? || HyperText Transfer Protocol: the agreed format of requests and responses on the web.
Are header names case-sensitive? || No. `Host` and `host` are the same header.
:::
:::

## 1.3 Answering: the response
{id=response teaches=response,status-code,body needs=http,request-line,header time=35}

::: already
Can you write the four parts of a response by hand and say what 404 and 500 mean? Then
[skip to 1.4](#bytes).
:::

::: question
curl keeps saying *Empty reply from server*. What exactly must Lunchbox send back so that curl, and a browser,
print `Hello from Lunchbox!`?
:::

::: breath
The answer is the same four-part letter in the other direction: a first line with a **number that says how it
went** (200 means "fine"), labelled lines, an empty line, then the **content**.
:::

::: build
To write to the visitor we need the opposite of `getInputStream()`: `visitor.getOutputStream()`. And to print
text into it, a class you have used every day without knowing its name: **`System.out` is a `PrintStream`**
aimed at your screen. `new PrintStream(visitor.getOutputStream())` is a `PrintStream` aimed at the visitor.
`print` works exactly the same way.

::: piece Piece 3: send a reply
::: try
goal: After the reading loop, send the four parts of a reply: the line `HTTP/1.1 200 OK`, a header `Content-Length` with the number of characters in the content, an empty line, and the content `Hello from Lunchbox!`. End every line with `\r\n` (the two characters HTTP uses to end a line: explained just below).
expect: HTTP/1.1 200 OK
Content-Length: 20

Hello from Lunchbox!
hint: `PrintStream out = new PrintStream(visitor.getOutputStream());` then `out.print(...)` for each part.
hint: Build the header with `"Content-Length: " + body.length() + "\r\n"`, and send `"\r\n"` alone for the empty line.
hint: After the last `print`, call `out.flush();`. Java may hold printed text back in memory (a *buffer*) to send it in bigger pieces; `flush()` sends it now.
:::

::: code code/ch1/p3/Server.java from=code/ch1/p2/Server.java
:::

::: steps
`String body = "Hello from Lunchbox!";` | Decide the content first, because the header before it must state its length.
`new PrintStream(visitor.getOutputStream())` | A `PrintStream`, like `System.out`, but aimed at the visitor.
`out.print("HTTP/1.1 200 OK\r\n");` | The **status line**: version, the number 200, and the words "OK" for humans.
`"Content-Length: " + body.length()` | A header saying how long the content is, so the client knows where it ends.
`out.print("\r\n");` | The empty line: "headers over, content next".
`out.print(body); out.flush();` | The content, then push out anything still held in memory.
:::

**Why `\r\n` and not `println`?** HTTP says every line ends with two characters: `\r` moves to the start of the
line and `\n` moves down one line (their names, carriage return and line feed, come from old typewriters).
`println` ends lines with whatever your operating system prefers: `\r\n` on Windows but only `\n` on Linux and
macOS. A server must not change its language depending on where it runs, so we write `\r\n` ourselves.
:::

::: run ch1-p3
:::

**It answers.** `-i` asked curl to show the whole reply, not just the content: the status line, our one header,
the empty line, and the content. Every character there came from one of our `print` calls. Open
`http://localhost:8080/` in a browser and it shows `Hello from Lunchbox!` too.
:::

::: names
::: define response
term: Response
plain: The message a server sends back after a request: a status line, headers, an empty line, and the content.
textbook: An HTTP response is the message a server returns to a client, consisting of a status line, header fields, an empty line and an optional message body.
confused: Request = client to server; response = server to client. Same four-part shape, different first line.
:::

::: define status-code
term: Status code
plain: The three-digit number in the response's first line that says how the request went: 200 fine, 404 not found, 500 the server failed.
textbook: A status code is a three-digit integer in the status line of an HTTP response that indicates the result of the server's attempt to satisfy the request; its first digit gives the class of the response.
read: Say the digits as a number: "two hundred", "four-oh-four".
confused: The words after the number ("OK", "Not Found") are the **reason phrase**: only for humans; programs read the number.
:::

::: define body
term: Body
plain: The content of a message: everything after the empty line. For a response, usually the actual thing asked for (a menu, a page, a picture).
textbook: The message body is the optional sequence of bytes that follows the header section of an HTTP message and carries its content.
read: Also "message body", "payload" or "content".
confused: The **headers** describe the content; the **body** *is* the content.
:::
:::

::: watch
::: seq title="A full request and response"
lanes: curl | Lunchbox
curl -> Lunchbox: GET / HTTP/1.1 (+ 3 headers, empty line) // The request from 1.2, in one step.
@ Lunchbox: reads until the empty line // Lunchbox now knows the request is complete.
Lunchbox -> curl: HTTP/1.1 200 OK // The **status line**: version, **status code** 200, reason phrase "OK".
Lunchbox -> curl: Content-Length: 20 // A header: "the content is 20 long". curl will read exactly that much.
Lunchbox -> curl: (empty line) // Headers over.
Lunchbox -> curl: Hello from Lunchbox! // The **body**: 20 characters.
@ curl: prints the reply, done // curl counted 20, so it knows the reply is complete.
:::
:::

::: why
**Why a number *and* words?** Programs need something exact to test (`if (status == 404)`); people need
something readable in a log. So the line carries both, and programs ignore the words. HTTP/2 dropped the words
entirely.

**Why three digits, grouped by the first one?** So that a program can understand a code it has never seen. The
first digit is the class:

| First digit | Class | Whose side? | Example |
|---|---|---|---|
| 1xx | information | in progress | 101 Switching Protocols |
| 2xx | success | fine | 200 OK |
| 3xx | redirection | look elsewhere | 301 Moved Permanently |
| 4xx | client error | **the client** asked wrongly | 404 Not Found |
| 5xx | server error | **the server** failed | 500 Internal Server Error |

The HTTP rules say a client that receives an unknown code must keep its first digit and treat the rest as 00:
an unknown `429` is handled like `400`. The grouping is what makes the system safe to extend.

**Why `Content-Length`?** The client must know where the body ends. Without it, the only signal is the server
hanging up. That works once, but a browser may send several requests one after another down the same
connection (called *keep-alive*: Edge's request asked for it with `Connection: keep-alive`), and then nobody hangs
up between them. A stated length lets both sides reuse the
connection.

Type any status code to see how a client that has never heard of it would still understand it:

::: widget status
{}
:::
:::

::: worked kind=status-pick title="Pick the status code"
**Question.** For each situation, give the right status code: (a) the menu was found and sent; (b) a visitor
asked for `/pizza`, which Lunchbox does not have; (c) Lunchbox crashed while reading the price list;
(d) Lunchbox is restarting and cannot answer anyone for a minute.

::: steps
First decide whose side the outcome is on: success (2xx), client's mistake (4xx), server's failure (5xx). | The class matters more than the exact number; get it first.
(a) Found and sent: success → **200 OK**. | The ordinary "it worked".
(b) Asked for something that does not exist: the client asked wrongly → 4xx → **404 Not Found**. | The server is fine; the request names nothing.
(c) The server broke while working: server's fault → 5xx → **500 Internal Server Error**. | The visitor's request was reasonable.
(d) The server cannot answer for now: the server's side → 5xx → **503 Service Unavailable**. | Not a crash (500) but a temporary state; clients may try again later.
**Final:** (a) 200, (b) 404, (c) 500, (d) 503. |
:::
:::

::: worked kind=content-length title="Count Content-Length (plain English text)"
**Question.** The body is `Hello from Lunchbox!`. What is its `Content-Length`?

::: steps
Write the body out and count every character, spaces and punctuation included: `Hello` (5) + space (1) + `from` (4) + space (1) + `Lunchbox!` (9). | The client reads exactly this many, so nothing may be skipped.
5 + 1 + 4 + 1 + 9 = {=5+1+4+1+9=}. | Add the pieces.
Check: `"Hello from Lunchbox!".length()` = {=len("Hello from Lunchbox!")=}. | Our real run printed `Content-Length: 20` too.
**Final:** `Content-Length: {=len("Hello from Lunchbox!")=}`. (For plain English letters, one character = one unit; section 1.4 shows when that stops being true.) |
:::
:::

::: turn
::: q type=choice kind=status-pick
q: A visitor asks Lunchbox for `/orders/9999`, but there is no order 9999. Lunchbox itself is working perfectly. Which status code fits best?
choice: 200 OK
choice: 404 Not Found
choice: 500 Internal Server Error
choice: 301 Moved Permanently
answer: 2
mistake: 3 => 500 says *the server* failed. Did Lunchbox fail, or did the visitor ask for something that is not there?
hint: First decide the class: success, the client asked wrongly, or the server failed?
hint: The server is fine and the thing asked for does not exist: that is a client-side 4xx.
solution: Lunchbox works; the request names something that does not exist. Client side → 4xx → **404 Not Found**.
:::

::: q type=number kind=content-length
q: A response body is exactly `Idli is ready` (plain English, no newline at the end). What is its `Content-Length`?
answer: =len("Idli is ready")
mistake: 11 => You skipped the spaces. Spaces are characters too.
mistake: 12 => Count again, one character at a time, spaces included.
hint: Count `Idli`, then the space, then `is`, then the space, then `ready`.
hint: 4 + 1 + 2 + 1 + 5.
solution: `Idli` (4) + space (1) + `is` (2) + space (1) + `ready` (5) = **{=len("Idli is ready")=}**.
:::

::: q type=choice
q: A client receives status code **429**, which it has never heard of. What should it assume?
choice: The request succeeded
choice: The client did something wrong (treat it like 400)
choice: The server failed (treat it like 500)
choice: Nothing: unknown codes must be ignored
answer: 2
hint: Which digit tells you the class?
hint: The first digit is 4. What does every 4xx mean?
solution: The first digit is 4, so it is a client error; an unknown 4xx is treated as **400 Bad Request**. (429 actually means "Too Many Requests": the client is sending too fast. Chapter 8 makes Lunchbox send it.)
:::
:::

::: change
**Wrong length.** What if `Content-Length` says less than the body really is? The client reads exactly that many
and stops, cutting the content short. What if it says more? The client waits for bytes that never come. The
next section causes the first one by accident, with real output.
:::

::: wrong
::: trap
**Using `println` for HTTP lines.** It works on Windows (`\r\n`) and quietly breaks the format on Linux and
macOS (`\n` only). Many clients forgive it; some do not. Always write `\r\n`.
:::

::: trap
**Forgetting the empty line.** Without it, the client takes your content for more headers. Every response has
the empty line, even when the body is empty.
:::

::: trap
**Exam trap: "404 is a server error".** No: 4xx means the *client's* request was at fault. 5xx are server
errors.
:::
:::

::: real
Ask a real website for its status line and headers only: `curl -I https://example.com/` (`-I` means "headers
only"). The [field study](#field) at the end of this chapter does it and reads every line.
:::

::: hood Why 200 and not 1?
Three digits leave room. Each class has a hundred numbers, so new codes could be added over thirty years without
changing what old clients do: they still read the first digit. The phrase after the number is free text; a
server could write `HTTP/1.1 200 Lunch is served` and every client would still see 200.
:::

::: keep
- A **response** is a status line (`HTTP/1.1 200 OK`), headers, an empty line, then the **body**.
- The **status code**'s first digit is its class: 2 success, 3 look elsewhere, 4 client's fault, 5 server's fault.
- `Content-Length` tells the client where the body ends; HTTP lines end with `\r\n`.

::: cards
What are the four parts of an HTTP response? || Status line, headers, empty line, body.
What do the classes 2xx, 3xx, 4xx, 5xx mean? || Success; look elsewhere (redirect); the client asked wrongly; the server failed.
How should a client treat an unknown status code like 429? || As the x00 of its class: 429 → like 400.
Why does a response carry `Content-Length`? || So the client knows where the body ends without the server having to hang up.
Why `\r\n` instead of `println`? || HTTP requires CR LF line endings; `println` uses the operating system's ending, which is only `\n` on Linux and macOS.
What is the reason phrase? || The words after the status code ("OK"); for humans only, programs ignore it.
:::
:::

## 1.4 Characters are not bytes
{id=bytes teaches=content-length,content-type,utf-8 needs=response,body,header time=35}

::: already
Know why `"₹".length()` is 1 but its `Content-Length` is 3? Then [skip to 1.5](#address).
:::

::: question
Lunchbox should send the real menu: `Idli ₹30` and `Dosa ₹40`, one per line. Change the body in piece 3 and
nothing else. Here is the real result:

::: run ch1-p4a show=steps
:::

The second price is gone and there is a `�` where `₹40` should be. The code says `body.length()`, and that was
right for `Hello from Lunchbox!`. What went wrong?
:::

::: breath
`Content-Length` counts **bytes** (the small numbers, 0 to 255, that really travel), not characters, and the
rupee sign `₹` takes **three bytes**. Count with `body.getBytes("UTF-8").length`, and say which *encoding* (the
rule for turning letters into bytes) you used, in a `Content-Type` header.
:::

::: build
A connection carries **bytes**: numbers from 0 to 255. Letters have to be turned into bytes to travel, and back
into letters at the other end. The rules for doing that are called an **encoding**; the one the web uses is
**UTF-8**.

In UTF-8, each English letter, digit or space is **one byte**. Other characters take **two, three or four
bytes**. Type anything below and see each character with its bytes:

::: widget bytes
{"text": "Idli ₹30\nDosa ₹40\n"}
:::

Now count our menu body the way the network sees it:

::: steps
`Idli ₹30\n` is 9 characters: I, d, l, i, space, ₹, 3, 0 and the newline `\n`. | Count characters first, as `length()` does.
In bytes: 8 of them are one byte each, `₹` is three: 8 + 3 = {=len("Idli ₹30\n".encode())=} bytes. | Only ₹ is not plain English.
`Dosa ₹40\n` is the same shape: another {=len("Dosa ₹40\n".encode())=} bytes. | Same letters-and-₹ pattern.
Characters: 9 + 9 = {=len("Idli ₹30\nDosa ₹40\n")=}. Bytes: {=len("Idli ₹30\nDosa ₹40\n".encode())=}. | `length()` gave {=len("Idli ₹30\nDosa ₹40\n")=}, so the header said 18.
curl read 18 bytes and stopped: {=len("Idli ₹30\n".encode())=} for line 1, then `Dosa ` ({=len("Dosa ".encode())=}), then **2 of ₹'s 3 bytes**. | 11 + 5 = 16, and 18 − 16 = 2.
Two bytes of a three-byte character is not a character, so curl printed `�`, the "broken character" sign. | The missing bytes (one of ₹ and all of `40\n`) never got read.
:::

The fix is two lines. Count bytes, not characters, and tell the client which encoding to use to turn them back
into letters:

::: piece Piece 4: count bytes and name the encoding
::: code code/ch1/p4/Server.java from=code/ch1/p4a/Server.java
:::
::: steps
`byte[] bytes = body.getBytes("UTF-8");` | Turn the text into the exact bytes that will travel, using UTF-8.
`"Content-Type: text/plain; charset=UTF-8\r\n"` | Tell the client: this is plain text, and its bytes are UTF-8.
`"Content-Length: " + bytes.length` | The length of what really travels: bytes.
`new PrintStream(..., true, "UTF-8")` | Make the `PrintStream` itself write UTF-8, so the bytes sent match the bytes counted (`true` means: send each `print` straight away).
:::
:::

::: run ch1-p4
:::

**{=len("Idli ₹30\nDosa ₹40\n")=} characters, {=len("Idli ₹30\nDosa ₹40\n".encode())=} bytes**, as the server
itself reports, and the whole menu arrives.
:::

::: names
::: define content-length
term: Content-Length
plain: A header stating how many **bytes** the body has, so the receiver knows where the body ends.
textbook: Content-Length is an HTTP header field that indicates the size of the message body in bytes (octets).
confused: It is not the number of characters, and not the number of lines. For plain English text the three can coincide, which is what hides the bug.
:::

::: define content-type
term: Content-Type
plain: A header saying what kind of content the body is (plain text, a web page, a picture) and, for text, which encoding its bytes use.
textbook: Content-Type is an HTTP header field that indicates the media type of the body, such as `text/plain` or `text/html`, with optional parameters such as `charset`.
read: The `type/subtype` value is called a **media type** (older name: MIME type).
confused: `Accept` (in a request) says what the client *can* take; `Content-Type` says what this body *is*.
:::

::: define utf-8
term: UTF-8
plain: The web's standard way of turning characters into bytes: 1 byte for English letters and digits, 2 to 4 bytes for everything else.
textbook: UTF-8 is a variable-length character encoding that represents each Unicode code point as a sequence of one to four bytes, and is identical to ASCII for the first 128 characters.
letters: **U**nicode **T**ransformation **F**ormat, **8**-bit units. *Unicode* is the world's numbered list of characters; UTF-8 is one way to write those numbers as bytes.
read: "you-tee-eff-eight".
confused: **Unicode** gives each character a number (₹ is number 8377); **UTF-8** decides how that number becomes bytes. *ASCII* is the old 128-character English table that UTF-8 keeps unchanged.
:::
:::

::: watch
::: frames
**Frame 1. Text.** Lunchbox wants to send 18 characters:<br>`I d l i ␣ ₹ 3 0 ↵ D o s a ␣ ₹ 4 0 ↵`
---
**Frame 2. Bytes.** UTF-8 turns each character into bytes. {= len("Idli ₹30\nDosa ₹40\n") - 2 =} characters
become 1 byte each; each of the two `₹` becomes three: `E2 82 B9` (three byte values written in base 16,
*hexadecimal*; you do not need to read them). Total: {=len("Idli ₹30\nDosa ₹40\n".encode())=} bytes.
---
**Frame 3. The wrong header.** Piece "4a" says `Content-Length: 18` (it counted characters).
---
**Frame 4. curl reads 18 bytes.** Line 1 uses 11. `Dosa ` uses 5 more (16). Two more bytes: `E2 82`, the
first two thirds of a `₹`. curl stops: it was promised 18.
---
**Frame 5. What is shown.** `E2 82` alone is not a character, so curl shows `�`. The last byte of `₹` and
`40↵` were sent but never read.
---
**Frame 6. The fix.** Count bytes: `Content-Length: {=len("Idli ₹30\nDosa ₹40\n".encode())=}`. curl reads
all {=len("Idli ₹30\nDosa ₹40\n".encode())=}, and `charset=UTF-8` tells it how to turn them back into letters.
:::
:::

::: why
**Why does ₹ take three bytes?** A byte has 8 bits, so 2⁸ = {=2**8=} values. The world has far more than 256
characters: Unicode numbers well over a hundred thousand. So most characters cannot fit in one byte, and UTF-8
spends more bytes on bigger numbers:

| Bytes | Bits left for the number | Largest number that fits | Covers |
|---|---|---|---|
| 1 | 7 | 2⁷ − 1 = {=2**7-1=} | English letters, digits, `\n`: the old ASCII table |
| 2 | 11 | 2¹¹ − 1 = {=2**11-1=} | accented Latin letters (é), Greek, Arabic, Hebrew |
| 3 | 16 | 2¹⁶ − 1 = {=2**16-1=} | Devanagari, Bengali, Tamil, Chinese, **₹** |
| 4 | 21 | 2²¹ − 1 = {=2**21-1=} | emoji and rarer scripts |

(Some bits in each byte are spent on marking "this is byte 2 of 3", which is why 3 bytes leave 16 bits, not 24.)
The rupee sign is Unicode number {=0x20B9=}. That is more than {=2**11-1=} and at most {=2**16-1=}, so it
needs **3 bytes**. You do not need to learn the table by heart: you can rebuild it from "each extra byte adds room for bigger
numbers".

**Why did UTF-8 win?** Every old English file was already valid UTF-8, byte for byte: the 1-byte row is the old
ASCII table. Nothing old broke, and every language fitted. That made it the web's default.

**Why say `charset=UTF-8` in `Content-Type`?** Bytes do not carry their encoding. `E2 82 B9` is `₹` in UTF-8
but `â‚¹` in the old Windows-1252 code. A receiver that guesses wrong shows garbage, so the sender says which
one it used.
:::

::: worked kind=utf8-bytes title="Bytes in a menu line"
**Question.** What is the `Content-Length` of the body `Vada ₹25` (no newline)?

::: steps
List the characters: V, a, d, a, space, ₹, 2, 5: {=len("Vada ₹25")=} characters. | Always list them; spaces are easy to miss.
Mark which are not plain English: only `₹`. | Plain letters, digits and spaces are 1 byte each in UTF-8.
Seven 1-byte characters: 7 × 1 = 7. | One byte each.
`₹` is Unicode number {=0x20B9=}, between {=2**11=} and {=2**16-1=}: 3 bytes. | From the table: the 3-byte row.
7 + 3 = {=len("Vada ₹25".encode())=}. | Add.
**Final:** `Content-Length: {=len("Vada ₹25".encode())=}`. |
:::
:::

::: worked kind=utf8-bytes title="A word in Hindi"
**Question.** The canteen adds `चाय` (chai, tea). How many bytes is `चाय` in UTF-8?

::: steps
On screen it looks like 2 letters, but Unicode stores `चाय` as 3 characters: च, ा (the vowel sign "aa") and य. | Count what is stored, not what it looks like. Indian scripts often join a vowel sign to a letter.
Devanagari is in the 3-byte row (its numbers are between {=0x900=} and {=0x97F=}). | From the table.
3 characters × 3 bytes = {=len("चाय".encode())=}. | All three are Devanagari.
**Final:** {=len("चाय".encode())=} bytes. (Java's `"चाय".length()` gives {=len("चाय")=}.) |
:::
:::

::: fast
**English letters, digits, spaces: 1 byte. ₹ and Indian scripts: 3 bytes each. Most emoji: 4.** It works because
of the table above. **When it fails:** accented Latin letters such as `é` are {=len("é".encode())=} bytes, and
one emoji can be several characters glued together: `👍🏽` (thumbs up, medium skin tone) is two characters and
{=len("👍🏽".encode())=} bytes. When in doubt, count with `getBytes("UTF-8").length` or the widget.
:::

::: turn
::: q type=number kind=utf8-bytes
q: A response body is exactly `Chai ₹10` (no newline). What is its `Content-Length` in UTF-8?
answer: =len("Chai ₹10".encode())
mistake: 8 => That is the number of characters. One of them takes more than one byte.
mistake: 9 => Which character is not plain English, and how many bytes does it take?
hint: List the characters and mark the one that is not plain English.
hint: Seven characters are 1 byte each; ₹ is 3 bytes.
solution: `C h a i ␣ ₹ 1 0` is 8 characters: 7 plain ones (7 bytes) and ₹ (3 bytes). 7 + 3 = **{=len("Chai ₹10".encode())=}**.
:::

::: q type=number kind=utf8-bytes
q: How many bytes does the Hindi word `समोसा` (samosa) take in UTF-8? It is stored as 5 Unicode characters: स, म, ो, स, ा.
answer: =len("समोसा".encode())
mistake: 5 => That is the number of characters. Devanagari characters are not 1 byte each.
mistake: 10 => Devanagari is in the 3-byte row, not the 2-byte row.
hint: Which row of the table is Devanagari in?
hint: 5 characters, each in the 3-byte row.
solution: All five are Devanagari, which is in the 3-byte row: 5 × 3 = **{=len("समोसा".encode())=}** bytes.
:::

::: q type=choice
q: A server sends the bytes `E2 82 B9` but no `charset`. The browser guesses an old Windows encoding and shows `â‚¹`. Which header line should the server have sent?
choice: Content-Length: 3
choice: Content-Type: text/plain; charset=UTF-8
choice: Accept: text/plain
choice: Host: localhost:8080
answer: 2
hint: Which header says how to turn bytes back into letters?
hint: `Accept` is sent by clients. The server describes its own body with…?
solution: **`Content-Type: text/plain; charset=UTF-8`**. The bytes were right; the receiver needed to be told which encoding they are in.
:::
:::

::: change
**Switch the bug on and off.** In the widget above, choose "count characters (the bug)" and type your own text.
It shows exactly what curl would print: cut short, with `�` where a character was split. Any text that is pure
English never shows the bug, which is why it survived in piece 3.
:::

::: wrong
::: trap
**`body.length()` for `Content-Length`.** Correct only for plain English. The symptom is a reply cut short,
often ending in `�`.
:::

::: trap
**Mojibake: `â‚¹` instead of `₹`.** The bytes are right but read with the wrong encoding. Fix the
`charset` in `Content-Type`. (Computed here: the bytes of `₹` read as Windows-1252 give
`{="₹".encode("utf-8").decode("cp1252")=}`.)
:::

::: trap
**`new PrintStream(out)` without `"UTF-8"`.** Since Java 18 the default is UTF-8 anyway, but older Java on
Windows used the old Windows code. Saying `"UTF-8"` everywhere makes the code correct on every version.
:::
:::

::: real
Type your own name in your own language into the bytes widget. Then run piece 4 and open
`http://localhost:8080/` in a browser: the browser obeys `charset=UTF-8` and shows `₹` correctly. Remove
`charset=UTF-8` from the code, run it again, and see what your browser guesses.
:::

::: hood What `length()` really counts
Java strings store text in **UTF-16**, 16-bit units. `length()` counts those units, not characters. Every
character up to number {=2**16-1=} is one unit, so `"₹".length()` is 1. Characters above that, like most emoji,
take **two** units: `"👍".length()` is {=len("👍".encode("utf-16-le"))//2=}, though it is one character. To count real
characters use `s.codePointCount(0, s.length())`. And Java (since version 9) quietly stores strings that are
pure Latin text in one byte per character to save memory; `length()` hides that, as it should.
:::

::: keep
- The network carries **bytes**; **UTF-8** turns characters into 1 to 4 bytes (English 1, ₹ and Indian scripts 3, emoji 4).
- **`Content-Length`** is the body's size in **bytes**: `body.getBytes("UTF-8").length`.
- **`Content-Type: text/plain; charset=UTF-8`** says what the body is and how to turn its bytes back into letters.

::: cards
What does `Content-Length` count? || Bytes of the body, not characters.
How many bytes is ₹ in UTF-8, and why? || 3: its Unicode number (8377) is above 2047 and at most 65535, the 3-byte range.
How do you get the right `Content-Length` in Java? || `body.getBytes("UTF-8").length`
What does `charset=UTF-8` in `Content-Type` tell the receiver? || Which encoding to use to turn the body's bytes back into characters.
Symptom of counting characters instead of bytes? || The body is cut short, often ending in `�`.
Symptom of the wrong charset? || Garbage like `â‚¹` instead of `₹` (mojibake).
:::
:::

## 1.5 Addresses: URL, path and localhost
{id=address teaches=url,path,localhost needs=request-line,response,content-length time=30}

::: already
Can you split `http://localhost:8080/menu?veg=yes` into its parts and say which ones travel inside the
request? Then [skip to 1.6](#routing).
:::

::: question
Every piece so far served one visitor and then ended. A canteen open for one customer is not a canteen. And
every visitor so far got the same reply, whatever they typed after `localhost:8080`. How does Lunchbox keep
serving, and how does it see *what* each visitor typed?
:::

::: breath
Wrap the work in `while (true)`, so after each visitor Lunchbox goes back to `accept()`. The thing a visitor
typed after the port arrives as the **path** in the request line, so split that line at its spaces and read the
middle part.
:::

::: build
::: piece Piece 5: serve forever, and read the path
::: try
goal: Put `accept()` and everything after it inside `while (true)`. Read only the **first** line, split it at spaces, and reply `You asked for /something` with whatever the middle part was. Move the four-part reply into a method `send(visitor, status, body)` so it is written once.
expect: $ curl http://localhost:8080/canteen/today
You asked for /canteen/today
hint: `String[] parts = requestLine.split(" ");` gives an array: `parts[0]` is the method and `parts[1]` the path.
hint: You still need to read past the headers. `while (in.hasNextLine() && !in.nextLine().isEmpty()) { }` reads lines until the empty one and throws them away.
hint: The `send` method takes the `Socket`, a status such as `"200 OK"` and the body, and contains piece 4's printing lines.
:::

::: code code/ch1/p5/Server.java from=code/ch1/p4/Server.java
:::

::: steps
`while (true) { Socket visitor = door.accept(); … }` | After each visitor, go back to waiting. The program now only ends when you press Ctrl+C.
`String requestLine = in.nextLine();` | The first line is the request line (1.2).
`while (in.hasNextLine() && !in.nextLine().isEmpty()) { }` | Read the next line and throw it away, until the empty line. The reading happens *inside the condition* (`in.nextLine()`), so the loop body is empty. We must still read the headers, or they would sit unread.
`String[] parts = requestLine.split(" ");` | `split(" ")` cuts a string at every space and returns the pieces as an array.
`String path = parts[1];` | Method, path, version: the path is the middle piece.
`static void send(Socket visitor, String status, String body)` | The reply-writing code from piece 4, once, as a method. Every reply now goes through it.
:::
:::

::: run ch1-p5
:::

Three visitors, one program that never ended. Terminal 1 shows each request line's method and path as it
arrived. Notice the third: the `?veg=yes` part arrived **inside the path**. (`?veg=yes` is an extra note after
the path, called the *query*; chapter 4 uses it. For now it is simply part of the path.) Everything after the port, up to the
end, travels in the request line.

Now look at a web address as the four-part story of this chapter:

::: svg caption="One URL, taken apart. The scheme and the host and port are used to connect; the path (with anything after a ?) travels in the request line."
<svg viewBox="0 0 360 150" role="img" aria-label="http colon slash slash localhost colon 8080 slash menu question mark veg equals yes, split into scheme, host, port, path, query">
<g font-size="13" class="mono">
<rect x="4" y="12" width="44" height="30" rx="4" fill="#ced4da" stroke="#141414" stroke-width="2"/><text x="26" y="32" text-anchor="middle" style="fill:#141414">http</text>
<text x="56" y="32" text-anchor="middle" class="ink">://</text>
<rect x="68" y="12" width="78" height="30" rx="4" fill="#74c0fc" stroke="#141414" stroke-width="2"/><text x="107" y="32" text-anchor="middle" style="fill:#141414">localhost</text>
<text x="152" y="32" text-anchor="middle" class="ink">:</text>
<rect x="158" y="12" width="44" height="30" rx="4" fill="#b197fc" stroke="#141414" stroke-width="2"/><text x="180" y="32" text-anchor="middle" style="fill:#141414">8080</text>
<rect x="208" y="12" width="50" height="30" rx="4" fill="#ffbe0b" stroke="#141414" stroke-width="2"/><text x="233" y="32" text-anchor="middle" style="fill:#141414">/menu</text>
<rect x="262" y="12" width="92" height="30" rx="4" fill="#ffe066" stroke="#141414" stroke-width="2" stroke-dasharray="4 3"/><text x="308" y="32" text-anchor="middle" style="fill:#141414">?veg=yes</text>
</g>
<g font-size="11.5">
<text x="26" y="60" text-anchor="middle" class="ink">scheme</text>
<text x="107" y="60" text-anchor="middle" class="ink">host</text>
<text x="180" y="60" text-anchor="middle" class="ink">port</text>
<text x="233" y="60" text-anchor="middle" class="ink">path</text>
<text x="308" y="60" text-anchor="middle" class="ink">query (ch. 4)</text>
<path d="M10 74 H200 V84" fill="none" class="stroke" stroke-width="2.5"/>
<text x="10" y="100" class="ink">used to connect: which computer, which port</text>
<path d="M210 74 H352 V84" fill="none" class="stroke" stroke-width="2.5" stroke-dasharray="5 4"/>
<text x="352" y="118" text-anchor="end" class="ink mono" font-size="12">GET /menu?veg=yes HTTP/1.1</text>
<text x="352" y="138" text-anchor="end" class="ink">…travels in the request line</text>
</g>
</svg>
:::
:::

::: names
::: define url
term: URL
plain: A full web address: how to talk (`http`), to which computer and port (`localhost:8080`), and which thing on it (`/menu`).
textbook: A URL (Uniform Resource Locator) is a string that identifies a resource and gives the means of locating it: a scheme, an authority (host and optional port), a path, and optionally a query and a fragment.
letters: **U**niform **R**esource **L**ocator. *Resource*: any thing a server can give you. *Locator*: it says where to find it.
read: "you-are-ell", letter by letter.
confused: A **URI** is the wider family of identifiers; every URL is a URI. The **path** is only one part of a URL.
:::

::: define path
term: Path
plain: The part of a URL after the host and port, starting with `/`, saying which thing on the server you want.
textbook: The path is the hierarchical component of a URL, following the authority, that identifies a resource within the scope of the host.
confused: It looks like a folder path on a disk, and early web servers did map it to folders; but a server like Lunchbox can give any path any meaning it likes.
:::

::: define localhost
term: localhost
plain: The name that always means "this same computer". `localhost:8080` means "port 8080 on the machine I am typing on".
textbook: localhost is the standard host name for the loopback interface, which routes network traffic back to the originating computer without it leaving the machine.
read: "local host". Its number address is `127.0.0.1` (IPv4) or `::1` (IPv6).
confused: `localhost` on your phone means your *phone*, not your laptop. To reach Lunchbox from a phone you need the laptop's address on the network (chapter 11).
:::
:::

::: watch
::: seq title="Three visitors, one loop"
lanes: curl | Lunchbox
@ Lunchbox: accept() … waiting // The loop starts: waiting for visitor 1.
curl -> Lunchbox: GET /menu HTTP/1.1 … // Visitor 1. Lunchbox reads the request line and skips the headers.
Lunchbox -> curl: 200 · You asked for /menu // `split(" ")` gave `parts[1]` = `/menu`. `send` writes all four parts.
@ Lunchbox: back to accept() // `while (true)`: straight back to waiting. Piece 1 would have ended here.
curl -> Lunchbox: GET /canteen/today HTTP/1.1 … // Visitor 2, a different path.
Lunchbox -> curl: 200 · You asked for /canteen/today // Same code, different `path`.
curl -> Lunchbox: GET /menu?veg=yes HTTP/1.1 … // Visitor 3. The `?veg=yes` part rides inside the path.
Lunchbox -> curl: 200 · You asked for /menu?veg=yes // Our server does not split off the query yet: chapter 4.
:::
:::

::: why
**Why is the URL split, with only the path sent?** The client has already *used* the scheme, host and port: to
choose how to talk and where to connect. Sending them again in the request line would repeat what the connection
already says. Only `Host` is repeated, because one computer can host many sites (1.2).

**Why must Lunchbox read the headers it does not use?** They are already on their way. If Lunchbox replied
without reading them, they would sit unread on the connection; with longer requests and connections that are
reused, the next "request line" Lunchbox read would be a leftover header. Always read a request to its end.

**How does a name like `lunchbox.school.example` reach a computer?** It is looked up, like a name in a phone
book, to get the computer's number, its *IP address* (chapter 11 shows the look-up). Then the connection is made
to that number and the port.

**Why `localhost` at all?** So you can test a server without a network, a cable or even Wi-Fi: traffic to
`localhost` never leaves your computer. Every developer's first server lives there.
:::

::: worked kind=split-url title="Take a URL apart"
**Question.** For the URL `http://lunchbox.school.example:8080/orders/42`, give the scheme, host, port and
path, and write the request line a client would send.

::: steps
Scheme: everything before `://` → `http`. | It says which protocol to speak.
Host: from after `://` up to the `:` or the next `/` → `lunchbox.school.example`. | It says which computer.
Port: after the `:` → `8080`. (If no port is written, `http` means 80.) | Which program on that computer.
Path: from the first `/` after the host → `/orders/42`. | Which thing on the server.
Request line: method, path, version → `GET /orders/42 HTTP/1.1`. | Only the path goes in the request line…
…and the host goes in a header: `Host: lunchbox.school.example:8080`. | So the server knows which site was meant.
**Final:** scheme `http`, host `lunchbox.school.example`, port `8080`, path `/orders/42`; request line `GET /orders/42 HTTP/1.1`. |
:::
:::

::: turn
::: q type=text kind=split-url
q: A browser opens `http://localhost:8080/menu/veg`. Write the **request line** it sends (method `GET`, version `HTTP/1.1`).
answer: GET /menu/veg HTTP/1.1
mistake: GET http://localhost:8080/menu/veg HTTP/1.1 => Only the path goes in the request line; the host and port were used to connect.
mistake: GET localhost:8080/menu/veg HTTP/1.1 => The host and port are not part of the path.
mistake: /menu/veg => That is just the path. A request line has three parts.
hint: A request line is `method path version`.
hint: The path is everything from the first `/` after the port.
solution: Method `GET`, path `/menu/veg`, version `HTTP/1.1`: **`GET /menu/veg HTTP/1.1`**.
:::

::: q type=number kind=split-url
q: The URL `http://example.com/menu` has no port written. Which port does the browser connect to?
answer: 80
mistake: 8080 => 8080 is the developers' habit, not the web's default.
mistake: 443 => 443 is the default for `https`. This URL is `http`.
hint: Each scheme has a default port that is used when none is written.
hint: Section 1.1 named the web's standard port.
solution: With no port written, `http` uses its default: **80**.
:::

::: q type=choice
q: Your laptop runs Lunchbox at port 8080. On your **phone**, connected to the same Wi-Fi, you open `http://localhost:8080/menu`. What happens?
choice: The phone shows Lunchbox's menu
choice: The phone tries port 8080 on the phone itself, and finds nothing there
choice: The laptop's screen shows the menu
answer: 2
hint: What does `localhost` mean, and on whose device was it typed?
hint: `localhost` is always "this same computer".
solution: `localhost` always means the device you typed it on: **the phone tries its own port 8080** and nobody is waiting there. To reach the laptop, use the laptop's network address (chapter 11).
:::
:::

::: change
**Remove the header-skipping loop** in piece 5 and use curl: it still works, because our server closes the
connection after each reply and the unread headers vanish with it. Now imagine the connection kept open for a
second request, as browsers ask for with `keep-alive`: the second "request line" read would be `Host: …`. That
is why the loop stays, even though removing it seems harmless.
:::

::: wrong
::: trap
**`ArrayIndexOutOfBoundsException: Index 1`** on `parts[1]`. The request line had no space: something that is
not HTTP connected to your port (or an empty line arrived first). Real servers check before they index;
chapter 2's Spring does it for you.
:::

::: trap
**Testing from a phone with `localhost`.** It means the phone. Use the laptop's address, and know that firewalls
often block it (chapter 11).
:::
:::

::: real
With piece 5 running, try paths in your browser: `/`, `/menu`, `/anything/you/like?x=1`. Your browser also asks
for `/favicon.ico` by itself (the little tab icon) — watch terminal 1 for it. (Captured for real in
section 1.6.)
:::

::: hood The `while (true)` server serves one visitor at a time
Piece 5 handles visitors **one after another**. While it is busy writing a reply, visitor 2 waits in the
operating system's queue (1.1). For a canteen it is fine; for 600 phones at the bell it is not. Real servers
hand each connection to a separate *thread* so many are served at once. Spring Boot's server does exactly that
(chapter 2), and chapter 13 measures how many it can take.
:::

::: keep
- A **URL** is scheme + host + port + **path** (+ query). Scheme, host and port are used to connect; the path travels in the request line.
- `while (true)` around `accept()` keeps a server serving; `split(" ")[1]` is the path.
- **localhost** means "this computer"; it never leaves the machine.

::: cards
Which parts of a URL travel in the request line? || The path (and the query after `?`). Scheme, host and port are used to connect.
What does `localhost` mean? || This same computer (loopback address 127.0.0.1 or ::1).
Default ports for `http` and `https`? || 80 and 443.
What does `"GET /menu HTTP/1.1".split(" ")[1]` give? || `/menu`, the path.
Why must a server read the headers even if it ignores them? || Unread headers stay on the connection and would be misread as the next request.
:::
:::

## 1.6 Methods and routes
{id=routing teaches=http-method,route needs=path,status-code,url time=35}

::: already
Know what GET and POST are for, and how a server picks the code that answers a path? Then
[skip to the lab](#lab).
:::

::: question
Lunchbox should give the menu at `/menu`, a welcome at `/`, and say "nothing here" for anything else. And no
visitor should be able to *change* the menu yet. How does the server choose the right answer for each request?
:::

::: breath
Look at the method and the path, and pick which block of Java answers, with an `if`–`else` chain: each pair of
"method + path" and its code is a **route**. Anything that matches no route gets a 404.
:::

::: build
::: piece Piece 6: one answer per route
::: try
goal: Using `method` and `path` from piece 5: answer `GET /` with a welcome, `GET /menu` with the menu, any other path with `404 Not Found`, and any method other than GET with `405 Method Not Allowed`.
expect: $ curl -i http://localhost:8080/pizza
HTTP/1.1 404 Not Found
…
Nothing at /pizza
hint: Compare strings with `.equals(...)`, never `==`.
hint: Check the method first: `if (!method.equals("GET")) { send(visitor, "405 Method Not Allowed", …); }`
hint: Then `else if (path.equals("/"))`, `else if (path.equals("/menu"))`, and a final `else` for 404.
:::

::: code code/ch1/p6/Server.java from=code/ch1/p5/Server.java
:::

::: steps
`static String MENU = "Idli ₹30\nDosa ₹40\nVada ₹25\n";` | The menu lives in one place; every route that needs it uses this.
`if (!method.equals("GET"))` | Only reading is allowed for now. Anything else gets 405, before we even look at the path.
`else if (path.equals("/"))` | Route 1: `GET /` → welcome.
`else if (path.equals("/menu"))` | Route 2: `GET /menu` → the menu.
`else { send(visitor, "404 Not Found", …) }` | No route matched: the visitor asked for something that does not exist.
:::
:::

::: run ch1-p6
:::

Three requests, three different status codes, all from the same `if`–`else` chain. `-X POST` asked curl to
use the method **POST** ("here is something for you to take") instead of GET, and Lunchbox refused with 405.
(Piece 6 simplifies: it checks the method first, so even `POST /pizza` gets 405, though `/pizza` does not exist.
A careful server, like Spring in chapter 2, answers 404 for a path that exists for no method at all.)

And a real browser, which asks for something we never mentioned:

::: run ch1-p6-browser show=server
:::

The browser asked for `/menu` and then, by itself, for `/favicon.ico`: the little icon for its tab. Lunchbox
answered 404, and the browser shows a blank icon. Every web server meets this request on day one.
:::

::: names
::: define http-method
term: HTTP method
plain: The first word of the request line: what the client wants done. `GET` means "give me"; `POST` means "take this".
textbook: The request method is the token at the start of the request line that indicates the purpose of the request and what the client expects as a result, such as GET, POST, PUT or DELETE.
read: Also called the "verb". Written in capitals.
confused: Not a Java method. An HTTP method is a word in a message; a Java method is code in a class. Chapter 2 connects the two.
:::

::: define route
term: Route
plain: One rule a server follows: "for this method and this path, run this code".
textbook: A route is a mapping from a request's method and path to the handler code that produces the response.
read: Choosing the route for a request is called **routing**.
confused: Network "routing" (how data finds its way across the internet) is an unrelated meaning of the same word.
:::
:::

::: watch
::: seq title="Routing three requests"
lanes: curl | Lunchbox
curl -> Lunchbox: GET /menu HTTP/1.1 // Method GET, path /menu.
@ Lunchbox: GET? yes. "/"? no. "/menu"? yes // The chain is tried top to bottom; the first match wins.
Lunchbox -> curl: 200 OK + menu // Route 2.
curl -> Lunchbox: GET /pizza HTTP/1.1 // A path we never planned for.
@ Lunchbox: GET? yes. "/"? no. "/menu"? no → else // Nothing matched.
Lunchbox -> curl: 404 Not Found // The final `else`.
curl -> Lunchbox: POST /menu HTTP/1.1 // A different method, at a real path.
@ Lunchbox: GET? no → 405 // The method check comes first, so the path is never even looked at.
Lunchbox -> curl: 405 Method Not Allowed // "This exists, but not for that method."
:::
:::

::: why
**Why separate methods at all, when the path already says what?** Because the same thing can be read or
changed. `GET /menu` reads the menu; later, `POST /orders` *adds* an order. Methods also make promises that
other programs rely on: a **GET must not change anything**, so browsers may repeat it freely (as Edge did in 1.2)
and caches may store its answer. A POST may change things, so a browser asks "resend the form?" before repeating
one.

**Why check the method first?** So that unsafe requests are refused before any work is done. And it gives the
precise answer: 405 means "the path exists, not for that method", which helps the client more than a 404.

**Why does the chain end with `else` → 404?** Because the list of things that exist is short and the list of
things that do not is endless. Name what exists; everything else falls through to "not found".

Type a request line and watch piece 6's chain choose a route (the widget runs the same checks in the same order):

::: widget router
{}
:::
:::

::: worked kind=route-trace title="Trace a request through the routes"
**Question.** Piece 6 receives the request line `DELETE /menu HTTP/1.1`. Which status code does it send, and
which line of the chain decides it?

::: steps
Split the request line: method `DELETE`, path `/menu`. | Routing needs both.
First test: `!method.equals("GET")` → `DELETE` is not `GET`, so the test is true. | The chain is tried top to bottom.
So the first branch runs: `send(visitor, "405 Method Not Allowed", …)`. | The first true test wins; later tests are never tried.
The path `/menu` is never checked. | It does not matter that `/menu` exists.
**Final:** `405 Method Not Allowed`, decided by the method check (the first `if`). |
:::
:::

::: turn
::: q type=number kind=route-trace
q: Piece 6 checks, in order: method is not GET → 405; path is `/` → 200; path is `/menu` → 200; otherwise → 404. It receives `GET /Menu HTTP/1.1` (capital M). Which status code does it send?
answer: 404
mistake: 200 => `"/Menu".equals("/menu")` is false: Java compares strings exactly, capitals included.
mistake: 405 => The method is GET, so the first test is false.
hint: Go down the chain one test at a time. Is the method GET?
hint: Does `"/Menu"` equal `"/menu"` in Java?
solution: The method is GET, so skip 405. `/Menu` is not `/`, and not `/menu` (capital M; `equals` is exact). Nothing matched: **404**.
:::

::: q type=choice kind=route-trace
q: Piece 6 receives `POST /pizza HTTP/1.1`. Which status code does it send?
choice: 200 OK
choice: 404 Not Found
choice: 405 Method Not Allowed
answer: 3
mistake: 2 => `/pizza` does not exist, true, but is the path ever checked? Look at the order.
hint: Which test comes first in the chain?
hint: Is the method GET?
solution: The first test is the method: POST is not GET, so **405**. The path is never checked.
:::

::: q type=explain
q: Why may a browser repeat a GET request freely, but should ask before repeating a POST?
keys: GET must not change anything => (GET|get).{0,40}(not|never|doesn't|does not|shouldn't).{0,20}(change|modify|alter)|(safe|read|only reads|reading) | POST can change things => (POST|post).{0,40}(change|modif|add|create|send|order|twice|again|duplicate) | so repeating a POST could do it twice => (twice|two|again|duplicate|double|repeat)
hint: What does each method promise about the server's data?
hint: What would happen if "place an order" ran twice?
solution: A GET only reads and must not change anything on the server, so repeating it is harmless. A POST may change things (for example, place an order), so repeating it could do it twice: two orders, two payments. Hence the browser asks first.
:::
:::

::: change
**Swap two branches.** Move the `else if (path.equals("/menu"))` test *above* the method check. Now
`POST /menu` gets the menu with 200, and a visitor could believe their POST worked. The order of the chain is
part of its meaning; chapter 2's Spring builds this chain for you and gets the order right.
:::

::: wrong
::: trap
**`path == "/menu"`.** `==` asks "is this the same object?", not "same letters?". Strings read from a network
are new objects, so `==` is false even when the letters match. Use `.equals`.
:::

::: trap
**A forgotten `else`.** Without the final `else`, an unknown path gets **no reply at all**: the connection just
closes. curl shows *Empty reply from server* (1.1's error, back again).
:::

::: trap
**Exam trap: "GET is for getting, POST is for sending".** Both send a request and get a response. The difference
is the promise: GET reads without changing anything; POST asks the server to take something and act on it.
:::
:::

::: real
Run piece 6 and try in a browser: `/`, `/menu`, `/MENU`, `/menu/`. Then with curl: `curl -i -X POST
http://localhost:8080/` and `curl -i -X DELETE http://localhost:8080/menu`. Predict each status code before
you press Enter.
:::

::: hood GET versus POST: the promise, in the standard
The HTTP rules call GET (and HEAD, OPTIONS) **safe**: the client is not asking for any change. They also call
GET, PUT and DELETE **idempotent**: doing it twice has the same effect as doing it once. POST is neither. These
two properties are what let browsers retry, caches store, and proxies repeat requests without asking you. An
API that changes data on a GET breaks those promises, and real outages have come from it: a "delete" link
crawled by a search engine, which follows every link with GET. Chapter 5 designs Lunchbox's API around these
promises.
:::

::: keep
- The **HTTP method** says what to do (GET reads, POST sends something to act on); the path says to what.
- A **route** maps method + path to code. Check the method first; end with `else` → 404.
- GET must not change anything, so it can be repeated; POST can, so it must not be repeated blindly.

::: cards
What does a route map? || A method and a path to the code that answers.
GET vs POST: the real difference? || GET promises not to change anything (safe to repeat); POST may change things.
When do you send 405 rather than 404? || The path exists but not for that method.
Why `.equals` and not `==` for paths? || `==` compares objects; strings from the network are new objects, so it fails even when the letters match.
What does a browser ask for by itself on its first visit? || `/favicon.ico`, the tab icon.
:::
:::

## Lab: break it and fix it — the busy port
{id=lab kind=end}

::: lab Port 8080 is already taken
**Goal.** Cause the most common error a new server meets, read it, fix it, and prove the fix with a check.

**Safety.** Everything happens on your own computer, with your own programs. The way back is Ctrl+C in every
terminal.

**1. Break it.** Start piece 6 in terminal 1. In terminal 2, *also* start piece 6 (or any server on 8080).
Here is the real result: terminal 1 keeps running, terminal 2's server crashes at once. Then the check program
`CheckPort.java` confirms the port is taken.

::: run ch1-lab-busy
:::

**2. Read the symptom.** Read a Java error from the top: the first line is the *what*:
`java.net.BindException: Address already in use: bind` — "could not bind (attach) to the address: in use".
The `at …` lines are the *where*, deepest first; the one in *your* file is the one to look at:
`at Server.main(Server.java:10)` is the line `new ServerSocket(8080)`. (On Linux and macOS the message is
`Address already in use` without `: bind`.)

**3. Find who holds the port.** Windows: `netstat -ano | findstr :8080` shows the process number (PID) in
the last column; Linux and macOS: `lsof -i :8080` or `ss -ltnp | grep 8080` (not run here). Usually it is your
own server in another window.

**4. Fix it.** Either stop the old server (Ctrl+C in its terminal; or end that PID), or start yours on another
port by changing `8080` in the code.

**5. Prove it.** Run the check again. It must print PASS before you restart Lunchbox:

::: code code/ch1/lab/CheckPort.java
:::

::: run ch1-lab-free
:::

**What you learned:** only one program can wait at a port; the error names the line that asked for it; and a
small program that checks the fix is better than "it seems to work now".
:::

## Field study: what real servers send
{id=field kind=end}

::: field Read the headers of two real websites
You built a server that sends three headers. What do big ones send? `curl -I` asks for the status line and
headers only. These are real replies, captured on the date shown.

::: run ch1-field-example
:::

Read it as the four-part letter. Status line: `200 OK`. Then headers you know: `Content-Type` with
`charset=utf-8`. And clues about what is *behind* the site:

- `Server: cloudflare`, `cf-cache-status: HIT`, `Age: 11`: the reply did not come from example.com's own
  computer but from **Cloudflare**, a company whose servers sit in front of many websites. `HIT` means it had a
  stored copy; `Age` says the copy was that many seconds old.
- `CF-RAY: …-FRA`: an identifier for this one request; the last three letters name the Cloudflare location that
  answered (FRA is the airport code for Frankfurt).
- `alt-svc: h3=":443"`: "next time you can talk to me with HTTP/3".

::: run ch1-field-wiki
:::

Wikipedia: `x-cache: cp5019 miss, cp5019 miss` and `age: 2` suggest a layer of **caching servers** (names
starting `cp`) in front of the machines that build pages (`server: mw-web…`). Here the copy was not in the
cache (`miss`), so the page was built fresh. Wikimedia publishes how this works on its technical wiki
(wikitech.wikimedia.org, "Caching overview"; link not checked at writing time).

**The system you can't build yet.** Neither reply came straight from "the" server. A request to a big site
passes through layers: a cache close to you, then maybe more caches, then the program that builds the page.
Lunchbox has one layer.

**How would you build this?** Questions to think about, not to answer today:

1. Why would a site put copies of its pages on servers in many cities? (Think: where are the readers?)
2. `Age: 11` means the copy is 11 seconds old. When is an old copy harmless, and when is it a problem? (A
   menu? A list of orders?)
3. What header would *you* add to Lunchbox's menu reply so a cache knows how long it may keep a copy? (Chapter
   5 answers it with `Cache-Control`.)

**Try it on any site you use:** `curl -I https://<a site you use>` and find the status line, `Content-Type`,
and any header that hints at a cache.
:::

## Your piece of Lunchbox
{id=project kind=end}

::: project Lunchbox 0.1: the menu server
**What you have now:** piece 6, a server in plain Java that serves forever, answers `GET /` and `GET /menu`,
counts bytes correctly, names its encoding, and refuses unknown paths (404) and other methods (405).

**Finish it** (on your own; each step uses only this chapter):

1. Add a route `GET /hours` that answers `Open 12:40 to 13:00` (the break).
2. Add `Vada ₹25` style lines for three more dishes your canteen sells, in your own language if you like, and
   check with `curl -i` that `Content-Length` matches the bytes.
3. Make unknown paths answer with a helpful body: `Nothing at /pizza. Try /menu or /hours.`
4. Print one line per request in terminal 1 with the status code you sent: `GET /pizza -> 404`.

**Done when:** `curl -i` on each route shows the right status code, and the browser shows `₹` correctly.

**What is still wrong with it** (the next chapters fix these): one visitor at a time; every route is a hand-made
`if`; the menu is typed into the code; a badly formed request crashes it; no way to place an order.
:::

## The whole picture
{id=whole kind=end}

::: whole
Lunchbox began with a queue that arithmetic could not fix: six hundred orders of thirty seconds each need five
hours, and the break lasts twenty minutes. Taking orders before the bell needs one program that can receive
messages from many devices. Such a program is a **server**: it asks the operating system for a **port**, a
16-bit number from 0 to 65535 that identifies which program receives an incoming connection, and waits. A
**client** is the program that opens the connection; the roles belong to one conversation, so the same program
can be a server to phones and a client to a database.

A connection alone carries nothing, so both sides follow **HTTP**, the HyperText Transfer Protocol, in which every
message is plain lines of text in four parts. A request begins with a **request line** of three parts, method,
path and version, as in `GET /menu HTTP/1.1`. Each following **header** is a `Name: value` line, such as `Host`,
which names the site because one computer may host many. Because the number of headers varies and a header is
never empty, an empty line marks their end.

The server replies with a **response** of the same shape. Its status line carries a three-digit **status
code** whose first digit gives its class: 2xx success, 3xx redirection, 4xx client error, 5xx server error, so
that even an unknown code can be understood. After the headers and the empty line comes the **body**, the
content itself.

The receiver must know where the body ends, which is the job of **Content-Length**, the body's size in bytes.
Bytes and characters differ: **UTF-8**, the web's standard encoding, uses one byte for each ASCII character and
two to four for others, three for the rupee sign. Counting characters cuts short any body containing such
characters, and a **Content-Type** header such as `text/plain; charset=UTF-8` tells the receiver which encoding
to decode.

A web address is a **URL**: scheme, host and port select where to connect, and only the **path** travels in the
request line; **localhost** names the same computer. A server that loops back to `accept()` can serve visitors
in turn, and by reading the **HTTP method** as well as the path it can follow **routes**, rules that map each
method and path to the code that answers, refusing other methods with 405 and unknown paths with 404. GET
promises to change nothing, which allows it to be repeated; POST does not.

The result is Lunchbox 0.1: a Java server, built on `ServerSocket`, that serves the canteen's menu correctly to a
browser or to `curl`.
:::

## Reference
{id=reference kind=end}

::: reference Everything from this chapter, for looking up
**Java used**

| Code | Does |
|---|---|
| `new ServerSocket(8080)` | Takes port 8080; throws `BindException` if it is taken |
| `door.accept()` | Waits for a client; returns a `Socket` for that connection |
| `new Scanner(visitor.getInputStream())` | Reads the visitor's lines |
| `new PrintStream(visitor.getOutputStream(), true, "UTF-8")` | Writes to the visitor in UTF-8 |
| `s.getBytes("UTF-8").length` | Size of `s` in bytes: the right `Content-Length` |
| `s.split(" ")` | Cuts `s` at spaces into a `String[]` |
| `s.equals(t)` | Same letters (never use `==` for this) |

**HTTP message layout** (every line ends `\r\n`)

| Part | Request | Response |
|---|---|---|
| First line | `GET /menu HTTP/1.1` | `HTTP/1.1 200 OK` |
| Headers | `Host: localhost:8080` | `Content-Type: text/plain; charset=UTF-8`, `Content-Length: 33` |
| Empty line | yes | yes |
| Body | usually none for GET | the content |

**Status codes met**: 200 OK · 404 Not Found · 405 Method Not Allowed · 500 Internal Server Error ·
(seen in passing: 101, 301, 400, 429). Classes: 1xx info, 2xx success, 3xx redirect, 4xx client error,
5xx server error.

**curl flags met**: `-i` show the status line and headers too · `-I` headers only · `-X POST` use another
method · `-s` no progress bar · `-S` but still show errors.

**Errors met**: `Empty reply from server` (connected, no answer) · `Could not connect` (nobody at the port) ·
`BindException: Address already in use` (port taken) · `ArrayIndexOutOfBoundsException` on `parts[1]`
(not an HTTP request line) · `�` in the body (Content-Length counted characters) · `â‚¹` (wrong charset).
:::

## Practice paper
{id=paper kind=end}

::: paper Chapter 1 · 30 marks · 45 minutes
Answer on paper first, then open each model answer and mark yourself with its marking points.

**Q1. (5 marks)** Explain the structure of an HTTP request, using a complete example request of at least three
lines.

::: fold Model answer and marking
An HTTP request is lines of text, each ending `\r\n`, in four parts: **(1)** the request line: method, path and
version separated by single spaces; **(2)** header lines of the form `Name: value`; **(3)** an empty line marking
the end of the headers; **(4)** an optional body. Example:

```
GET /menu HTTP/1.1
Host: localhost:8080
Accept: */*

```
Marks: request line with its three parts named (2) · headers as name–value pairs (1) · empty line and *why* it is
needed (1) · a correct example (1).
:::

**Q2. (4 marks)** A server sends the body `Dosa ₹40` (no newline). (a) What should `Content-Length` be? Show the
count. (b) What does the client show if the server sends `Content-Length: 8` instead?

::: fold Model answer and marking
(a) Characters: D, o, s, a, space, ₹, 4, 0 = 8. Seven are 1 byte in UTF-8; ₹ is 3. 7 + 3 =
**{=len("Dosa ₹40".encode())=}** (2 marks: 1 for the method, 1 for the answer).
(b) The client reads only 8 bytes: `Dosa ` (5) and the first 3 bytes… which are exactly ₹ (3 bytes) — so it shows
`Dosa ₹` and loses `40` (2 marks). (8 = 5 + 3, so here the cut falls just after ₹; with a different split it
could cut ₹ itself and show `�`.)
:::

**Q3. (4 marks)** Give the status code and its class for each: (a) a request for a path that does not exist;
(b) the server crashes while answering; (c) a POST to a path that only allows GET; (d) success.

::: fold Model answer and marking
(a) 404, client error · (b) 500, server error · (c) 405, client error · (d) 200, success. One mark each; both
code and class needed.
:::

**Q4. (6 marks)** Write a Java method `static void send(Socket s, String status, String body) throws Exception`
that sends a complete, correct HTTP/1.1 response with a UTF-8 plain-text body.

::: fold Model answer and marking
```java
static void send(Socket s, String status, String body) throws Exception {
    byte[] bytes = body.getBytes("UTF-8");
    PrintStream out = new PrintStream(s.getOutputStream(), true, "UTF-8");
    out.print("HTTP/1.1 " + status + "\r\n");
    out.print("Content-Type: text/plain; charset=UTF-8\r\n");
    out.print("Content-Length: " + bytes.length + "\r\n");
    out.print("\r\n");
    out.print(body);
    out.flush();
}
```
Marks: status line with version (1) · Content-Type with charset (1) · Content-Length from **bytes** (2) · empty
line (1) · `\r\n` line endings, not `println` (1).
:::

**Q5. (5 marks)** A student's server works with curl but crashes with
`ArrayIndexOutOfBoundsException: Index 1 out of bounds for length 1` at the line `String path = parts[1];`
when a monitoring tool connects. Explain the cause and give a fix.

::: fold Model answer and marking
`parts` came from `requestLine.split(" ")`. Length 1 means the line had **no spaces**: the tool did not send an
HTTP request line (it may connect and send nothing, or an empty line) (2). Fix: check before indexing, and
answer 400 Bad Request (2):
`if (parts.length != 3) { send(visitor, "400 Bad Request", "Bad request line\n"); visitor.close(); continue; }`
and the reason a server must never trust input to have the expected shape (1).
:::

**Q6. (6 marks)** "A server needs one port per visitor, so a busy website runs out of ports." Is this true?
Explain with what identifies a connection.

::: fold Model answer and marking
False (1). A connection is identified by four values: client address, client port, server address, server port
(2). All visitors use the same server port (for example 443) but differ in client address or client port, so
connections stay distinct (2). `accept()` returns a new `Socket` per visitor while the `ServerSocket` keeps the
one port (1).
:::
:::

## Cheat sheet
{id=cheat kind=end}

::: cheat Chapter 1 on one page
**The picture:** every HTTP message = **first line · headers · empty line · body**. Lines end `\r\n`.

**Request line** `METHOD PATH VERSION` → `GET /menu HTTP/1.1` · **Status line** `VERSION CODE PHRASE` →
`HTTP/1.1 200 OK`

**Roles:** client dials, server waits. **Port:** 16-bit (0–{=2**16-1=}); 80 http, 443 https, 8080 for development.

**Status classes:** 2 ok · 3 look elsewhere · 4 the client's fault (404, 405) · 5 the server's fault (500, 503).
Unknown code → keep the first digit, rest 00 (429 → 400).

**Bytes:** `Content-Length` = `body.getBytes("UTF-8").length`. UTF-8: English 1 byte, ₹/Indian scripts 3,
emoji 4. For text, send `Content-Type: text/plain; charset=UTF-8`.

**URL:** `http://host:port/path?query` → connect to host:port; send `GET /path?query HTTP/1.1` + `Host:`.

**Routing:** check method (else 405) → match path → final `else` 404. GET changes nothing; POST may.

**Java:** `ServerSocket(port)` · `accept()` → `Socket` · `Scanner(getInputStream())` ·
`PrintStream(getOutputStream(), true, "UTF-8")` · `split(" ")` · `equals`, never `==`.

**Errors:** Empty reply = connected but no answer · Could not connect = nobody at that port · BindException =
port taken · `�` = cut mid-character · `â‚¹` = wrong charset.
:::
