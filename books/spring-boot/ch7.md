+++
num = 7
title = "Configuration"
promise = "After this chapter you can run the same Lunchbox jar with different settings and no rebuild. You can say which setting wins when two places name it, read the settings into a typed record that refuses bad values, switch whole bundles of settings with profiles, and keep a payment key out of the code and out of Git."
time = "90 minutes"
+++

::: open
**The story so far.** Lunchbox 0.6 keeps its orders in a table that survives a restart. But the prices are still typed in the
code: Idli 30, Dosa 40, Vada 25. In chapter 3 you saw the problem: the canteen wants **exam-week prices**, 5 rupees off each dish,
and chapter 3 could only offer a second price class and a new build. Rebuilding a jar every time the canteen changes its prices is slow.
It is also risky, because the jar that was tested is no longer the jar that runs.

This chapter moves what changes out of the jar. The jar is built once. The numbers it needs are given to it when it starts.

**The one picture of this chapter: a ladder.** Spring can find the same setting name in several places. Each place is one
**rung**, one step of the ladder. Spring looks from the top rung down, and the first rung that has the name gives the answer.

::: svg caption="The ladder for the name lunchbox.discount. Spring asks rung 1 first. A rung that does not have the name is skipped. The first rung that has it wins. 7.1 uses rungs 1, 2 and 4. 7.3 adds rung 3."
<svg viewBox="0 0 360 262" role="img" aria-label="A ladder of four rungs. Spring asks from the top, and the first answer wins. 1 the command line, for example --lunchbox.discount=5. 2 an environment variable, for example LUNCHBOX_DISCOUNT=5. 3 a profile file (7.3), for example application-exam-week.properties. 4 the file inside the jar, application.properties: lunchbox.discount=0. A secret (7.3) is on no rung of any file: it normally comes in on rung 2.">
<g font-size="12">
<text x="8" y="16" font-weight="800">Spring asks from the top. First answer wins.</text>
<rect x="8" y="26" width="344" height="44" rx="6" fill="#63e6be" stroke="#141414" stroke-width="2.5"/>
<text x="18" y="45" font-weight="800" style="fill:#141414">1  the command line</text>
<text x="18" y="62" class="mono" style="fill:#141414">--lunchbox.discount=5</text>
<rect x="8" y="76" width="344" height="44" rx="6" fill="#fff" stroke="#141414" stroke-width="2.5"/>
<text x="18" y="95" font-weight="800" style="fill:#141414">2  an environment variable</text>
<text x="18" y="112" class="mono" style="fill:#141414">LUNCHBOX_DISCOUNT=5</text>
<rect x="8" y="126" width="344" height="44" rx="6" fill="#fff" stroke="#141414" stroke-width="2.5"/>
<text x="18" y="145" font-weight="800" style="fill:#141414">3  a profile file (7.3)</text>
<text x="18" y="162" class="mono" style="fill:#141414">application-exam-week.properties</text>
<rect x="8" y="176" width="344" height="44" rx="6" fill="#ffe066" stroke="#141414" stroke-width="2.5"/>
<text x="18" y="195" font-weight="800" style="fill:#141414">4  the file inside the jar</text>
<text x="18" y="212" class="mono" style="fill:#141414">application.properties: lunchbox.discount=0</text>
<text x="8" y="240" font-size="12">A secret (7.3) is on no rung of any file:</text>
<text x="8" y="256" font-size="12">it normally comes in on rung 2.</text>
</g>
</svg>
:::

A note on words. In this chapter a **setting** is the plain word for a name and a value that the program reads when it starts.
Its official name, from 7.1, is **property**. A **jar** is the one file that holds the built program. A **rung** is one step of the ladder: one place where Spring looks.

::: readiness
Where did you type `spring.datasource.url=jdbc:h2:file:./target/lunchbox` in chapter 6, and when does Spring read it? || In `application.properties`, a file inside the jar. Spring reads it when the program starts. 7.1 starts from there. || sources
When you run `java -jar lunchbox.jar hello`, where does the word `hello` arrive in a Java program? || In the `args` array of `main`. 7.1 shows where Lunchbox passes it on. || sources
What does `@Min(0)` on a record component do when a request arrives (chapter 4)? || `@Valid` refuses a value below 0 with a 400. 7.2 uses the same rules on settings. || typed
Have you ever put a password in a file that you then shared or uploaded? || If yes, 7.3 shows where it should have been. If no, 7.3 shows how to keep it that way. || profiles
:::
:::

## 7.1 One jar, many settings
{id=sources teaches=property,environment-variable,property-source needs=annotation,bean,component,dependency-injection,record,json glosses=placeholder time=30}

::: already
Can you say where Spring looks for a setting, and which place wins when two places have the same name? Then
[skip to 7.2](#typed).
:::

::: question
Every dish should cost 5 rupees less in exam week, starting Monday, and cost the normal price again after. Idli is 30, Dosa 40
and Vada 25 today, typed in `NormalPrices`. If the jar must be rebuilt and uploaded for each switch, then a switch is slow, and
two people can disagree about which jar is running. Can the *same* jar show 30, 40 and 25 one week, and {= 30-5 =}, {= 40-5 =} and {= 25-5 =} the next?
:::

::: breath
A **property** is a setting: a name and a value, such as `lunchbox.discount=5`. Spring looks for the name in several places, from
the top of a list, and the first place that has it wins.
:::

::: build
**Step 1: take the 5 out of the code.** In chapter 6 you already typed lines such as `spring.datasource.url=...` into
`application.properties`. Lunchbox can have its own line there. The number goes into the file. The code reads it. First, the
normal week, with a discount of 0:

One new mark is needed. You know annotations from chapter 2: `@RestController` marks a class. `@Value` marks one constructor
*parameter*, and it means "fill this parameter from a setting". Think of a form with a blank to fill: `Total for the day: ____`.
The clerk who reads the form fills the blank from the day's records. In `@Value("${lunchbox.discount}")` the text in the quotes
is the blank, and Spring is the clerk.

::: piece Piece 36: the discount is a setting
::: try
goal: Add the line `lunchbox.discount=0` to `application.properties`, and change `NormalPrices` so that every price has the discount taken off. Build the jar once.
expect: With the discount 0, `GET /menu` shows the normal prices. Then start the same jar again with `--lunchbox.discount=5`: every price is 5 lower, and you did not build again.
hint: A constructor parameter can be filled by Spring, as in chapter 3. A setting needs one extra mark on the parameter.
hint: The mark is `@Value("${lunchbox.discount}")`: the name of the setting goes between `${` and `}`.
hint: Keep the field `private final int discount`, and write `30 - discount` instead of `30`.
:::

::: code code/ch7/s1/src/main/resources/application.properties title=application.properties from=code/ch6/s7/src/main/resources/application.properties
:::

::: code code/ch7/s1/src/main/java/com/example/lunchbox/NormalPrices.java title=NormalPrices.java from=code/ch6/s7/src/main/java/com/example/lunchbox/NormalPrices.java
:::

::: steps
`lunchbox.discount=0` | One setting: a name, an equals sign, a value. The dot is part of the name. The first word, `lunchbox`, is ours. It keeps our names apart from Spring's own, such as `spring.datasource.url`. Everything on the right of `=` is plain text.
`private final int discount;` | A field that holds the number. It is set once and never changed, as in chapter 3.
`@Value("${lunchbox.discount}")` | **New: `@Value`.** The mark sits on the constructor parameter. It means: fill this parameter from a setting. The text in the quotes is the blank to fill.
`${lunchbox.discount}` | The blank is a **placeholder**: a hole in a text, written `${name}`. Spring takes the name between `${` and `}`, looks the name up as a setting, and puts the value into the hole. With the file of Piece 36 the value is `0`.
`int discount` | The file holds only text. The parameter is an `int`, so Spring turns the text `0` into the number 0 before the call.
`30 - discount` | The normal price stays in the code. Only the discount comes from outside.
Only two files changed | `MenuService` and `OrderService` still call `priceOf` as before, and the controllers are untouched.
:::
:::

Build the jar once. Then start it. The line below the start shows what `GET /menu` answers:

::: run ch7-s1-package show=steps
:::

::: run ch7-s1-file show=server from="Started Lunchbox" cut=2 label1="Terminal 1 · the jar, with no setting given"
:::

::: run ch7-s1-file show=steps label2="Terminal 2 · you"
:::

The prices are the normal ones. The file said 0, so every price has 0 taken off.

**Step 2: change the number without building again.** Stop the server. Start the *same* jar again, and put one more word after
its name. A word on the command line is handed to `main` as part of `args`. Lunchbox's `main` passes `args` on to
`SpringApplication.run` (chapter 2). Spring reads a word such as `--lunchbox.discount=5` as the setting `lunchbox.discount` with the value 5:

::: run ch7-s1-arg show=server from="Started Lunchbox" cut=2 label1="Terminal 1 · the same jar, one more word"
:::

::: run ch7-s1-arg show=steps step=1 label2="Terminal 2 · you"
:::

The jar is the same file. The menu now shows {= grab("ch7-s1-arg", r'"Idli","price":(\d+)', 0) =}, {= grab("ch7-s1-arg", r'"Dosa","price":(\d+)', 0) =} and
{= grab("ch7-s1-arg", r'"Vada","price":(\d+)', 0) =} for Idli, Dosa and Vada. Chapter 3 needed a new build for this.

**Step 3: the same thing from the environment.** The command line is not the only place. Every program that runs gets an
**environment**: a list of names and values from whoever started it. Spring also reads the setting `lunchbox.discount` from an
environment name in capital letters, with an underscore (the character `_`) where the setting has a dot: `LUNCHBOX_DISCOUNT`. Here
`LUNCHBOX_DISCOUNT=5` is put in the environment of this one start:

::: run ch7-s1-env show=server from="Started Lunchbox" cut=2 label1="Terminal 1 · the same jar, one value in the environment"
:::

::: run ch7-s1-env show=steps label2="Terminal 2 · you"
:::

The result is the same: {= grab("ch7-s1-env", r'"Idli","price":(\d+)', 0) =}, {= grab("ch7-s1-env", r'"Dosa","price":(\d+)', 0) =}, {= grab("ch7-s1-env", r'"Vada","price":(\d+)', 0) =}. Three places can now hold the discount: the file, the
environment and the command line. In Step 2 and in Step 3 the file said 0, and it lost both times. Who wins
when two of them have different numbers? Put 10 in the environment and 5 on the command line:

::: run ch7-s1-both show=server from="Started Lunchbox" cut=2 label1="Terminal 1 · environment 10, command line 5"
:::

::: run ch7-s1-both show=steps label2="Terminal 2 · you"
:::

The Idli price is {= grab("ch7-s1-both", r'"Idli","price":(\d+)', 0) =}, which is 30 - 5. The command line won, and the environment was not used. The picture of the chapter is this
order, from the top: the command line, then the environment, then the file inside the jar.

::: analogy
Asking what a dish costs today. First you ask the person at the counter. If they do not know, you look at the price board by
the door. If the board has nothing, you read the menu that was printed in your bag. The first answer you get is the one you use.
The counter is the command line, the board is the environment, and the bag is the file in the jar.
**Where it stops being true:** a person would trust whoever spoke last. Spring does not look at time at all. Only the rung
counts. A word on the command line, set a year ago in a start-up script (a file that holds the start command), beats a value typed a minute ago in the file.
:::
:::

::: names
::: define property
term: Property
plain: A setting: a name and a value, written `name=value`, such as `lunchbox.discount=5`. The value is text. Spring turns it into the type that the code asks for, such as an `int`.
textbook: In Spring, a property is a named configuration value held as a string by the `Environment` and read through property sources. It is converted to the requested type when it is injected or bound.
letters: In a file such as `application.properties`, every line is one property.
confused: Not a field of a Java class, although Java has used the word "property" for fields. A property is a name with a value, and it lives outside your classes.
:::

::: define environment-variable
term: Environment variable
plain: A name with a value that the operating system keeps for a running program. The program that starts another one hands it a copy. A name is written in capital letters with underscores, such as `LUNCHBOX_DISCOUNT`.
textbook: An environment variable is a name-value pair in the environment block that a process inherits from its parent when it is created. By convention names are upper case with underscores, and values are text.
letters: Often shortened to "env var".
confused: Not a variable inside your Java code. You cannot change it from outside once the program is running, because the program got its own copy when it started.
:::

::: define property-source
term: Property source
plain: One place that Spring reads properties from: the command line, the environment, or a file. On the ladder it is one rung. Spring puts all the places in a fixed order. When more than one has the name, the first one in the order answers.
textbook: A `PropertySource` is a named set of name-value pairs. The `Environment` holds an ordered list of them, and a lookup returns the value from the first source that contains the name.
confused: Not source code. A file is only one kind of property source. The command line and the environment are others.
:::
:::

::: watch
The same lookup, for the run above with 10 in the environment and 5 on the command line. Spring stops at the first rung that has the name.

::: seq title="Spring looks for lunchbox.discount"
lanes: Spring | Command line | Environment | File
Spring -> Command line: lunchbox.discount? // The top rung is asked first.
Command line -> Spring: 5 // The word --lunchbox.discount=5 is there. The search stops.
@ Environment: not asked // It holds 10, but it is below the rung that answered.
@ File: not asked // It holds 0. It is only used when every rung above has no answer.
:::
:::

::: why
**Why take the number out of the jar?** The jar is built once and tested once. If the canteen's number is inside it, a new
number means a new jar, and nobody can be sure that the new jar is the one that was tested. If the number comes in from
outside, the same jar runs in exam week and in a normal week. What is allowed to change between the two runs is only the
settings.

**Why does the command line beat the environment, and the environment beat the file?** Each rung belongs to a smaller group.
The file inside the jar is the same for everyone who has the jar, so it holds the *default*. The environment belongs to one
computer, or one deployment of the jar. The command line belongs to one single start. The more specific a place is, the more
likely it holds what you mean right now. So the more specific place goes higher.

**Why a capital name with underscores for the environment?** Many shells do not allow a dot in the name of an environment
variable. Capital letters and underscores work everywhere, so Spring reads `LUNCHBOX_DISCOUNT` as the setting `lunchbox.discount`.

**Why did the settings change only when the jar started again?** `NormalPrices` copies the value into its field when Spring
creates it, at start. Each run above is a new start. A change made later to the environment does not reach a Lunchbox
that is already running.
:::

::: example id=ex-total kind=exam-total title="What does an order cost in exam week?"
var: d = 5 | 0..20
var: i = 2 | 0..6
var: n = 1 | 0..6
var: v = 0 | 0..6
ask: Idli costs 30 rupees, Dosa 40 and Vada 25. The setting `lunchbox.discount` is {d}. An order has {i} Idli, {n} Dosa and {v} Vada. What is the total?
step: Prices after the discount: Idli 30 - {d} = {= 30-d =}, Dosa 40 - {d} = {= 40-d =}, Vada 25 - {d} = {= 25-d =}. | The discount is taken off the price of each dish, one time for each dish.
step: Idli lines: {i} × {= 30-d =} = {= i*(30-d) =}. Dosa lines: {n} × {= 40-d =} = {= n*(40-d) =}. Vada lines: {v} × {= 25-d =} = {= v*(25-d) =}. | Price times quantity, for each dish.
step: Add the three: {= i*(30-d) =} + {= n*(40-d) =} + {= v*(25-d) =} = {= i*(30-d)+n*(40-d)+v*(25-d) =}. | The total is the sum of the lines.
final: {= i*(30-d)+n*(40-d)+v*(25-d) =} rupees.
practice: A made-up canteen sets `lunchbox.discount` to **{d}**. Idli costs 30, Dosa 40 and Vada 25. An order has **{i} Idli, {n} Dosa and {v} Vada**. What is the total in rupees?
try: d = 0..20, i = 0..6, n = 0..6, v = 0..6
start: d = 4, i = 3, n = 2, v = 1
answer: i*(30-d)+n*(40-d)+v*(25-d)
mistake: i*30+n*40+v*25-d => That takes the discount once off the whole total. The discount is taken off the price of every dish, so off every plate.
mistake: i*30+n*40+v*25 => That is the total with no discount at all. Take the discount off each price first.
mistake: i*(30-d)+n*(40-d)+v*(25-d)-d => The discount was taken off each plate already. Taking it off the total again counts it twice.
hint: First work out the price of one plate of each dish, after the discount.
hint: Then multiply each new price by its quantity, and add the three lines.
:::

The first example, with 5 off, 2 Idli and 1 Dosa, is the order that the run of Step 2 sent. The server answered with a total of
{= grab("ch7-s1-arg", r'"total":(\d+)', 1) =}. The example works out {= 2*(30-5)+1*(40-5) =}. They agree.

::: worked kind=which-wins title="Which setting does Lunchbox use?"
**Question.** The file inside the jar says `lunchbox.discount=0`. The environment has `LUNCHBOX_DISCOUNT=10`. The command line has
no discount at all. Which discount does Lunchbox use?

::: steps
Write the places from the top: command line, environment, file. | The ladder is always read from the top.
Command line: there is no `--lunchbox.discount`. This rung has no answer, so go one rung down. | A rung that does not have the name is skipped.
Environment: `LUNCHBOX_DISCOUNT=10`. This is the name `lunchbox.discount` written in capitals with an underscore. It has the name, so the search stops. | The first rung that has the name wins.
File: not looked at. It says 0, but it is below the rung that answered. | A lower rung matters only when every rung above it has no answer.
**Final:** 10. |
:::
:::

::: turn
::: q from=ex-total
:::

::: q type=choice kind=which-wins
q: The file inside the jar says `lunchbox.discount=0`. The environment has `LUNCHBOX_DISCOUNT=8`. The command line has `--lunchbox.discount=3`. What discount does Lunchbox use?
choice: 0
choice: 3
choice: 8
answer: 2
mistake: 3 => That is the environment's value. The command line is one rung higher, and it has the name too.
mistake: 1 => That is the file's value. The file is the lowest rung, and two rungs above it have the name.
hint: Start at the top rung. Does it have the name?
hint: The first rung that has the name is the only one that is used.
solution: The command line is the top rung and it has the name, so its value, **3**, is used. The environment and the file are not looked at.
:::

::: q type=choice kind=which-wins
q: The jar's file says `lunchbox.discount=0`. The environment has `LUNCHBOX_DISCOUNT=5`. The command line has no discount. Which of these is true?
choice: Lunchbox uses 0, because a file is the most careful place.
choice: Lunchbox uses 5, because the environment is above the file.
choice: Lunchbox cannot start, because two places disagree.
answer: 2
mistake: 1 => The file inside the jar is the *lowest* rung. It gives the default, and it loses to any rung above it that has the name.
mistake: 3 => Two places having the same name is normal. It is how a default is replaced. The higher rung answers.
hint: Which of the two places is higher on the ladder?
hint: The command line is empty, so it is skipped.
solution: The command line has no answer, so Spring goes down to the environment. It has the name, with **5**, and the search stops there.
:::
:::

::: change
**Not a number.** The file holds only text. What happens when the text cannot become an `int`? Start the same jar with
`--lunchbox.discount=five`:

::: run ch7-s1-word show=server from="Caused by: org.springframework.beans.TypeMismatchException" cut=2 label1="Terminal 1 · the same jar, a word instead of a number"
:::

Lunchbox does not start. The error is found at start, which is good: nobody sees a wrong menu. The message is hard to find, though:
it is one line inside a long log. In the line above, ignore the long name at the start (`TypeMismatchException`). Find the word `five` at the end: it is the text that could not become an `int`. 7.2 gives a better message, and also stops values that are numbers but wrong.
:::

::: wrong
::: trap
**A name with one wrong letter is ignored, and nothing complains.** Someone types `LUNCHBOX_DISCOUNTS` with an S at the end:

::: run ch7-s1-typo show=server from="Started Lunchbox" cut=2 label1="Terminal 1 · LUNCHBOX_DISCOUNTS=5 (an extra S)"
:::

::: run ch7-s1-typo show=steps label2="Terminal 2 · you"
:::

The prices are the normal ones. The variable `LUNCHBOX_DISCOUNTS` is set, and it is in the environment, but no setting is
called `lunchbox.discounts`, so nobody asks for it. There is no error and no warning. The only check is to look at the prices.
:::

::: trap
**A dot in an environment variable name.** A reader who sees `lunchbox.discount=5` in the file may try to put the same text in
front of the command:

::: run ch7-s1-dot show=steps
:::

This shell (Git Bash) takes the whole of `lunchbox.discount=5` for the *name of a program*, finds no such program, and stops. Write the
name in capitals with an underscore: `LUNCHBOX_DISCOUNT=5`.
:::
:::

::: real in Git Bash
Build your own copy of Piece 36 (`./mvnw clean package`). Run the jar three times with no rebuild: with no setting, with
`--lunchbox.discount=5`, and with the environment variable. In Git Bash the environment variable is written before the command:
`LUNCHBOX_DISCOUNT=5 java -jar target/lunchbox-0.0.1-SNAPSHOT.jar`. Last,
set it to 10 and also put `--lunchbox.discount=5` on the command line, and say which price you see before you look.
:::

::: real in PowerShell
Use this box if you work in PowerShell. The run with no setting and the run with `--lunchbox.discount=5` are written as in the box above.
Only the environment variable is different. It is two steps, separated by a semicolon (`;`):
`$env:LUNCHBOX_DISCOUNT = "5"; java -jar target\lunchbox-0.0.1-SNAPSHOT.jar`. (This book's own runs use Git Bash, so
this PowerShell line is not run here.) After a test, remove the variable with `Remove-Item Env:LUNCHBOX_DISCOUNT`, or it is still set in that window.
Then do the last test of the box above.
:::

::: hood Where Spring keeps the ladder, and what else is on it
The ladder is an ordered list of property sources inside a Spring object called `Environment`. (This is not the operating
system's environment of Step 3: the operating system's variables are only one rung of the list.) A lookup walks the list and returns
the value from the first source that has the name. `@Value` asks the `Environment`, and so does the binder (7.2 explains it). The command
line rung is built from the `args` that `main` passes to `SpringApplication.run`. A `main` that did not pass them on would leave
rung 1 empty.

The ladder has more rungs than the three we ran. From Spring Boot's reference documentation (not run here, so check it for your version): a Java
system property, set with `-Dlunchbox.discount=5` before `-jar`, is a rung between the command line and the environment; and files named
`application.properties` in the folder where you run the command (not the folder where the jar lies), or in a folder called `config` inside that folder, are read and beat the one inside the jar.
The rungs above the file in the jar are what keep the same jar usable in many places.

The binder (7.2 explains it) matches names in more than one way, called relaxed binding. From the reference documentation (not run here): in a
file, `lunchbox.exam-discount` and `lunchbox.examDiscount` mean the same setting, and in the environment the same setting is
`LUNCHBOX_EXAMDISCOUNT`. 7.2 shows a line in an error message that names the rung a value came from, and the lab at the end of the chapter uses it.
:::

::: keep
- A **property** is a setting: a name and a value. The jar holds the default in `application.properties`; the code reads it, here with `@Value("${name}")`.
- An **environment variable** is a name and a value that the operating system gives the program when it starts. `LUNCHBOX_DISCOUNT` is read as `lunchbox.discount`.
- A **property source** is one place Spring reads from. The ladder, from the top: command line, environment, file in the jar. The first that has the name wins.

::: cards
What is a property? || A setting: a name and a value, such as `lunchbox.discount=5`. The value is text, and Spring converts it to the type the code asks for.
Which place wins: command line, environment variable or the file in the jar? || The command line, then the environment, then the file. The first rung that has the name answers.
How do you write the setting `lunchbox.discount` as an environment variable? || `LUNCHBOX_DISCOUNT`: capital letters, and an underscore for the dot.
What does `@Value("${lunchbox.discount}")` do? || It fills that constructor parameter with the setting of that name, converted to the parameter's type.
What happens when an environment variable has a wrong name? || Nothing: it is ignored, with no error. Look at the result.
Why did changing a setting need a restart? || The class copied the value when Spring created it, at start. A running program does not read the environment again.
:::
:::

## 7.2 A record for the settings
{id=typed teaches=configuration-properties,binding needs=property,property-source,record,validation,annotation,bean,dependency-injection time=25}

::: already
Can you say what `@ConfigurationProperties` does, and what stops a discount of 50 from being accepted? Then
[skip to 7.3](#profiles).
:::

::: question
Someone starts Lunchbox with `--lunchbox.discount=50`, meaning something else, or by pressing a wrong key. With the code of 7.1,
what does the menu show? What would have to stop this, and when: when the first student looks at the menu, or before?
:::

::: breath
A **configuration properties** record is a record whose fields are your settings, and Spring fills it from the properties whose
names start with a prefix you choose. That filling is **binding**: Spring turns each text into the type of its field, and refuses
to start when a rule on a field is broken.
:::

::: build
**Step 1: see the problem.** Start the jar of 7.1 with a discount of 50:

::: run ch7-s1-wild show=server from="Started Lunchbox" cut=2 label1="Terminal 1 · the jar of 7.1, discount 50"
:::

::: run ch7-s1-wild show=steps label2="Terminal 2 · you"
:::

The menu shows {= grab("ch7-s1-wild", r'"Idli","price":(-?\d+)', 0) =}, {= grab("ch7-s1-wild", r'"Dosa","price":(-?\d+)', 0) =} and {= grab("ch7-s1-wild", r'"Vada","price":(-?\d+)', 0) =}. An order would have a total below zero. Lunchbox
started without a complaint, because the code only asks for an `int`, and 50 is an `int`. The number is wrong for the canteen,
and nothing in the code says so.

**Step 2: put the settings in a record, with rules.** A record is a class that carries data (chapter 4), and in chapter 4 the rules
for an order were written on its components, with `@Min` and `@Max`. The same can be done for the settings. Spring then builds the
record from the properties, and checks the rules at start:

::: piece Piece 37: the settings are a record
::: try
goal: Replace the `@Value` of Piece 36 by a record `LunchboxSettings` with the field `discount`, which must be between 0 and 20. `NormalPrices` asks for the record. Start with `--lunchbox.discount=50` and read what happens.
expect: With 5, the menu is the same as in Piece 36. With 50, Lunchbox does not start, and the message names the setting and the rule.
hint: A record with a rule on a component is in chapter 4: `OrderRequest`. A new mark on the whole record tells Spring which settings fill it.
hint: `@ConfigurationProperties("lunchbox")` on the record means: the settings whose names start with `lunchbox.`. The component `discount` is matched with `lunchbox.discount`.
hint: Spring also has to be told to look for such records: put `@ConfigurationPropertiesScan` on the application class, below `@SpringBootApplication`.
:::

::: code code/ch7/s2/src/main/java/com/example/lunchbox/LunchboxSettings.java title=LunchboxSettings.java
:::

::: code code/ch7/s2/src/main/java/com/example/lunchbox/LunchboxApplication.java title=LunchboxApplication.java from=code/ch7/s1/src/main/java/com/example/lunchbox/LunchboxApplication.java
:::

::: code code/ch7/s2/src/main/java/com/example/lunchbox/NormalPrices.java title=NormalPrices.java from=code/ch7/s1/src/main/java/com/example/lunchbox/NormalPrices.java
:::

::: steps
`@ConfigurationProperties("lunchbox")` | **New.** It marks the record as one that Spring fills from settings. The text in the quotes is the **prefix**: the first part of the names. The component `discount` is matched with the setting `lunchbox.discount`.
`@Validated` | **New.** In chapter 4, `@Valid` on a controller parameter asked Spring to check the rules. A settings record is not a controller parameter. `@Validated` on the record asks the same thing: check my rules when you fill me. The name differs because this mark sits on a whole class, not on a parameter.
`@Min(0) @Max(20) int discount` | The record of chapter 4, with two rules on its one component. 0 is no discount. 20 is a rule of the canteen, as the 10 plates were in chapter 4: Vada costs 25, and with 20 off it still costs {= 25-20 =}.
`@ConfigurationPropertiesScan` | **New.** On the application class. Spring Boot looks through the package for records marked `@ConfigurationProperties` and makes each one a bean, filled from the settings. A settings record is not a `@Component`, so the component scan of chapter 3 does not find it.
`NormalPrices(LunchboxSettings settings)` | The constructor asks for the record by its type, as in chapter 3. There is no `@Value` any more, and the name `lunchbox.discount` is written in one place only.
`settings.discount()` | The reading method of a record (chapter 4).
Three files changed | `LunchboxSettings` is new. `LunchboxApplication` has two new lines: an `import` and `@ConfigurationPropertiesScan`. `NormalPrices` reads the record. `application.properties` is unchanged.
:::
:::

Build it and start it with a good value, 5, and then with the bad one, 50:

::: run ch7-s2-package show=steps
:::

::: run ch7-s2-run show=steps label2="Terminal 2 · discount 5"
:::

::: run ch7-s2-wild show=server from="APPLICATION FAILED TO START" label1="Terminal 1 · the new jar, discount 50"
:::

With 5 the menu is the one of Piece 36. With 50 there is no menu, because the program stopped while it was starting. The message is long. Find these four lines among the others. `Property` is the name. `Value` is the text that was found. `Origin` says
which rung of the ladder gave it: here `commandLineArgs`, the command line. `Reason` is the rule that was broken. The person
who typed the number reads this at the moment of typing, and no student sees the menu.
:::

::: names
::: define configuration-properties
term: Configuration properties class
plain: A class, here a record, whose fields are settings. It is marked `@ConfigurationProperties` with a prefix. Spring fills it from the properties whose names start with that prefix.
textbook: A `@ConfigurationProperties` type is a bean whose fields are bound from the `Environment` under a given prefix. It can carry validation constraints, and a record or a class with one constructor is bound through its constructor.
letters: The prefix of `lunchbox.discount` is `lunchbox`, and the field is `discount`.
confused: Not the file `application.properties`: that file is one place the values come from. The class is where the values arrive in Java.
:::

::: define binding
term: Binding
plain: Spring filling a Java object from properties. It finds each value by prefix and field name, turns the text into the field's type, and checks the rules. If a value cannot be converted, or a rule is broken, the program does not start.
textbook: Binding is the conversion of configuration values that are kept outside the code into the properties of a target object. Spring Boot's `Binder` resolves names with relaxed matching, converts the values, and checks the rules when the target is `@Validated`.
read: "BIND-ing", with the i of "mind".
confused: Not the binding of a method call to a method in Java (dynamic dispatch, chapter 3). Not `@RequestBody`, which fills a record from a request body.
:::
:::

::: watch
The start of Lunchbox, for the run with 50, step by step. The record is never created.

::: seq title="Binding lunchbox.discount = 50"
lanes: Ladder | Spring | LunchboxSettings
Spring -> Ladder: lunchbox.discount? // The same search as in 7.1.
Ladder -> Spring: "50" // The command line has it. The value is text.
@ Spring: "50" becomes the int 50 // The text is converted to the type of the field.
@ Spring: 50 is above 20 // The rule `@Max(20)` is broken.
Spring --x LunchboxSettings: not created // Start stops, and the four lines are printed.
:::
:::

::: why
**Why one record, and not an `@Value` in each class?** With `@Value`, every class that needs the discount writes the name
`"lunchbox.discount"` as a string, and the compiler cannot see inside a string. With the record, the name is written once, and
every class calls `settings.discount()`, which the compiler checks like any method. The record is also one place that lists every
setting that Lunchbox has, with its type and its rules. The record does **not** guard the spelling of the setting names. A name
with a wrong letter, in a file, in the environment or on the command line, is ignored (see the trap below). The field then takes
the value of the next rung that has the right name. If no rung has it, a number field gets 0 and a text field gets `null`.

**Why check at start, and not when the price is used?** A wrong setting is a mistake of one person at one moment: the person who
starts the jar. At that moment they can fix it in seconds. If the check came at lunch time, the first student to open the menu
would find it, and 600 students would be waiting.

**Why 20?** The rule needs a number, and the number comes from the canteen, not from Java: no dish may cost less than
{= 25-20 =} rupees. A rule like this is a decision that the canteen made. The code only writes it down.

**Why does the `Origin` line matter?** The binder asks the same ladder as `@Value`, and it remembers which rung each value came
from. When a value is wrong, the first question is "who put it there?", and that line answers it.
:::

::: worked kind=starts-or-not title="Does Lunchbox start?"
**Question.** The record is `LunchboxSettings(@Min(0) @Max(20) int discount)`. Someone starts the jar with `--lunchbox.discount=25`.
Does Lunchbox start, and if not, which line of the message names the reason?

::: steps
Find the value: the text `25`, from the command line. | The ladder gives text first.
Convert it to the type of the field: `25` is a whole number, so it becomes the `int` 25. | If the text were `five` or `2.5`, the conversion would already fail here.
Check `@Min(0)`: 25 is not below 0. The rule holds. | Rules are checked one by one.
Check `@Max(20)`: 25 is above 20. The rule is broken. | One broken rule is enough to refuse.
Lunchbox does not start. The `Reason` line says `must be less than or equal to 20`. | `Reason` names the rule. `Origin` names the rung.
**Final:** it does not start; `Reason: must be less than or equal to 20`. |
:::
:::

::: turn
::: q type=choice kind=starts-or-not
q: The record is `LunchboxSettings(@Min(0) @Max(20) int discount)`. The jar is started with `--lunchbox.discount=20`. What happens?
choice: Lunchbox starts, with a discount of 20.
choice: Lunchbox does not start, because 20 is not below 20.
choice: Lunchbox does not start, because the value is text.
answer: 1
mistake: 2 => `@Max(20)` allows 20. It refuses only values *above* 20.
mistake: 3 => Every setting is text at first. Spring converts the text `20` into the `int` 20, because it is a whole number.
hint: Is 20 below 0? Is 20 above 20?
hint: Neither rule is broken when the value is exactly 20.
solution: The text `20` becomes the int 20. It is not below 0 and it is not above 20, so both rules hold. Lunchbox **starts**, with a discount of 20.
:::

::: q type=choice kind=starts-or-not
q: The record is `LunchboxSettings(@Min(0) @Max(20) int discount)`. The jar is started with `--lunchbox.discount=2.5`. What happens?
choice: Lunchbox starts, with a discount of 2.
choice: Lunchbox starts, with a discount of 2.5.
choice: Lunchbox does not start, because `2.5` cannot become an `int`.
answer: 3
mistake: 1 => Spring does not cut a number to make it fit. An `int` holds whole numbers, and `2.5` is not one.
mistake: 2 => The field is an `int`. It cannot hold a fraction.
hint: What type is the field `discount`?
hint: Converting text to an `int` works only for whole numbers.
solution: The conversion of `2.5` to an `int` fails. The check of the rules is never reached, and Lunchbox does **not start**.
:::
:::

::: change
**Not a number, again.** In 7.1 the jar with `--lunchbox.discount=five` also stopped, but the message was one line in a long log.
Start the new jar with the same word:

::: run ch7-s2-word show=server from="APPLICATION FAILED TO START" label1="Terminal 1 · the new jar, the word five"
:::

The words differ a little, but the four lines are the same: the property, the value, the rung it came from, and the reason. A
conversion that fails and a rule that is broken are reported in the same form.
:::

::: wrong
::: trap
**A name with one wrong letter is still ignored.** The record makes a wrong *value* impossible. It does nothing about a wrong
*name*. Look at the line of the log that comes just before the four lines of the failure above:

::: run ch7-s2-wild show=server from="Could not bind properties" cut=2
:::

In that line, ignore `prefix=lunchbox` and `ignoreInvalidFields=false`. `ignoreUnknownFields=true` says that a property under the prefix `lunchbox` which matches no field is skipped without a word. If
someone writes `lunchbox.discounts=5`, binding ignores it. The field `discount` is then filled from the next rung that has the name
`lunchbox.discount`: here the file, which says 0. The prices are normal, with no error. The check that works is the one of 7.1: look at the menu.
:::

::: trap
**Looking in the wrong file.** The message says that the value is 50. You open `application.properties` and find
`lunchbox.discount=0`. That file is fine, and the problem is real. Read the `Origin` line: `commandLineArgs`. The value came from rung
1, which is above the file. Fix it where it is, or take it away from there.
:::
:::

::: real
In your own copy, replace the `@Value` of Piece 36 by the record of Piece 37. Start the jar with 5, with 20, with 21 and with
`five`. For each start, write down: did it start, and which of the four lines of the message told you why?
:::

::: hood What binding does to a record, and why it cannot change later
For a record, Spring Boot binds through the canonical constructor, the one that Java writes for a record (chapter 4): it reads the
properties, converts each to the type of its component, and calls the constructor once. This is how documentation describes it for a type
with one constructor (not run here). A record has no setters, so after Spring has built it, ordinary code cannot change a
value. Every class that is given the record sees the same numbers for the whole life of the program. That is also true
of the `NormalPrices` bean: one object, made once, at start (chapter 3). The price list for exam week is therefore fixed at start,
and the way to change it is the way of 7.1: start the jar again.

The `Origin` line is Spring Boot's origin tracking: the binder keeps, with each value, the place it came from. It is also the
reason that the lab at the end of this chapter, which uses an environment variable, can name the variable.
:::

::: keep
- A **configuration properties** record has one field for each setting, and `@ConfigurationProperties("prefix")` on it. `@ConfigurationPropertiesScan` makes Spring find it, and a class asks for it in its constructor.
- **Binding** converts each text into the field's type and checks the rules (`@Validated`, `@Min`, `@Max`). A bad value stops the start, and the message gives `Property`, `Value`, `Origin` and `Reason`.
- A wrong **name** is still ignored. The rules guard the values, not the spelling of the names.

::: cards
What is a configuration properties record? || A record with one field for each setting, marked `@ConfigurationProperties` with a prefix. Spring fills it when it starts.
What is binding? || Spring copying each property into a field: it finds the value by prefix and name, converts the text to the field's type, and checks the rules.
What does `@Validated` on the settings record do? || It makes Spring check the rules (`@Min`, `@Max`, `@NotBlank`) when it fills the record.
When does a bad setting show up with a settings record, and when with only an `@Value`? || With the record, at start: the program refuses to run. With only an `@Value`, a wrong number still runs: the code only asks for an `int`.
What does the `Origin` line of a binding failure tell you? || Which rung of the ladder gave the bad value: the command line, the environment, or a file.
Does the record catch a misspelt setting name? || No. A name that matches no field is ignored, with no message.
:::
:::

## 7.3 Profiles, and a key that is in no file
{id=profiles teaches=profile,secret,placeholder needs=property,property-source,environment-variable,configuration-properties,binding,record,validation,component,dependency-injection time=35}

::: already
Can you say how one jar picks `application-exam-week.properties`, and why a payment key must not be in any file? Then
[skip to the lab](#ch7-lab).
:::

::: question
The same jar must run in three situations. On your laptop: a throw-away database, and the SQL in the log. In exam week: the
discount. On the server: a payment key. (In chapter 14 Lunchbox will call a payment company. The key is a long text that tells the
company "this is Lunchbox", and it lets the caller take money.) How does the jar know which situation it is in? And where does the
key live, if it must not be in the code, and must not be in Git?
:::

::: breath
A **profile** is a name for a bundle of settings: when the profile is switched on, Spring also reads the file
`application-<name>.properties`, and its values sit above those of `application.properties`. A **secret** is a setting that must
stay private, such as a payment key, so it is kept out of every file and normally reaches the program through its environment.
:::

::: build
**Step 1: one file for each situation.** The base file keeps what is true everywhere. A second file keeps only what differs. Its
name is the base name, a hyphen (the character `-`), the name of the profile, and `.properties`:

::: piece Piece 38: two profiles
::: try
goal: Add `application-exam-week.properties` with the discount 5, and `application-dev.properties` with an in-memory database and the SQL log. Take the SQL log line out of `application.properties`. Start the jar with each profile and with none.
expect: With no profile, the normal prices and the file database. With `exam-week`, every price is 5 lower. With `dev`, the SQL is in the log, and no database file is made.
hint: The name of the file decides which profile it belongs to: `application-dev.properties` is read only when the profile `dev` is on.
hint: A profile file needs only the lines that differ. A line that it does not have keeps the value of the base file.
hint: `spring.datasource.url=jdbc:h2:mem:lunchbox` keeps the database in memory (chapter 6). The profile is switched on with the setting `spring.profiles.active`.
:::

::: code code/ch7/s3/src/main/resources/application.properties title=application.properties from=code/ch7/s2/src/main/resources/application.properties
:::

::: code code/ch7/s3/src/main/resources/application-exam-week.properties title=application-exam-week.properties
:::

::: code code/ch7/s3/src/main/resources/application-dev.properties title=application-dev.properties
:::

::: steps
`application.properties` | The SQL log line of chapter 6 has moved out of it. The base file now has only what is true for every situation.
`application-exam-week.properties` | One line: `lunchbox.discount=5`. It is read only when the profile `exam-week` is on. The name of the profile is the part between `application-` and `.properties`.
`spring.datasource.url=jdbc:h2:mem:lunchbox` | In the `dev` file. `mem` keeps the database in memory, so each start is empty, and the real orders file is not touched.
`logging.level.org.springframework.jdbc.core.JdbcTemplate=DEBUG` | The line from chapter 6 that prints every SQL statement. It now lives in the `dev` file only.
No Java changed | The code of 7.2 is as it was. Only the files in `src/main/resources` changed.
:::
:::

The profile is chosen by a setting too, `spring.profiles.active`, so it can be given on the command line, as below, or in the environment. First the jar with
no profile:

::: run ch7-s3-package show=steps
:::

::: run ch7-s3-none show=server from="No active profile" cut=2 label1="Terminal 1 · no profile"
:::

::: run ch7-s3-none show=steps label2="Terminal 2 · you"
:::

Spring says that it used the profile named `default`, and the prices are normal. Now the profile `exam-week`, given on the
command line:

::: run ch7-s3-exam show=server from="The following" cut=2 label1="Terminal 1 · --spring.profiles.active=exam-week"
:::

::: run ch7-s3-exam show=steps label2="Terminal 2 · you"
:::

The Idli price is {= grab("ch7-s3-exam", r'"Idli","price":(\d+)', 0) =}. The file `application-exam-week.properties` said 5, and `application.properties` said 0. The profile file won, so it is
above the base file on the ladder. Next the profile `dev`, this time given as an environment variable, `SPRING_PROFILES_ACTIVE`.
The step places one order and then looks for the database file:

::: run ch7-s3-dev show=server from="The following" cut=2 label1="Terminal 1 · SPRING_PROFILES_ACTIVE=dev"
:::

::: run ch7-s3-dev show=server from="Executing prepared SQL statement" cut=3 label1="Terminal 1 · later in the same log"
:::

::: run ch7-s3-dev show=steps label2="Terminal 2 · you"
:::

The SQL is in the log. The command `ls` lists the files in a folder. Asked for `target/lunchbox.mv.db`, it finds no such file: the orders were kept in memory only, and they are gone
when this server stops. Last, where does the profile file stand against the environment? Switch on `exam-week` and also put 10
in the environment:

::: run ch7-s3-over show=server from="Started Lunchbox" cut=2 label1="Terminal 1 · profile exam-week and LUNCHBOX_DISCOUNT=10"
:::

::: run ch7-s3-over show=steps label2="Terminal 2 · you"
:::

The Idli price is {= grab("ch7-s3-over", r'"Idli","price":(\d+)', 0) =}, which is 30 - 10. The environment beat the profile file, which said 5. The ladder now has all four rungs the
picture showed: the command line, the environment, the profile file, and the base file.

**Step 2: a key, the way many tutorials write it.** A payment key is a **secret**. Lunchbox needs it, so the first idea is to
take it from the environment, with a placeholder in the base file. Like `lunchbox.discount`, the key gets a record of its own:

::: piece Piece 39: the payment key, first try
::: try
goal: Add a record `PaymentSettings` with the field `key` (it must not be blank), a bean `PaymentClient` that prints a line when it starts, and the line `payment.key=${PAYMENT_KEY}` in `application.properties`. Start the jar with no `PAYMENT_KEY`, and then with one.
expect: With the variable, the client starts. Look at the line it prints, and at what happens with no variable.
hint: `PaymentSettings` is `LunchboxSettings` again: `@ConfigurationProperties("payment")`, `@Validated`, and `@NotBlank String key`.
hint: `PaymentClient` is a `@Component` whose constructor takes the `PaymentSettings` and prints it. The real calls to the payment company come in chapter 14.
hint: `${PAYMENT_KEY}` is a placeholder: Spring fills the hole with the environment variable of that name.
:::

::: code code/ch7/s4/src/main/resources/application.properties title=application.properties from=code/ch7/s3/src/main/resources/application.properties
:::

::: code code/ch7/s4/src/main/java/com/example/lunchbox/PaymentSettings.java title=PaymentSettings.java
:::

::: code code/ch7/s4/src/main/java/com/example/lunchbox/PaymentClient.java title=PaymentClient.java
:::

::: steps
`payment.key=${PAYMENT_KEY}` | The file does not hold the key. It holds a hole, `${PAYMENT_KEY}`, which Spring fills with the value of the setting called `PAYMENT_KEY`. An environment variable with exactly that name is such a setting.
`@ConfigurationProperties("payment")` | As in 7.2: the settings whose names start with `payment.`. The component `key` is matched with `payment.key`.
`@NotBlank String key` | A rule from chapter 4: not empty, and not only spaces.
`PaymentClient(PaymentSettings settings)` | A bean that asks for the record. In chapter 14 it will use the key to call the payment company. For now it only prints a line.
`"Payment client ready with " + settings` | Joining text and an object makes Java turn the object into text. A record's text is `Name[field=value]`, as in chapter 4.
:::
:::

Run it with no `PAYMENT_KEY` at all. The rule `@NotBlank` should refuse to start:

::: run ch7-s4-package show=steps
:::

::: run ch7-s4-missing show=server from="Payment client ready" cut=2 label1="Terminal 1 · no PAYMENT_KEY"
:::

It starts. The key it holds is the *text* `${PAYMENT_KEY}`. When Spring fills a record, a hole that it cannot fill is left as it is,
and the text `${PAYMENT_KEY}` is not blank. So the rule is satisfied, and Lunchbox is running with a key that the payment company
would refuse on the first payment, at lunch time.

An `@Value` is different, and you can try it. Start from the code of Piece 36 and delete the line `lunchbox.discount=0` from
`application.properties`. Build and start the jar. An `@Value` with a missing name stops the start, and the log says
`Could not resolve placeholder`. (This book's runs do not show it, so look at it on your computer.)

Now run it with the key set. The value is made up, and it is obvious that it is made up:

::: run ch7-s4-leak show=server from="Payment client ready" cut=2 label1="Terminal 1 · PAYMENT_KEY=pay_test_FAKE_0000"
:::

It works, and there is a second problem in the same line: the key is **in the log**. A record's `toString` prints every field. A
log is copied, searched, and sent to other computers. A real key printed here would now be in every place that logs go.

**Step 3: fix both.** Two changes fix the two problems. (A third, a test key for the laptop, comes in Piece 40.) First, take the line out of the file. The name `payment.key` is already matched by the
environment variable `PAYMENT_KEY`, by the rule of 7.1 (capitals, an underscore for the dot). The file does not need to mention
the key at all. If no rung has a value, the record gets none, and `@NotBlank` refuses it. Second, give the record a `toString` that does
not print the key:

One new Java mark is needed. Java writes a `toString` for every record, and it prints every field. You may write your own
`toString` inside the record, and yours replaces the one that Java wrote. The mark `@Override` goes just above such a method. It
tells the compiler: this method replaces one that already exists. If there is none to replace, for example because of a
misspelt name, the compiler reports an error, and does not quietly make a new method that nobody calls.

::: piece Piece 40: the key is in no file, and not in the log
::: try
goal: Remove the `payment.key` line from `application.properties`. Give `PaymentSettings` a `toString` that hides the key. Add a fake test key to the `dev` profile. Start with the variable, with none, with an empty one, and with the profile `dev`.
expect: With the variable, the client starts and the line shows no key. With none, or an empty one, Lunchbox does not start. With the profile `dev`, it starts with no variable.
hint: A record already has a `toString`. You can write your own in the record, and then yours is used.
hint: The method is `public String toString()`, and it returns the text to show. Return one that has `****` where the key was.
hint: In the `dev` profile file add `payment.key=` and a made-up value. Never a real one.
:::

::: code code/ch7/s5/src/main/java/com/example/lunchbox/PaymentSettings.java title=PaymentSettings.java from=code/ch7/s4/src/main/java/com/example/lunchbox/PaymentSettings.java
:::

::: code code/ch7/s5/src/main/resources/application.properties title=application.properties from=code/ch7/s4/src/main/resources/application.properties
:::

::: code code/ch7/s5/src/main/resources/application-dev.properties title=application-dev.properties from=code/ch7/s3/src/main/resources/application-dev.properties
:::

::: steps
`@Override` | **New**, as explained just above: this `toString` replaces the one that Java wrote for the record (chapter 4).
`public String toString()` | The method that Java calls when it needs text for the record: here, in the `+` of `PaymentClient`.
`"PaymentSettings[key=****]"` | The text keeps the shape that a record has, and shows four stars where the key was. It does not use the field at all, so there is nothing to leak.
`payment.key=pay_test_FAKE_0000` | In the `dev` file: a made-up key for the laptop, so that nobody needs the variable to develop. A payment company usually offers test keys for this: they cannot take real money. It must never be a key that can.
`application.properties` | The `payment.key` line is gone from it. The key is in no file of the base. Three files changed in all: `PaymentSettings`, `application.properties` and `application-dev.properties`.
:::
:::

Build it, and run with the variable set:

::: run ch7-s5-package show=steps
:::

::: run ch7-s5-masked show=server from="Payment client ready" cut=2 label1="Terminal 1 · PAYMENT_KEY=pay_test_FAKE_0000"
:::

The key reached the program, because the program started: `@NotBlank` passed. The log shows four stars, not the key. Now the
case that a placeholder hid, with no variable at all:

::: run ch7-s5-missing show=server from="APPLICATION FAILED TO START" label1="Terminal 1 · no PAYMENT_KEY"
:::

Lunchbox refuses to start, and the message names the setting, `payment.key`. A missing key is found at start, by the person
who starts the jar, and not by the first student who pays.

::: analogy
A school timetable with an exam-week sheet clipped on top. Where the exam sheet has a slot, it replaces the normal slot.
Where the exam sheet has nothing, the normal slot stays. A profile file is the exam sheet, and `application.properties` is the
normal timetable. A secret is the key to the staff room: it is not written on any timetable. It is held by the person who opens the door.
**Where it stops being true:** a timetable sheet replaces whole days. A profile file replaces single settings, one name at a time.
:::
:::

::: names
::: define profile
term: Profile
plain: A name for a situation, such as `dev` or `exam-week`. When a profile is switched on, Spring also reads `application-<name>.properties`. Its values sit above those of `application.properties` and below those of the environment and the command line.
textbook: A Spring profile is a named logical group of configuration that is registered only when the profile is active. Profile-specific property files are loaded in addition to the default file and override it.
letters: Switched on with the property `spring.profiles.active`, which can be given on the command line or in the environment: `--spring.profiles.active=dev` or `SPRING_PROFILES_ACTIVE=dev`.
confused: Not a user's profile page. Not a Maven profile, which belongs to the build, and is chosen when the jar is made, not when it runs.
:::

::: define secret
term: Secret
plain: A value that must stay private because it lets someone act as you: a password, a payment key, an access key. It is kept out of the code, out of every file that goes into Git, and out of the log.
textbook: A secret is private material, such as a password, token or API key, that proves to another system who the program is. It is stored and delivered separately from source code and ordinary configuration, and it is rotated, that is replaced, when it is exposed.
letters: A key for an API is sometimes called an "API key". "Rotate" means to ask for a new one and stop using the old one.
confused: Not the same as every private setting: the discount is not a secret, and anyone may read it. The test is: what could someone do with this value if they had it?
:::

::: define placeholder
term: Placeholder
plain: A hole in a text, written `${name}`. When Spring reads the text, it fills the hole with the value of the setting called `name`. The `@Value("${lunchbox.discount}")` of 7.1 is one, and so is `${PAYMENT_KEY}` in Piece 39.
textbook: A property placeholder is a `${name}` token in a property value or annotation attribute that is resolved against the `Environment`. Whether a name that cannot be found is an error depends on where the placeholder is read.
confused: Not proof that a value exists. A placeholder with nothing behind the name is not guaranteed to fail: Piece 39 left the text in place.
:::
:::

::: watch
How Spring finds the discount when the profile `exam-week` is on, and the environment and command line say nothing.

::: seq title="Profile exam-week is on"
lanes: Spring | application-exam-week.properties | application.properties
Spring -> application-exam-week.properties: lunchbox.discount? // The profile file is above the base file.
application-exam-week.properties -> Spring: 5 // It has the name. The search stops.
@ application.properties: not asked // It says 0, but it is below.
:::
:::

::: why
**Why a second file, and not a copy of the whole file for each situation?** Three copies of one file slowly become different. The next
person who changes the database name in one of them forgets the other two. The base file holds what is true everywhere, once. A
profile file holds only what differs, and a line that it does not have is still found in the base file below it.

**Why is the profile file above the base file and below the environment?** The same rule as in 7.1: the more specific place goes
higher. A profile is a decision about a *kind* of run (every start in exam week). The environment is a decision about one
computer. The base file is true for every run of this jar.

**Why is a key never put in a file?** A jar is a zip file, and anyone who has the jar can open it and read the file inside. A
file in Git is worse: Git keeps every earlier version of every file. A key that was committed once stays in the history, even
after the file is changed, and everyone who ever copied the repository has it. The only repair is to ask the company for
a new key and stop using the old one. So the value must be somewhere that is neither a jar nor Git: the environment of the running program,
which the person who starts the program on the server sets. The *name* `payment.key` is no secret, so it may appear in the code.

**Why must a missing key stop the start?** A program with no key still runs, and it looks as if all is well. The first sign of
trouble would be a payment that fails at lunch time. A refusal at start is an early, visible and cheap failure, and Piece 39 showed
the one that gives no sign.

**Why hide the key in `toString`?** Logs travel: they are searched, copied into tickets, and sent to other systems (chapter 12).
A key that is printed into a log is in a file again.
:::

::: worked kind=profile-files title="Which discount does Lunchbox use?"
**Question.** `application.properties` says `lunchbox.discount=0`. `application-exam-week.properties` says `lunchbox.discount=5`.
`application-dev.properties` has no discount line. The jar is started with `--spring.profiles.active=dev`, and the environment has
no discount. Which discount does Lunchbox use?

::: steps
Command line: it has only the profile, no discount. No answer. | Only the name `lunchbox.discount` counts. The word about the profile is a different setting.
Environment: no discount. No answer. | Skipped, as in 7.1.
Profile files: the profile `dev` is on, so `application-dev.properties` is read. It has no `lunchbox.discount`. No answer. The file for `exam-week` is not read at all, because that profile is off. | A profile file counts only when its profile is on, and only for the names it contains.
Base file: `lunchbox.discount=0`. It has the name. | The last rung is the file inside the jar.
**Final:** 0. |
:::
:::

::: worked kind=safe-to-commit title="Is this line safe to put in Git?"
**Question.** For each line, say if it may be committed: (a) `lunchbox.discount=5`, (b) `payment.key=pay_live_9Zk3_FAKE_NOT_REAL`,
which you must imagine is the real live key of the canteen (ours is a fake on purpose), (c) `payment.key=pay_test_FAKE_0000`, a made-up test key from the payment company's sandbox.

::: steps
Ask of each value: what could a stranger do with it? | A secret is defined by what its value allows, and not by its name.
(a) The discount: a stranger learns that exam week costs 5 less. Nothing else. Safe. | It is a setting that anyone may read.
(b) Imagined as a live key: a stranger could take money, or read orders, as Lunchbox. It is a secret. Not safe, in any file, ever. | Git keeps it for ever, even if it is deleted in the next commit.
(c) A made-up sandbox key: it cannot take real money. Safe, and useful in a `dev` file. | A test value is not a secret. Check that it is a test key, and not a live one with a made-up look.
**Final:** (a) safe, (b) not safe, (c) safe. |
:::
:::

::: turn
::: q type=choice kind=profile-files
q: `application.properties` says `lunchbox.discount=0`. `application-exam-week.properties` says `lunchbox.discount=5`. The jar is started with `SPRING_PROFILES_ACTIVE=exam-week` and `--lunchbox.discount=2`. What discount does Lunchbox use?
choice: 0
choice: 2
choice: 5
answer: 2
mistake: 3 => That is the profile file's value. The command line is a higher rung and it has the name too.
mistake: 1 => That is the base file's value. Two rungs above it have the name.
hint: Which rung is the highest that has `lunchbox.discount`?
hint: The profile is on, but the command line is above every file.
solution: The command line has `lunchbox.discount=2`. It is the top rung, so its value, **2**, is used. Neither file is looked at for this name.
:::

::: q type=choice kind=profile-files
q: `application.properties` says `lunchbox.discount=0` and `spring.datasource.username=sa`. `application-exam-week.properties` has only `lunchbox.discount=5`. The jar is started with the profile `exam-week` and nothing else. What does Lunchbox use for the database user name?
choice: `sa`, from the base file.
choice: Nothing: the profile file replaces the whole base file.
choice: Lunchbox does not start, because the profile file has no user name.
answer: 1
mistake: 2 => A profile file replaces only the names that it contains. The base file is still read, for every other name.
mistake: 3 => A profile file does not have to repeat the base file. A name it does not have is found one rung down.
hint: Does the profile file have the name `spring.datasource.username`?
hint: If a rung has no answer, Spring goes down to the next one.
solution: The profile file has no `spring.datasource.username`, so Spring goes down to the base file and finds `sa`. The answer is **`sa`**.
:::

::: q type=choice kind=safe-to-commit
q: Which of these lines may go into a file in Git? Imagine that a key that starts with `pay_live_` is a real live key of the canteen. The keys here are fake on purpose.
choice: `payment.key=pay_live_Q7x2_FAKE_NOT_REAL`
choice: `lunchbox.discount=5`
choice: A log line that shows `PaymentSettings[key=pay_live_Q7x2_FAKE_NOT_REAL]`
answer: 2
mistake: 1 => This is the live key. Git keeps every version for ever, so deleting the line later does not undo it.
mistake: 3 => A log is a file too. A live key that is printed in one is as exposed as a key in the code.
hint: For each line, ask what a stranger could do with the value.
hint: Only one of the three lets a stranger do nothing harmful.
solution: A discount is a setting that anyone may read. A live key, in a file or in a log, lets a stranger act as the canteen. Only **`lunchbox.discount=5`** is safe.
:::
:::

::: change
**The laptop needs no variable.** On your laptop you should not have to set a key to run Lunchbox. The `dev` file now has a made-up test
key. Start the jar with the profile `dev`, and no `PAYMENT_KEY`:

::: run ch7-s5-dev show=server from="Payment client ready" cut=2 label1="Terminal 1 · --spring.profiles.active=dev, no PAYMENT_KEY"
:::

It starts. The profile file is rung 3, and it has the name `payment.key`. No environment variable is needed. The same jar with no profile
needs the variable, as the run above showed.
:::

::: wrong
::: trap
**A profile name with a wrong letter is accepted.** Someone types `exam-weak`:

::: run ch7-s3-typo show=server from="The following" cut=2 label1="Terminal 1 · --spring.profiles.active=exam-weak"
:::

::: run ch7-s3-typo show=steps label2="Terminal 2 · you"
:::

Spring switches on a profile with that name, finds no file for it, and continues. The prices are the normal ones. There is no
error. Look at the "profile is active" line, and then at the menu, every time.
:::

::: trap
**An empty variable is not a missing variable.** A script sets `PAYMENT_KEY=` with nothing after the equals sign, because
the real value was not filled in:

::: run ch7-s5-blank show=server from="APPLICATION FAILED TO START" label1="Terminal 1 · PAYMENT_KEY= (empty)"
:::

The variable is present, so `Value` is not `null` but empty, and `@NotBlank` refuses it. This is the reason for `@NotBlank`
and not only a check that the name exists.
:::
:::

::: real
In your own copy, make Pieces 38 to 40. Run the jar in these ways, and before each run, write what you expect to see in the menu
or in the log: no profile; `exam-week`; `dev`; `exam-week` with `LUNCHBOX_DISCOUNT=10`; no key; the fake key in the variable. Then
run `git status` before every commit and read the list: no file in it may hold a key. If you ever keep keys in a file on your
laptop, put its name in `.gitignore` *before* the file exists, or Git may already know about it.
:::

::: hood Other ways to choose and to hide
From Spring Boot's documentation (not run here, so check them for your version). `spring.profiles.active` may list several
profiles, separated by commas, and files of later profiles override earlier ones. An annotation `@Profile("dev")` on a bean makes
the bean exist only when that profile is on, as the two price plugs of chapter 3 could have been chosen. A profile can also be
chosen with a plain Java option, `-Dspring.profiles.active=dev`.

An environment variable is not a perfect hiding place: other programs of the same user can read it, and some tools print the whole
environment when a program crashes. Larger systems keep secrets in a separate service that hands them out to the program at start,
often as environment variables or as files that only the program can read (chapter 11). The idea is the same as here: the value is
in no jar and in no Git history, and a person who sets it on the server is the only one who writes it down.
:::

::: keep
- A **profile** is a name for a situation. `application-<name>.properties` is read when the profile is on, and it sits above the base file and below the environment. It needs only the lines that differ.
- A **secret** is a value that lets someone act as you. It is in no file, in no Git history, and in no log: it normally reaches the program through its environment, and a missing one stops the start (`@NotBlank`).
- A **placeholder** `${NAME}` is a hole that Spring fills. In a record's binding, a hole it cannot fill stays as text, and passes the rules, so do not rely on it for a secret.

::: cards
How do you switch on the profile `exam-week`? || `--spring.profiles.active=exam-week` on the command line, or `SPRING_PROFILES_ACTIVE=exam-week` in the environment. Spring then also reads `application-exam-week.properties`.
Which is higher on the ladder: a profile file or the base file? Or the environment? || The environment, then the profile file, then the base file. The command line is above them all.
What must a profile file contain? || Only the lines that differ. A name it does not have is found in the base file.
What is a secret? || A value that lets someone act as you, such as a payment key. Test it by asking what a stranger could do with it.
Where does a payment key live? || Normally in the environment of the running program: in no code, no file in Git, and no log.
Why a custom `toString` on the settings record? || A record prints every field, so the key would go into the log. Your own `toString` prints stars.
:::
:::

## Lab: who gave the bad value?
{id=ch7-lab kind=end}

::: lab Reading the Origin line
**Goal.** A wrong setting has stopped Lunchbox. Use the failure message to find out which rung of the ladder it came from.

**Safety.** The jar of Piece 37, on your own computer. The wrong value, 50, is refused before Lunchbox accepts a single request.

**1. A wrong value from the environment.** Start the jar of Piece 37 with `LUNCHBOX_DISCOUNT=50`, and look only at the four lines of the failure:

::: run ch7-lab-env show=server from="Property: lunchbox.discount" cut=5
:::

**2. The same wrong value from the command line.** This is the run of 7.2, with the same four lines:

::: run ch7-s2-wild show=server from="Property: lunchbox.discount" cut=5
:::

**3. Compare.** In both runs `Property`, `Value` and `Reason` are the same: the name is `lunchbox.discount`, the value is 50, and the
rule `@Max(20)` is broken. Only `Origin` differs. The first run says {= grab("ch7-lab-env", r"Origin: (.*)") =}. The second says
{= grab("ch7-s2-wild", r"Origin: (.*)") =}. The first names the environment variable, with its exact
spelling. The second names the command line. The name that Spring prints is the one on the rung that won, so the line tells
you where to look, even when you have forgotten that you set the variable last week.

**4. Predict, then check.** Put `lunchbox.discount=50` in `application.properties` of your own copy, build, and start with no
other setting. Before you look, write down what you expect `Origin` to say. Then compare with what you see on your computer.

**What you learned:** a failed binding names the property, the value, the rung that gave it, and the broken rule. When a setting
is wrong, read `Origin` first.
:::

## Field study: the change that took a company offline
{id=ch7-field kind=end}

::: field A real outage that began with a change to a network's configuration
**The case.** On 4 October 2021, Facebook, Instagram and WhatsApp could not be reached by most of the world for several hours.
Facebook's engineers published an account of the cause: [More details about the October 4 outage](https://engineering.fb.com/2021/10/05/networking-infrastructure/outage-details/).
The points below are told again in our own words, from memory of that account. The details are as the report gave them and are
not checked again here.

During routine maintenance, an engineer ran a command to check how much capacity the backbone network had. The command, by
mistake, took down the connections of that network. A tool was meant to stop a command like that before it ran, and a bug in
that tool let it through. With the network down, other computers of the company could no longer reach the data centres, and the
servers that tell the world how to find Facebook's addresses switched themselves off as a safety step. The result was that nothing
could find Facebook at all. People who had to repair it also had trouble entering the buildings and the systems, because their tools
depended on the same network.

**What it shows.** A change to how a system is set up reaches every machine at once, and the check meant to catch a bad
change is itself a program that can be wrong. Lunchbox's version is small: a wrong `lunchbox.discount` reaches every price. The
refusal at start (7.2) is a check that stands *in* the program, and it is still only one check.

**How would I build this?** Questions, not answers:

1. Lunchbox refuses a discount above 20. Name one wrong setting that this rule does not catch (hint: the typos of 7.1 and 7.3), and say what second check could.
2. The rule `@Max(20)` is in the code. If the canteen wants a limit of 25, a new build is needed. Is that a good place for the rule? What would you lose by moving it into a setting?
3. A setting is changed on all servers at the same moment, and it is wrong. How would you apply a change to one server first? (Chapter 11.)
:::

## Your piece of Lunchbox
{id=ch7-project kind=end}

::: project Lunchbox 0.7: one jar, many places
**What you have now:** the discount is the setting `lunchbox.discount`, read into a record that refuses values outside 0 to 20. The
profiles `dev` and `exam-week` choose a throw-away database, the SQL log, or the discount. The payment key normally reaches Lunchbox
through the environment variable `PAYMENT_KEY`, a missing or empty key stops the start, and the log never shows it.

**Finish it:**

1. Add a second setting, `lunchbox.canteen`, to `LunchboxSettings`: a `String` that must not be blank, with the value `Main canteen` in `application.properties`. Add `GET /about` that answers it. Start with `--lunchbox.canteen=` (nothing after the equals sign), and write down which of the four lines of the message tells you what is wrong.
2. Chapter 6 left the database address typed in the base file. Add a profile `prod`: its file `application-prod.properties` holds `spring.datasource.url=jdbc:h2:file:./data/lunchbox`, and `data/` goes into `.gitignore`. Start with `prod`, place an order, restart, and check that the order is still there.
3. Break it on purpose. Take `@Validated` off `LunchboxSettings`, start with `--lunchbox.discount=50`, and write down what the menu shows. Put it back, and write the difference in two lines.
4. Search your project for a secret: look in every file for the word `key` and for the text `pay_`. Run `git status` and read the list of files that are about to be added. Then say in one sentence where the payment key is kept.

**Done when:** `--spring.profiles.active=exam-week` changes the prices with no build; a discount of 50 stops the start; no key means no start; the log shows `****` and no key; and no file in your project has a key.

**Still wrong:** a setting changes only when the jar is started again (7.1); the key sits in the environment, where other programs of the same user can read it (chapter 11 keeps secrets in a separate store); anyone may read and cancel any order (chapter 9); no test checks that a wrong setting stops the start (chapter 10); nothing yet tells the canteen which profile is on, except the log (chapter 12).
:::

## The whole picture
{id=ch7-whole kind=end}

::: whole
Lunchbox's exam-week prices needed a new build as long as the prices were typed in the code. A program that must behave differently in different places keeps what differs outside the jar, in
**properties**: named settings, each a name and a value, such as `lunchbox.discount=5`. The value is text, and Spring converts it to the type that the code asks for.
A property may be given in several places. The operating system gives each program its **environment variables**, named values that the program inherits from the process that started it, written in capital letters with underscores, so that `LUNCHBOX_DISCOUNT` is read as `lunchbox.discount`. The command line gives words of the form `--name=value`.
Each such place is a **property source**, and Spring keeps them in a fixed order, so that when more than one has a name, the first one answers. From the top the order we ran is: the command line, the environment, the profile file, and `application.properties` inside the jar. The same jar, built once, then runs with different numbers.

Writing an `@Value` in each class repeats the name as a string, and cannot check a range. A **configuration properties class**, here a record marked `@ConfigurationProperties("lunchbox")`, has one field for each setting. Spring Boot's
**binding** fills it at start: it matches names by prefix and field, converts each text to the field's type, and, because the record is `@Validated`, checks the rules on it. A value that cannot be converted or breaks a rule stops the start with a message that names the property, the value, the origin and the reason. A name that matches no field is ignored.

A **profile** is a named group of configuration. When a profile is active, Spring reads `application-<profile>.properties` in addition to the base file, and its values sit above the base file and below the environment. The profile is switched on with the property `spring.profiles.active`, so it can be given on the command line or in the environment. A profile file holds only the differences.

A **secret** is a value that lets its holder act as you, such as a payment key. It is kept out of the code, out of every file that is committed, because a repository keeps every version, and out of the log. It reaches the program through the environment of the running process. A **placeholder**, a `${NAME}` hole in a property that Spring fills from another property, looks like a way to do this, but when a record is bound, a hole that cannot be filled stays as text, and a rule such as `@NotBlank` is satisfied by it. Without the placeholder, the name `payment.key` is matched by `PAYMENT_KEY`, a missing or blank value is refused at start, and the record's own `toString` keeps the key out of the log.

The result is Lunchbox 0.7: one jar, started in exam week with `--spring.profiles.active=exam-week`, shows the discounted prices with no new build. It refuses to start with a discount of 50 or with no payment key.
:::

## Reference
{id=ch7-ref kind=end}

::: reference Chapter 7, for looking up
**The ladder** (the first rung that has the name wins)

| Rung | Written as | For `lunchbox.discount` |
|---|---|---|
| 1 command line | `--name=value` after the jar name | `--lunchbox.discount=5` |
| 2 environment variable | capitals, `_` for each dot | `LUNCHBOX_DISCOUNT=5` |
| 3 profile file | `application-<profile>.properties`, profile on | `lunchbox.discount=5` in `application-exam-week.properties` |
| 4 base file | `application.properties` in the jar | `lunchbox.discount=0` |

**Setting an environment variable for one start**

| Shell | Command |
|---|---|
| Git Bash | `LUNCHBOX_DISCOUNT=5 java -jar target/lunchbox-0.0.1-SNAPSHOT.jar` |
| PowerShell | `$env:LUNCHBOX_DISCOUNT = "5"; java -jar target\lunchbox-0.0.1-SNAPSHOT.jar`, then `Remove-Item Env:LUNCHBOX_DISCOUNT` |

**Spring**

| Name | Put it on | Meaning |
|---|---|---|
| `@Value("${name}")` | a constructor parameter | fill it from the setting `name` |
| `@ConfigurationProperties("prefix")` | a record | fill it from the settings that start with `prefix.` |
| `@ConfigurationPropertiesScan` | the application class | find those records and make them beans |
| `@Validated` | the settings record | check its rules when it is filled |
| `@Min(0)` `@Max(20)` `@NotBlank` | a component | the rules of chapter 4, here on a setting |
| `@Override` | a method | this method replaces one the type already has |

**Properties**

| Property | Meaning |
|---|---|
| `spring.profiles.active=dev` | switch on a profile (on the command line, or `SPRING_PROFILES_ACTIVE` in the environment) |
| `lunchbox.discount=5` | the discount, in rupees, off every dish (0 to 20) |
| `payment.key` | the payment key: set by `PAYMENT_KEY`, never in a file |

**Failure messages**

| You see | Meaning | Fix |
|---|---|---|
| `Property: lunchbox.discount … Reason: must be less than or equal to 20` | a rule of the record is broken | read `Origin`, and fix the value there |
| `failed to convert java.lang.String to … int` | the text is not a whole number | give digits only |
| `Property: payment.key Value: "null" … must not be blank` | no rung has a key | set `PAYMENT_KEY` |
| `Property: payment.key Value: "" …` | the variable is set, and empty | give it a value |
| `bash: line 1: lunchbox.discount=5: command not found` | a dot in an environment variable name | write `LUNCHBOX_DISCOUNT=5` |
| no message, and nothing changes | a misspelt name, or a misspelt profile | look at the menu and at the "profile is active" line |
:::

## Practice paper
{id=ch7-paper kind=end}

::: paper Chapter 7 · 30 marks · 45 minutes
**Q1. (5 marks)** Lunchbox is started with `LUNCHBOX_DISCOUNT=10 java -jar lunchbox.jar --lunchbox.discount=3`. The file inside the jar says `lunchbox.discount=0`. Which discount does Lunchbox use? Give the order of the three places, and say why the file is last.

::: fold Model answer and marking
3 (1). The order from the top is: the command line, the environment, the file in the jar (2). The command line has the name, so the search stops there (1). The file is last because it is the same for everyone who has the jar, so it is the default, and a more specific place must be able to replace it (1).
:::

**Q2. (4 marks)** With the discount at 5, an order has 3 Vada (25 rupees) and 2 Dosa (40 rupees). Work out the total.

::: fold Model answer and marking
Vada after the discount: 25 - 5 = {= 25-5 =} (1). Dosa: 40 - 5 = {= 40-5 =} (1). Lines: 3 × {= 25-5 =} = {= 3*(25-5) =} and 2 × {= 40-5 =} = {= 2*(40-5) =} (1). Total {= 3*(25-5)+2*(40-5) =} rupees (1).
:::

**Q3. (6 marks)** Write a record `SeatSettings` for settings with the prefix `canteen`, with one component `seats` that must be between 10 and 600. Say what happens at start if `--canteen.seats=700` is given, and what happens if `--canteen.seats=lots` is given.

::: fold Model answer and marking
`@ConfigurationProperties("canteen") @Validated public record SeatSettings(@Min(10) @Max(600) int seats) {}` (3: the prefix, `@Validated`, the two rules on the component). With 700 the rule `@Max(600)` is broken and the program does not start (1). With `lots` the text cannot be converted to an `int`, so it does not start either (1). Both messages say the property, the value and where it came from (1).
:::

**Q4. (5 marks)** Lunchbox must use the profile `exam-week` for a week. Say two ways to switch it on without changing the jar. Say what the file for the profile is called, and what it must contain.

::: fold Model answer and marking
`--spring.profiles.active=exam-week` on the command line (1), or `SPRING_PROFILES_ACTIVE=exam-week` in the environment (1). The file is `application-exam-week.properties` (1). It needs only the lines that differ from the base file, such as `lunchbox.discount=5` (1), because any name it does not have is still found in `application.properties` (1).
:::

**Q5. (5 marks)** A classmate commits `payment.key=pay_live_…` (a real key) to the school's Git repository, and then takes the line out in the next commit. Is the key safe now? Say why, say what must be done, and say where the key should have been.

::: fold Model answer and marking
No (1). Git keeps every earlier version of every file, so the key is still in the history, and everyone who copied the repository has it (2). The key must be replaced: ask the payment company for a new one, and stop using the old one (1). It should have been in the environment of the running program, set by whoever starts it (1).
:::

**Q6. (5 marks)** A tutorial writes `payment.key=${PAYMENT_KEY}` in `application.properties` and `@NotBlank String key` in the settings record. Lunchbox is started with no `PAYMENT_KEY`. What happens, why, and what is the fix?

::: fold Model answer and marking
Lunchbox starts (1). The binder leaves a hole that it cannot fill as text, so the key is the text `${PAYMENT_KEY}` (2), which is not blank, so `@NotBlank` is satisfied (1). The fix is to remove the line from the file: the environment variable `PAYMENT_KEY` is matched to `payment.key` by name, and with no value the rule refuses to start (1).
:::
:::

## Cheat sheet
{id=ch7-cheat kind=end}

::: cheat Chapter 7 on one page
**The picture:** a ladder. For one setting name Spring looks from the top rung down, and the first rung that has it answers. From
the top: command line `--name=value`, environment variable `NAME_WITH_UNDERSCORES`, profile file `application-<profile>.properties`, base file `application.properties`.

**Read a setting:** one value: `@Value("${lunchbox.discount}")` on a constructor parameter. Many: a record with
`@ConfigurationProperties("lunchbox")` and `@Validated`, and `@ConfigurationPropertiesScan` on the application class. Rules are
the ones of chapter 4: `@Min`, `@Max`, `@NotBlank`.

**Switch on a profile:** `--spring.profiles.active=exam-week` or `SPRING_PROFILES_ACTIVE=exam-week`. The profile file has only the
lines that differ.

**Environment variable for one start:** Git Bash `NAME=value java -jar app.jar`. PowerShell `$env:NAME = "value"; java -jar app.jar`, then
`Remove-Item Env:NAME`.

**Secrets:** `payment.key` is filled by `PAYMENT_KEY`. In no code, no file in Git, no log. Fake test key in `dev` only. Hide it in `toString`.
A key that was committed must be replaced.

**Never:** put `${PAYMENT_KEY}` in a file and trust it to fail when empty. Print a record that holds a secret. Think that a value
set later beats a value set earlier: only the rung counts.

**Traps seen:** a misspelt environment name is ignored with no message; a misspelt profile name is ignored with no message; a dot in a
shell variable name is `command not found`; `PAYMENT_KEY=` (empty) is present but blank; the settings are read at start, so a change
needs a restart.
:::
