+++
num = 6
title = "Remembering things"
promise = "After this chapter you can keep Lunchbox's orders in a database table that is still there after a restart. You can write the SQL by hand, send it from Java with JdbcClient, let Spring Data write the simple SQL for you, and use a transaction so that an order is saved completely or not at all."
time = "90 minutes"
+++

::: open
**The story so far.** Lunchbox 0.5 takes an order, lists the orders, finds one and cancels one. But the orders live in a
`Map` inside the program. A `Map` lives in memory, and memory is emptied when the program stops. Restart Lunchbox for an
update, and every order placed so far is gone. The canteen would have to ask 600 students to order again.

This chapter gives Lunchbox a memory that stays: a database on disk. It does this in three steps. First you write the
instructions to the database by hand. Then Lunchbox sends them for you. Then Spring Data writes the simple ones.

**The one picture of this chapter: a register.** A school register is a page with lines drawn on it. Each column has a heading. Each
student has one row. Lunchbox's orders fit the same page: one row for each order, one column for each fact about it.
The database keeps this page in a file. The program can stop; the page stays.

::: svg caption="The table orders. Each row is one order. Each column is one fact. The id column is the primary key: no two rows have the same id."
<svg viewBox="0 0 360 250" role="img" aria-label="A table named orders with three columns, id, student and total, and four rows: 101 Asha 100, 102 Ravi 50, 103 Meera 70, 104 Asha 40. The id column is marked as the primary key. Below it: a row is one order, a column is one fact, and no two rows share an id.">
<g font-size="12">
<text x="8" y="18" font-weight="800" class="mono">orders</text>
<rect x="8" y="26" width="70" height="28" rx="6" fill="#ffe066" stroke="#141414" stroke-width="2.5"/>
<text x="43" y="45" text-anchor="middle" font-weight="800" style="fill:#141414">id</text>
<rect x="82" y="26" width="150" height="28" rx="6" fill="#ffe066" stroke="#141414" stroke-width="2.5"/>
<text x="157" y="45" text-anchor="middle" font-weight="800" style="fill:#141414">student</text>
<rect x="236" y="26" width="116" height="28" rx="6" fill="#ffe066" stroke="#141414" stroke-width="2.5"/>
<text x="294" y="45" text-anchor="middle" font-weight="800" style="fill:#141414">total</text>
<rect x="8" y="58" width="70" height="28" rx="6" fill="#63e6be" stroke="#141414" stroke-width="2.5"/>
<text x="43" y="77" text-anchor="middle" style="fill:#141414">101</text>
<rect x="82" y="58" width="150" height="28" rx="6" fill="#fff" stroke="#141414" stroke-width="2.5"/>
<text x="157" y="77" text-anchor="middle" style="fill:#141414">Asha</text>
<rect x="236" y="58" width="116" height="28" rx="6" fill="#fff" stroke="#141414" stroke-width="2.5"/>
<text x="294" y="77" text-anchor="middle" style="fill:#141414">100</text>
<rect x="8" y="90" width="70" height="28" rx="6" fill="#63e6be" stroke="#141414" stroke-width="2.5"/>
<text x="43" y="109" text-anchor="middle" style="fill:#141414">102</text>
<rect x="82" y="90" width="150" height="28" rx="6" fill="#fff" stroke="#141414" stroke-width="2.5"/>
<text x="157" y="109" text-anchor="middle" style="fill:#141414">Ravi</text>
<rect x="236" y="90" width="116" height="28" rx="6" fill="#fff" stroke="#141414" stroke-width="2.5"/>
<text x="294" y="109" text-anchor="middle" style="fill:#141414">50</text>
<rect x="8" y="122" width="70" height="28" rx="6" fill="#63e6be" stroke="#141414" stroke-width="2.5"/>
<text x="43" y="141" text-anchor="middle" style="fill:#141414">103</text>
<rect x="82" y="122" width="150" height="28" rx="6" fill="#fff" stroke="#141414" stroke-width="2.5"/>
<text x="157" y="141" text-anchor="middle" style="fill:#141414">Meera</text>
<rect x="236" y="122" width="116" height="28" rx="6" fill="#fff" stroke="#141414" stroke-width="2.5"/>
<text x="294" y="141" text-anchor="middle" style="fill:#141414">70</text>
<rect x="8" y="154" width="70" height="28" rx="6" fill="#63e6be" stroke="#141414" stroke-width="2.5"/>
<text x="43" y="173" text-anchor="middle" style="fill:#141414">104</text>
<rect x="82" y="154" width="150" height="28" rx="6" fill="#fff" stroke="#141414" stroke-width="2.5"/>
<text x="157" y="173" text-anchor="middle" style="fill:#141414">Asha</text>
<rect x="236" y="154" width="116" height="28" rx="6" fill="#fff" stroke="#141414" stroke-width="2.5"/>
<text x="294" y="173" text-anchor="middle" style="fill:#141414">40</text>
<text x="8" y="206" font-size="12">One row = one order. One column = one fact.</text>
<text x="8" y="226" font-size="12">Green: the primary key. No two rows share it.</text>
<text x="8" y="244" font-size="12">6.1 reads and writes the page. 6.2 and 6.3 let Lunchbox do it.</text>
</g>
</svg>
:::

A note on words. In this chapter, "row" always means one row of a database table, and "column" one column of it. A Java
`record` is still a record; it is never called a row.

::: readiness
What happens to the orders in a Java `Map` when the program stops? || They are lost, because a map lives in memory. 6.1 starts with a place that stays. || table
Can you say what `SELECT id FROM orders WHERE student = 'Asha'` gives back? || The id of every row whose student is Asha. If you are not sure, read 6.1. || table
After a restart, what number does a counter kept in memory start from, and who should hand out order numbers instead? || From its first value again, since it forgot. The table should (6.2). || jdbc
If a method writes twice and the second write fails, what happens to the first write? || Without a transaction, it stays. With one, it is undone (6.3). || transaction
:::
:::

## 6.1 A table is a register
{id=table teaches=table,sql,primary-key needs=record,json,list,map time=25}

::: already
Can you write `CREATE TABLE`, `INSERT` and `SELECT … WHERE` for a table of orders, and say why two rows may not share a
primary key? Then [skip to 6.2](#jdbc).
:::

::: question
Lunchbox is restarted for an update, and every order placed so far is gone. Where can an order be kept so that it is still
there when the program starts again? And how can the canteen ask for "all of Asha's orders" without writing a loop?
:::

::: breath
Keep the orders on a page with lines drawn on it, in a file on disk: one row for each order, one column for each fact. You write to the
page and read from it with short instructions, and the file stays when the program stops.
:::

::: build
**Step 1: why not a text file?** Lunchbox could add one line per order to a text file. Then it would also have to write
the code that finds Asha's orders, that removes order 102, that keeps two requests from writing at once, and that
survives a power cut in the middle of a write. A **database** is a program that does all of these jobs, and keeps its data
in files on disk. This chapter uses **H2**, a database written in Java. It is one `.jar` file, like any library. You
install nothing.

**Step 2: the page.** The picture at the top of the chapter is the page for Lunchbox. It has three columns: `id`,
`student` and `total`. Each order is one row. The `id` column is special. Its value is different in every row, so an id
always points to exactly one order.

**Step 3: set-up, once.** You need H2 in the project, and a way to talk to it from the terminal. Add two dependencies to
`pom.xml`. The first brings Spring's database tools, which 6.2 uses. The second is H2. `runtime` means "needed when the
program runs, not when it is compiled".

::: code code/ch6/s1/pom.xml title=pom.xml from=code/ch5/s3/pom.xml
:::

Maven can copy a dependency's jar into a folder of your choice. This command puts H2's jar into `target/tools`:

::: run ch6-s1-tools show=steps
:::

::: steps
`./mvnw` | The Maven Wrapper of chapter 2. (On Windows, in Command Prompt or in PowerShell, another terminal that comes with Windows, write `mvnw.cmd`.)
`-q` | Quiet: print only errors. That is why the run above shows no output: when it works, Maven says nothing.
`dependency:copy-dependencies` | A Maven task: copy the jars that the project depends on into a folder.
`-DincludeArtifactIds=h2` | Copy only the library named `h2`. The other jars are left out. (`-D` gives Maven a setting for this one run.)
`-DoutputDirectory=target/tools` | The folder to copy into. Maven makes it if it is not there.
:::

Look in `target/tools`. It now holds one file, whose name starts with `h2-` and ends with `.jar`.

Now a helper file of one line. A file of terminal commands is called a shell script. Save it as `sql.sh` in the project
folder. On Linux or macOS, run `chmod +x sql.sh` once, so that the file may be run. On Windows, use Git Bash (the terminal
that comes with Git for Windows): `./sql.sh` works there as written, with no `chmod`. In Command Prompt or PowerShell,
write `bash sql.sh` where this chapter writes `./sql.sh`:

::: code code/ch6/s1/sql.sh title=sql.sh
:::

::: steps
`java -cp "target/tools/*"` | Start Java, and let it use every jar in `target/tools`. `-cp` means "class path": the places where Java looks for classes.
`org.h2.tools.Shell` | A small program inside the H2 jar. It connects to a database, runs the SQL you give it, and prints the answer.
`-url "jdbc:h2:./target/$1"` | Which database to open: the file `target/<name>.mv.db`. `$1` is the first word you type after `./sql.sh`. A new name makes a new, empty database.
`-user sa` | H2's standard user name. There is no password, because the file is on your own computer.
`-sql "$2"` | The SQL to run. `$2` is the second word you type, in double quotes.
:::

**Step 4: five commands.** SQL is written as **statements**: each one is an instruction to the database. Each `./sql.sh`
line below is a terminal command that carries one statement or more. The first command makes the page. Everything after
`orders (` is a list of columns, each with a name and what it holds:

::: run ch6-s1-sql show=steps step=1
:::

`INT` is a whole number. `VARCHAR(60)` is text of at most 60 characters. `NOT NULL` means "a value must be given", the
same `null` as in chapter 5. `PRIMARY KEY` marks the column whose value is different in every row. `Update count: 0`
means that no row has changed: the page is new and empty. (The milliseconds differ on every run.)

The second command adds one row. The values come in the order of the columns, and text is in single quotes:

::: run ch6-s1-sql show=steps step=2
:::

`Update count: 1`: one row was added. The third command carries three statements, separated by `;`: three more rows. The
fourth command reads the whole page back. `*` means "every column":

::: run ch6-s1-sql show=steps step=3
:::

::: run ch6-s1-sql show=steps step=4
:::

Look at what happened between those commands. Each command started the Shell program again, and the program ended after
printing. Yet the table was still there each time. It is in the file `target/register.mv.db`, and not in the memory of any
program. The page stays.

The fifth command asks a smaller question. `WHERE` keeps only the rows for which a condition is true:

::: run ch6-s1-sql show=steps step=5
:::

The answer has {= grab("ch6-s1-sql", r"\((\d+) rows", 4) =} rows, and only the columns asked for. The database did the
searching. There is no loop in your code.

::: analogy
The table is a school register kept in the office, and the Shell is the clerk. You hand over a written instruction
("add Asha, 100") and the clerk writes it in the register. You ask "which rows are Asha's?" and the clerk reads out
those rows.
**Where it stops being true:** a paper register keeps the rows in the order they were written. A table promises no order
at all, unless the statement asks for one (`ORDER BY`, 6.2). And a clerk can be asked in any words; the database
understands only SQL, and refuses everything else with an error.
:::
:::

::: names
::: define table
term: Table
plain: A page of a database with fixed columns, each with a name and a type. Each row holds one thing, here one order.
textbook: A table is a named collection of rows, all with the same columns. A column has a name and a data type; a row has one value for each column. A table is stored by the database, not by the program that uses it, so its rows stay when the program stops.
letters: Database books also call a row a *record*. This chapter says only "row", because "record" already means a Java `record`.
confused: Not a Java `Map` or `List`: those live in memory. Not a table drawn in a document or on a web page. A table is also not the whole database: one database holds many tables.
:::

::: define sql
term: SQL
plain: The language you use to talk to a database. A program or a person sends a statement, and the database answers.
textbook: SQL is a declarative language for defining tables (`CREATE TABLE`) and for adding, reading, changing and removing rows (`INSERT`, `SELECT`, `UPDATE`, `DELETE`). A statement says *what* is wanted, not *how* to find it; the database decides how.
letters: *Structured Query Language.*
read: "ess-queue-ell" or "sequel". Both are used.
confused: Not Java. A Java program carries SQL as text, in a `String`, and the database reads it. A typing mistake in that text is found only when the statement runs, not when Java compiles.
:::

::: define primary-key
term: Primary key
plain: The column whose value is different in every row, so that it names exactly one row. The database refuses a second row with the same value.
textbook: A primary key is a column, or a set of columns, whose values uniquely identify each row of a table. It cannot be null. The database checks this on every insert and keeps an index on it, so that a lookup by key is fast.
letters: Often written *PK*.
confused: Not a password and not a secret. It is only the name tag of a row. Also not the same as `WHERE`: a `WHERE` may match many rows, a primary key matches one.
:::
:::

::: watch
The five commands of this section, and a sixth that is refused, as a conversation between the terminal and the table. The
page changes only when a statement changes it.

::: seq title="Five commands and a refusal"
lanes: Terminal | Table orders
Terminal -> Table orders: CREATE TABLE orders (...) // The page is made: three column headings and no rows.
Terminal -> Table orders: INSERT ... VALUES (101, 'Asha', 100) // One row is added at the bottom.
Terminal -> Table orders: three more INSERT statements // Rows 102, 103 and 104.
Terminal -> Table orders: SELECT * FROM orders // Read every row.
Table orders -> Terminal: all four rows // The table is not changed by reading.
Terminal -> Table orders: SELECT ... WHERE student = 'Asha' // Read only the rows where the condition is true.
Table orders -> Terminal: rows 101 and 104 // Two rows come back.
Terminal --x Table orders: INSERT ... VALUES (101, 'Kabir', 25) // Same id as an existing row.
@ Table orders: unchanged // The primary key refused the row.
:::
:::

::: why
**Why a database and not a file of text?** Finding, changing and removing rows, keeping two writers apart, and not
losing data in a crash are hard to write and easy to get wrong. A database has had these jobs written and tested by many
people for many years. Lunchbox only has to send statements.

**Why does `WHERE` not need a loop?** The database does the loop for you, and it can do better than a loop. In chapter 5 a
`List` search looked at about half the items. The primary key of a table has a helper structure, called an **index**. It
is not a `HashMap`, which works out where a key is. It is a *tree*: the ids are kept in order, and each step of the
search rules out most of the rows, like opening a dictionary in the middle and then choosing one half. A lookup by `id`
walks down a few levels and does not read every row. The lab at the end of the chapter counts the rows read.

**Why must the primary key be different in every row?** So that "order 101" means one order. A `DELETE` or a `SELECT`
that names the id must act on that row and no other. If two rows could share an id, "cancel order 101" would be unclear.

**Why `NOT NULL` on `student` and `total`?** An order with no student cannot be packed. Writing the rule in the table means
every program that ever writes to the table is held to it, including programs written next year.

**Why is the table called `orders` and not `order`?** `ORDER` is a word SQL already uses (`ORDER BY`). It is reserved: you
cannot name a table with it. The trap below shows the error. Plural nouns also match the addresses of chapter 5.

**Why single quotes round `'Asha'`?** Text in SQL is in single quotes. A word with no quotes means a column name or a
keyword. `student = Asha` would look for a column called `Asha`.
:::

::: example id=ex-rows kind=row-count title="How big does the register grow?"
var: s = 600 | 1..2000
var: d = 5 | 1..200
var: l = 2 | 1..6
ask: A school has {s} students. Each places one order every school day, and every order has {l} lines. Each order is one row of the table `orders`, and each line is one row of a table `order_lines` (6.3 makes it). After {d} school days, how many rows does `order_lines` hold?
step: One day adds {s} orders, so {s} rows to `orders`. | Each order is one row of `orders`.
step: {d} days add {s} × {d} = {= s*d =} rows to `orders`. | The rows of earlier days stay. A table only grows, unless rows are deleted.
step: Every order has {l} lines, and each line is one row of `order_lines`: {= s*d =} × {l} = {= s*d*l =}. | `order_lines` has one row for every *line*, not one for every order.
final: {= s*d*l =} rows in `order_lines` (and {= s*d =} in `orders`).
practice: A made-up school has **{s} students**. Each places one order every school day, and each order has **{l} lines**. After **{d} school days**, how many rows does `order_lines` hold?
try: s = 50..2000, d = 1..200, l = 1..6
start: s = 40, d = 3, l = 2
answer: s*d*l
mistake: s*d => That is the number of rows in `orders`, one for each order. `order_lines` has one row for each *line* of each order.
mistake: s*l => That is one day's lines. The rows of the earlier days stay in the table, so multiply by the days too.
hint: First count the orders in one day. Then count all the orders after the days.
hint: Each order adds as many rows to `order_lines` as it has lines.
:::

::: worked kind=read-sql title="Which rows does WHERE pick?"
**Question.** The table `orders` has these rows (id, student, total): (101, Asha, 100), (102, Ravi, 50), (103, Meera, 70),
(104, Asha, 40). Which ids does `SELECT id FROM orders WHERE total > 60` give back?

::: steps
Read the condition: `total > 60`. | `WHERE` keeps the rows for which the condition is true.
Test row 101: total 100 is above 60. Keep it. | The condition is checked for each row, one at a time.
Test row 102: total 50 is not above 60. Drop it. | A row that fails is not an error. It is just left out.
Test row 103: total 70 is above 60. Keep it. | Same test.
Test row 104: total 40 is not above 60. Drop it. | Same test.
Read the SELECT list: `id`. Give only that column of the kept rows. | `SELECT` chooses the columns; `WHERE` chooses the rows.
**Final:** the ids 101 and 103. |
:::
:::

::: turn
::: q from=ex-rows
:::

::: q type=choice kind=read-sql
q: The table `orders` has the rows (id, student, total): (101, Asha, 100), (102, Ravi, 50), (103, Meera, 70), (104, Asha, 40). Which ids does `SELECT id FROM orders WHERE student = 'Asha'` give back?
choice: 101 and 104
choice: 102 and 103
choice: 101, 102, 103 and 104
answer: 1
mistake: 3 => That is `SELECT id FROM orders` with no `WHERE`. The condition keeps only some rows.
mistake: 2 => Those are the rows whose student is *not* Asha.
hint: Test the condition on each row, one at a time.
hint: Which two rows have the student Asha?
solution: 101 and 104. Only those two rows have `student = 'Asha'`.
:::

::: q type=choice kind=read-sql
q: A table `orders` has `id` as its primary key and already holds a row with id 101. What happens when you `INSERT` a second row that also has the id 101?
choice: The old row is replaced.
choice: The database refuses the new row with an error, and the table does not change.
choice: The table now holds two rows with id 101.
answer: 2
mistake: 3 => That is what the primary key forbids. A key names exactly one row.
hint: What is the primary key for?
hint: Look at the run in "When it goes wrong".
solution: The database refuses the new row. The primary key must be different in every row.
:::

::: q type=choice kind=read-sql
q: Which statement adds a row for Kabir, with id 105 and total 25, to the table `orders (id, student, total)`?
choice: `INSERT INTO orders VALUES (105, 'Kabir', 25)`
choice: `SELECT 105, 'Kabir', 25 FROM orders`
choice: `CREATE TABLE orders VALUES (105, 'Kabir', 25)`
answer: 1
mistake: 2 => `SELECT` reads rows. It does not add any.
hint: Which statement adds a row?
hint: The values come in the order of the columns, and text is in single quotes.
solution: `INSERT INTO orders VALUES (105, 'Kabir', 25)`. `INSERT` adds a row, `SELECT` reads, `CREATE TABLE` makes a new table.
:::
:::

::: change
**Take a row away.** `DELETE` removes the rows for which the `WHERE` is true. Remove order 102, then read the page again:

::: run ch6-s1-sql show=steps step=7
:::

::: run ch6-s1-sql show=steps step=8
:::

One row removed; {= grab("ch6-s1-sql", r"\((\d+) rows", 7) =} are left. A `DELETE` with no `WHERE` at all removes every row. Always write the `WHERE`
first.
:::

::: wrong
::: trap
**A second row with the same primary key.** Id 101 is already in the table. A new row for Kabir with id 101:

::: run ch6-s1-sql show=steps step=6
:::

The message says "Unique index or primary key violation". The database refused the row, and the table is unchanged. This
refusal is what the primary key is for. Remember it: 6.2 meets this error again, and the fix is what 6.2 teaches.
:::

::: trap
**A table named with a reserved word.** SQL already uses `ORDER` in `ORDER BY`, so it cannot be a table name:

::: run ch6-s1-sql show=steps step=9
:::

The error points at the word with `[*]` just before it, and says an identifier was expected: a name, not a keyword. The
name `orders` is allowed.
:::

::: trap
**A `DELETE` or an update without `WHERE`.** `DELETE FROM orders` is a complete, valid statement, and it removes every row.
The database does not ask "are you sure?". Type the `WHERE` first, and check it with a `SELECT` using the same `WHERE`.
:::
:::

::: real
Do the set-up in your own project: the two dependencies, the copy of the H2 jar, and `sql.sh`. Then, in a new database
called `mine`, make a table `dishes` with the columns `name` (text, primary key) and `price` (a whole number). Insert
Idli at 30, Dosa at 40 and Vada at 25. Before each `SELECT`, write down the rows you expect. Then ask for the dishes that
cost more than 25. Finally insert Idli again, and read the error.
:::

::: hood The file H2 writes, and what an index is
H2 keeps a database in one file, here `register.mv.db`. The file holds
pages of rows, arranged as a tree that is ordered by the primary key. That is why a lookup by `id` is fast. The database
walks down a few levels of the tree and does not read every row. Such a helper structure is called an **index**. Without
one, `WHERE student = 'Asha'` must read every row (a "table scan"). An index can be added on any column with
`CREATE INDEX`, at the cost of extra work on every `INSERT`. The lab compares the two on 100,000 rows.

H2 does not write every change to disk at the instant it happens. By default it flushes changes about every half second.
So the runs in this book wait two seconds after the last request, and only then stop Lunchbox: the last change has time to
reach the file. A cut in the power loses at most that last moment, and never leaves the file broken.
:::

::: keep
- A **table** is a page with lines drawn on it, in a database file: one row for each order, one column for each fact. It stays when the program stops.
- **SQL** is the language of the statements: `CREATE TABLE`, `INSERT INTO … VALUES`, `SELECT … FROM … WHERE`, `DELETE FROM … WHERE`. Text is in single quotes.
- A **primary key** is a column whose value is different in every row. The database refuses a row that repeats it.

::: cards
Where does a table keep its rows? || In the database, in a file on disk. They stay when the program stops.
What does `WHERE` do? || It keeps only the rows for which a condition is true, so no loop is needed.
What does `SELECT *` mean? || Read every column of the rows chosen.
What is a primary key? || A column whose value is different in every row, so that it names one row.
What happens when an `INSERT` repeats a primary key? || The database refuses it with an error, and the table is unchanged.
Why is the table called `orders` and not `order`? || `ORDER` is a reserved word of SQL.
:::
:::

## 6.2 Orders that survive a restart
{id=jdbc teaches=jdbc,schema,generated-key needs=table,sql,primary-key,bean,component,record,list,generics,exception,dependency time=35}

::: already
Can you say what `JdbcClient`, `schema.sql` and an identity column do, and why a counter kept in memory fails after a
restart? Then [skip to 6.3](#transaction).
:::

::: question
Make Lunchbox keep its orders in the table of 6.1. Place two orders, stop the program, and start it again. Are the orders
there? And what number does the next order get?
:::

::: breath
Lunchbox sends SQL to the database as text, and the database keeps the table in a file. A Spring class called
`JdbcClient` sends the text and turns each row that comes back into a `Receipt`.
:::

::: build
**Step 1: the plan.** Only `OrderStore` needs to change. It is the one class that keeps orders, and the controller
only calls its four methods: `save`, `all`, `find` and `remove`. If the four methods keep their names and their
parameters, the controller does not know that anything changed. (Step 5 changes one parameter list, and then the
controller changes too.) This is why chapter 3 split the program into parts.

**Step 2: three small settings.** Spring needs to know which database to open, and it needs the table to exist.
Both are small files in `src/main/resources`. First the settings:

::: code code/ch6/s2/src/main/resources/application.properties title=application.properties from=code/ch5/s3/src/main/resources/application.properties
:::

::: steps
`spring.datasource.url=jdbc:h2:file:./target/lunchbox` | The address of the database: H2, in **file** mode, in the file `target/lunchbox.mv.db`. The program creates it if it is not there. `jdbc:` says that Java's database standard is used (named below).
`spring.datasource.username=sa` | The user name, as in 6.1.
`spring.sql.init.mode=always` | Run `schema.sql` at every start. Spring runs it by itself only for a database that lives in memory. A file database is not in that list, so we ask.
:::

Second, the file that makes the table. It holds the same statement as 6.1:

::: code code/ch6/s2/src/main/resources/schema.sql title=schema.sql
:::

`IF NOT EXISTS` is needed because this file runs at *every* start. The first time, the table is made. The second time, it
is already there, and the statement does nothing, instead of failing.

**Step 3: the new `OrderStore`.** Here it is. The `Map` is gone, and each method holds one SQL
statement. Two things in the Java are new: the chain of calls that starts with `jdbc.sql` and goes on with `.param`, and
`Receipt.class`. The table under the code explains each. The rest is from earlier chapters:

::: piece Piece 31: Lunchbox keeps its orders in a table
::: try
goal: Replace the `Map` in `OrderStore` by SQL sent through `JdbcClient`. The four methods keep their names and their parameters, so the controller does not change.
expect: Place an order with `curl`, stop Lunchbox, start it again, and `GET /orders` still lists the order.
hint: The constructor takes a `JdbcClient jdbc`, the same way `OrderController` takes an `OrderService` (chapter 3).
hint: `jdbc.sql("INSERT INTO orders (id, student, total) VALUES (:id, :student, :total)")`, then one `.param(name, value)` for each name, then `.update()`.
hint: For reading, end with `.query(Receipt.class).list()`. For `find`, throw `OrderNotFoundException` when the list is empty.
:::

::: code code/ch6/s2/src/main/java/com/example/lunchbox/OrderStore.java title=OrderStore.java from=code/ch5/s3/src/main/java/com/example/lunchbox/OrderStore.java
:::

::: steps
`private final JdbcClient jdbc;` | Spring Boot makes a `JdbcClient` bean from the settings above. The constructor asks for it, and Spring passes it in (chapter 3).
`jdbc.sql(` | **New: a chain of calls.** `sql` takes the SQL text and gives back an object. Calling `.param` on it fills one place and gives back an object again, and the last call, `.update()`, runs the statement. Each call works on what the one before gave back. Chapter 4 had a shorter chain: `ResponseEntity.created(where).body(receipt)`.
`INSERT INTO orders (id, student, total)` | The first half of the SQL text: the table, and its columns in order.
`VALUES (:id, :student, :total)` | The second half: one place for each column. `:id`, `:student` and `:total` are *names with a colon*: places to be filled in.
`.param("id", receipt.id())` | Fill the place `:id` with a value. The database gets the text and the values separately.
`.update()` | Run a statement that changes data, and give back how many rows changed. The name says "update", but it runs `INSERT` and `DELETE` too.
`SELECT id, student, total FROM orders ORDER BY id` | Read every row. `ORDER BY id` asks for rows in order of `id`. Without it, the order is not promised.
`.query(Receipt.class).list()` | Run a `SELECT`, turn each row into a `Receipt`, and give back a `List<Receipt>`.
`Receipt.class` | **New.** The class itself, handed over as a value, like `LunchboxApplication.class` in `main` since chapter 2. It tells JdbcClient which type to build for each row. JdbcClient matches the columns to the fields of the record by name: `id`, `student`, `total`.
`List<Receipt> found` | `find` runs a `SELECT` with `WHERE id = :id`. The answer is one order, or none, and a list holds both: it has one item, or it is empty.
`if (found.isEmpty()) { throw new OrderNotFoundException(id); }` | The same exception as in chapter 5, so the same `404` reply comes out of `ApiErrors`.
`int rows` | The number that `update()` gives back at the end of the `DELETE` chain: how many rows were removed. `0` means that no order had that number, and that is the `404` case. It replaces `orders.remove(id) == null`.
:::
:::

The `synchronized` words are gone too. Two statements arriving at once are the database's business. The *why* below
explains. Start Lunchbox, place two orders, and list them:

::: run ch6-s2-first show=steps
:::

Now the test of the chapter. Stop Lunchbox with Ctrl+C. Start it again, with the same command. Ask for the orders:

::: run ch6-s2-second show=steps step=1
:::

Both orders are there. The `Map` is gone, and the table took its place. The program stopped completely between the two
runs, and the rows were read from the file.

**Step 4: the number that went wrong.** Now place one more order after the restart:

::: run ch6-s2-second show=steps step=2
:::

`500`: the server failed. The log of the server says why. Spring wraps the database's error in an exception of its own, and
its name is `DuplicateKeyException`: a key was repeated.

::: run ch6-s2-second show=server from="org.springframework.dao.DuplicateKeyException" cut=2
:::

It is the error of 6.1: "Unique index or primary key violation", for id 101. Who made that number? `OrderService` did,
with a counter in memory that starts at 100. After the restart the counter forgot that 101 and 102 were used, and it gave
out 101 again. The counter is a second thing that lives only in memory. The table needs to hand out the numbers.

**Step 5: let the table number its rows.** In `schema.sql`, the `id` column becomes an *identity column*: the database
fills it in by itself, counting up from 101. `NO CACHE` is explained in the *why*. In `OrderStore`, `save` no longer
receives an id. It sends the student and the total, and gets the number back. The controller calls `save`, so it changes by two lines:

::: piece Piece 32: The table numbers the orders
::: try
goal: Make the database choose each order's id, so that numbers keep going up after a restart.
expect: Place two orders, restart, place a third. The third gets the next number, with no error.
hint: In `schema.sql`, write `id INT GENERATED BY DEFAULT AS IDENTITY (START WITH 101 NO CACHE) PRIMARY KEY`.
hint: In `save`, leave `id` out of the `INSERT`, and pass a `GeneratedKeyHolder` to `update(keys)`.
hint: The number is `keys.getKey().intValue()`. Build the `Receipt` with it, and delete `nextNumber` from `OrderService`.
:::

::: code code/ch6/s3/src/main/resources/schema.sql title=schema.sql from=code/ch6/s2/src/main/resources/schema.sql
:::

::: code code/ch6/s3/src/main/java/com/example/lunchbox/OrderStore.java title=OrderStore.java from=code/ch6/s2/src/main/java/com/example/lunchbox/OrderStore.java
:::

::: code code/ch6/s3/src/main/java/com/example/lunchbox/OrderController.java title=OrderController.java from=code/ch6/s2/src/main/java/com/example/lunchbox/OrderController.java
:::

::: steps
`id INT GENERATED BY DEFAULT AS IDENTITY (START WITH 101 NO CACHE) PRIMARY KEY` | An identity column: when a row is inserted without an `id`, the database puts in the next number. It starts at 101, as before. `BY DEFAULT` means: the database numbers the row by default, that is, when the `INSERT` gives no `id`. If an `INSERT` does give an `id`, H2 uses that one. (`ALWAYS`, the other choice, refuses an `id` from the program with an error.)
`GeneratedKeyHolder keys = new GeneratedKeyHolder();` | A small empty box. The database will put the number it made into it.
`.update(keys)` | Run the `INSERT` and put the generated id in the box.
`int id = keys.getKey().intValue();` | Take the number out. `getKey()` gives the key as a `Number`. `Number` is a general type: `Integer` and `Long` are special kinds of it (chapter 4). Java does not know which kind the database used, so `intValue()` asks for it as a plain `int`.
`return new Receipt(id, student, total);` | `save` now returns the receipt, because only `save` knows the number.
`int total = orderService.total(request.lines());` | Unchanged: the total still comes from `OrderService`, as in chapter 5.
`Receipt receipt = orderStore.save(request.student(), total);` | The id no longer comes from `OrderService`. The controller asks the store to save, and the receipt that comes back already holds the number the database made. `nextNumber()` and its counter are deleted from `OrderService`: nothing in memory hands out numbers any more.
:::
:::

Start this version, place two orders, stop it, start it again, and look:

::: run ch6-s3-second show=steps
:::

The list holds the two orders of the first run. The new order gets {= grab("ch6-s3-second", r"\{.id.:(\d+)", 1) =}, the next number. The restart did not
reset anything.

::: analogy
`JdbcClient` is a clerk at the office window. You hand over a note (the SQL) and a list of values for the blanks. The clerk
carries it to the register, and carries the answer back, one row at a time, filling in a `Receipt` for each.
**Where it stops being true:** a clerk who gets a nonsense note may ask you what you meant. The database does not ask. It
sends back an error, and the `500` you saw is what the phone receives.
:::
:::

::: names
::: define jdbc
term: JDBC
plain: Java's standard way for a program to send SQL to a database and to read the rows that come back. `JdbcClient` is Spring's short, friendly front for it.
textbook: JDBC is the Java API for relational databases. A program gets a connection through a `DataSource`, sends SQL in a statement, and reads a result set. Every database brings a driver that speaks its own protocol; the `h2` jar contains H2's. `JdbcClient` (Spring Framework 6.1) wraps this in a fluent interface.
letters: *Java DataBase Connectivity.* In an address such as `jdbc:h2:file:./target/lunchbox`, `jdbc:` names the standard, and `h2` the database.
read: "jay-dee-bee-see".
confused: Not a database, and not a library you must install: the standard is part of Java. Not a layer that writes SQL for you: JDBC carries your SQL text unchanged.
:::

::: define schema
term: Schema
plain: The plan of a database: which tables it has, and for each table the columns, their types and their rules. In Lunchbox it is the file `schema.sql`.
textbook: A schema is the definition of the structure of a database: its tables, columns, data types and constraints (primary keys, `NOT NULL`, uniqueness). It is separate from the data. Spring Boot runs `schema.sql` from the class path at start when `spring.sql.init.mode` allows it.
read: "SKEE-muh".
confused: Not the rows. A schema is the page layout, the data is what is written on it. Also not a Java class.
:::

::: define generated-key
term: Generated key
plain: A primary key that the database makes itself when a row is inserted, and gives back to the program. Lunchbox uses it as the order number.
textbook: A generated key (an identity column) takes its value from a counter owned by the database. The counter is stored with the table, so it survives restarts, and it is safe when several programs insert at once. The program reads the value from the insert's result.
letters: In H2 it is written `GENERATED BY DEFAULT AS IDENTITY`. Other databases spell the same idea in other ways.
read: "JEN-er-ay-ted key".
confused: Not the count of the rows: the numbers only go up, and a number given to a row that is later deleted, or never saved, is not given again.
:::
:::

::: watch
Orders go into the file, the program stops, and a new program reads them back. Only SQL text passes between Lunchbox
and the file.

::: seq title="Place an order, restart, read it back"
lanes: Phone | Lunchbox | File lunchbox.mv.db
Phone -> Lunchbox: POST /orders (Asha) // Same request as in chapter 5.
Lunchbox -> File lunchbox.mv.db: INSERT INTO orders (student, total) ... // JdbcClient sends the text and the values.
File lunchbox.mv.db -> Lunchbox: generated id 101 // The database made the number.
Lunchbox -> Phone: 201 + receipt 101 // The phone sees what it saw before.
@ Lunchbox: stopped // All memory is gone: no Map, no counter.
@ File lunchbox.mv.db: still holds the row // The file is on disk.
@ Lunchbox: started again // A new program, with an empty memory.
Phone -> Lunchbox: GET /orders // Same request as in chapter 5.
Lunchbox -> File lunchbox.mv.db: SELECT id, student, total FROM orders // Read the page.
File lunchbox.mv.db -> Lunchbox: the row for order 101 // JdbcClient turns it into a Receipt.
Lunchbox -> Phone: 200 + [receipt 101] // The order is back.
:::
:::

::: why
**Why do the statements use `:id` and not the value written into the text?** A student name is typed by a person. A name
such as `O'Brien` has a quote in it that would break a statement made by joining text. A name made to look like SQL could do
much worse: this is called SQL injection, and chapter 9 attacks Lunchbox with it. With `:name` places, the SQL and the
values travel apart, and a value can never become SQL.

**Why `IF NOT EXISTS`?** `schema.sql` runs at every start, as we asked in the settings. Without those words, the second
start would try to make a table that is already there, and fail.

**Why `spring.sql.init.mode=always`?** Spring runs `schema.sql` on its own only for a database that is kept in memory. A
file database is not, and Spring cannot know that the table is missing. So the setting says: run it every time.

**Why is the file under `target/`?** It is easy to find while learning. But `./mvnw clean` removes `target/`, and the
orders with it. A real service keeps the file somewhere else, or uses a database server on another computer. Chapter 7 moves
this address out of the code into configuration.

**Why does the table make the order numbers, and not the program?** A counter in a program belongs to that one program
run. It is gone when the program stops. And two copies of Lunchbox running at once would each count from 101 and give out
the same numbers. The table is the one place that all of them share, and its counter is stored with the table. That is
what an identity column gives you.

**Why `NO CACHE`?** For speed, H2 normally reserves 32 numbers in memory at a time, and writes down only the end of the
block. If the program is stopped suddenly, the numbers not yet used are skipped, and the next order jumps by up to 32.
Gaps in order numbers are normal in every database. The setting makes H2 write down every number, so that you can follow
the numbers by eye. Do not rely on numbers being next to each other.

**Why can `synchronized` go?** In chapter 5 it stopped two requests from changing the `Map` together. A `Map` belongs to
one program, so the lock lived in the program. Now every statement goes to the database, which runs each one whole.
Two `INSERT` statements at once get two different generated numbers. Statements that must go together as a *group*, such as
an order and its lines, are the subject of 6.3.

**Why `ORDER BY id`?** A table promises no order. Without `ORDER BY`, H2 happens to return rows in id order, and another
database, or a later version, may not. Say what you want.
:::

::: worked kind=survives title="What is still there after a restart?"
**Question.** Lunchbox keeps (a) the rows of the table `orders` in a file, (b) a counter `lastNumber` in a field of
`OrderService`, and (c) a `Map` in a field of a class. Which of the three are there after the program is stopped and
started again?

::: steps
Ask of each: "Where does it live?" | A program's memory is emptied when it stops. A file on disk is not.
(a) The rows of `orders` live in the file `target/lunchbox.mv.db`. | The database wrote them to disk. They survive.
(b) The field `lastNumber` lives in the memory of the running program. | The field is made again at start, with its starting value. It is lost.
(c) A `Map` in a field is the same: memory. | The 0.5 `Map` of chapter 5 is lost, and that is the problem this chapter solves.
**Final:** only (a), the rows in the file, survive. |
:::
:::

::: turn
::: q type=choice kind=survives
q: Lunchbox keeps its orders in a table in a file, and a field `int ordersToday` in memory counts the orders placed since the program started. Five orders are placed, and the program is stopped and started again. What is true after the restart?
choice: The five orders are in the table, and `ordersToday` starts again from its first value.
choice: Both the five orders and `ordersToday` are as before.
choice: Neither the five orders nor `ordersToday` is kept.
answer: 1
mistake: 2 => A field lives in memory. The program makes it again at every start.
mistake: 3 => The orders were written to a file on disk, and the file stays.
hint: Where does each of the two live: in the file, or in the memory of the program?
hint: Which of them is emptied when the program stops?
solution: The orders are in the table, in the file, so they stay. The field is in memory, so it starts again.
:::

::: q type=text kind=survives
q: `schema.sql` runs at every start. Which three words after `CREATE TABLE` stop the second start from failing because the table already exists? Write them in capitals.
answer: IF NOT EXISTS
accept: if not exists
mistake: NOT NULL => `NOT NULL` is a rule about one column. The question is about the table that already exists.
hint: The words say: make the table only if there is none.
hint: They start with IF.
solution: `IF NOT EXISTS`. If the table is already there, the statement does nothing.
:::

::: q type=choice kind=survives
q: A program counts the order numbers in a field in memory, starts it at 100, and inserts each order with that number as its id. After a restart the next order is refused with "Unique index or primary key violation". Why?
choice: The counter started from 100 again and repeated an id already in the table.
choice: The table is full.
choice: The database file was deleted.
answer: 1
mistake: 3 => Then the earlier orders would not be there at all. They are, and the repeated id is the problem.
hint: Which of the two lives in memory, the counter or the table?
hint: What number does the counter start from after a restart?
solution: The counter is in memory, so after the restart it started again and repeated an id that is already in the table. The primary key refused it.
:::
:::

::: change
**Make the table forget.** Change the address in `application.properties` from `jdbc:h2:file:./target/lunchbox` to
`jdbc:h2:mem:lunchbox`. Nothing else changes: not one line of Java. But `mem` means that H2 keeps the database in memory.
Place an order, restart, and the list is empty again. You have rebuilt the `Map` of chapter 5, with SQL. The word `file`
in the address is the whole difference between a memory that stays and one that does not.
:::

::: wrong
::: trap
**Two numbers handed out from two places.** The first version of this section failed on the third order, as shown in
Step 4: the counter in `OrderService` and the table disagreed. The lesson is wider than the counter. Whatever must stay
unique must be made in the place that holds the data, not in a copy in memory.
:::

::: trap
**Changing `schema.sql` does not change a table that already exists.** Your old file already has the old
table, so the new `schema.sql` does nothing: `CREATE TABLE IF NOT EXISTS` sees that `orders` is there and skips it. Here the
new version is started on the file that Step 3 made (copied from the earlier project), where `orders` has no identity
column. Then a POST arrives:

::: run ch6-s3-stale show=steps
:::

::: run ch6-s3-stale show=server from="org.h2.jdbc.JdbcSQLIntegrityConstraintViolationException" cut=2
:::

`NULL not allowed for column "ID"`: the new `save` sends no `id`, and the old table has nothing that makes one. The fix
while learning is to delete the database file (`target/lunchbox.mv.db`) and start again. Changing a table that holds real
data is a job for a tool called a migration tool, which a real service uses.
:::

::: trap
**Opening the file while Lunchbox is running.** An H2 file is opened by one program at a time. If a second program, for
example `sql.sh`, opens the same file while Lunchbox is running, H2 refuses it with `Database may be already in use`. Stop
Lunchbox first.
:::
:::

::: real
Make 6.2 on your own computer. Start with your 0.5 project, add the settings, `schema.sql` and the new `OrderStore`, and
place three orders with `curl`. Stop Lunchbox with Ctrl+C, and start it again. Then stop it once more, and look inside the
file yourself:

`./sql.sh lunchbox "SELECT * FROM orders"`

Compare what the table holds with what `GET /orders` showed.
:::

::: hood What JdbcClient does under the surface, and the pool
`JdbcClient` is a thin layer over a class called `JdbcTemplate`, and that over plain JDBC. Under it, the work is done by
a *connection*: an open line from the program to the database. Opening a connection is slow, so Spring Boot does not
open one for every request. It starts a **connection pool** called HikariCP: a small group of open connections that
requests borrow and give back. The pool has a size, and when all connections are in use, the next request waits. Chapter
13 makes that limit run out on purpose.

The file `lunchbox.mv.db` is also protected by a lock, so that one program at a time writes to it. A second program can
be allowed in with a setting named `AUTO_SERVER=TRUE`, which makes H2 open a small network port for the others. Real
services skip all that and use a database server, such as PostgreSQL, that many programs share. Changing to one is mostly
a change of the `url`, the user name and a dependency. But the SQL of this chapter is H2's dialect, its own way of writing
some parts, and a few things would change. `NO CACHE` is an H2 word, and PostgreSQL writes that setting differently. The
table name that 6.3 writes in capitals (`ORDERS`) comes from H2, which turns names without quotes into capitals, and
PostgreSQL turns them into lower case. `SYSTEM_RANGE` in the lab is H2 only, and PostgreSQL has `generate_series`.
`CREATE TABLE`, `INSERT`, `SELECT`, `WHERE` and `DELETE` are the same.
:::

::: keep
- **JDBC** is Java's standard way of sending SQL to a database. `JdbcClient` is Spring's short front for it: `sql`, then `param` for each place, then `update()` or `query(Receipt.class).list()`.
- The **schema** is the plan of the tables. `schema.sql` runs at every start, so write `CREATE TABLE IF NOT EXISTS`.
- A **generated key** is an id made by the database. Do not number rows in memory: after a restart the counter repeats.

::: cards
What does `update()` do? || Runs a statement that changes data (`INSERT`, `DELETE`, …) and gives back how many rows changed.
What does `query(Receipt.class).list()` do? || Runs a `SELECT` and turns each row into a `Receipt`, giving a `List<Receipt>`.
Why write `:id` in SQL, and not the value? || The SQL and the values travel apart, so a value cannot turn into SQL (injection).
What does `file` in `jdbc:h2:file:./target/lunchbox` mean? || H2 keeps the database in a file on disk. `mem` would keep it in memory, lost at stop.
Why does the table, and not the program, number the orders? || A counter in memory is lost at restart and repeats ids. The table's counter is stored with the data.
Why does `schema.sql` say `IF NOT EXISTS`? || It runs at every start, and the second time the table is already there.
:::
:::

## 6.3 All or nothing, and the shortcut
{id=transaction teaches=transaction,repository,entity needs=jdbc,schema,generated-key,table,sql,primary-key,annotation,interface,generics,list,exception,bean code=optional time=30}

::: already
Can you say what `@Transactional` does when a method writes twice and the second write fails, and what a Spring Data
repository is? Then [skip to the lab](#ch6-lab).
:::

::: question
An order is really more than one row: it has *lines* (Idli × 2, Dosa × 1). Lunchbox keeps them in a second table,
`order_lines`. Saving an order is now several writes: one for the order, and one for each line. What if the last write
fails? What is left in the database? And now that the SQL is so regular, can Spring write the simple parts for us?
:::

::: breath
A **transaction** is one group of database writes: all of them are kept, or none of them. And a Spring Data
**repository** writes the simple SQL for you, from an interface you only name.
:::

::: build
**Step 1: the second table.** Each line of an order is one row of `order_lines`: the order's id, the dish, and the
quantity. The primary key has *two* columns. One dish may appear once in an order, so the pair (order, dish) is what must
be different in every row. This is the whole `schema.sql` now:

::: code code/ch6/s4/src/main/resources/schema.sql title=schema.sql from=code/ch6/s3/src/main/resources/schema.sql
:::

`CREATE TABLE IF NOT EXISTS` is why an existing file just gets the new table, and keeps its `orders` rows. Now `save` must
write the order row, and then one row for each line. `remove` must delete the lines too, or they would be left behind with no
order:

::: piece Piece 33: Lunchbox saves the lines of an order
::: try
goal: Save the lines of each order in `order_lines`, and delete them when the order is cancelled.
expect: After `POST /orders`, `order_lines` holds one row for each line. After `DELETE /orders/101`, no row is left for 101.
hint: After the first `INSERT`, loop over `lines` with the `for` loop of chapter 5.
hint: Inside the loop, one `INSERT INTO order_lines (order_id, dish, quantity) VALUES (:orderId, :dish, :quantity)`.
hint: In `remove`, run `DELETE FROM order_lines WHERE order_id = :id` before the `DELETE` on `orders`.
:::

::: code code/ch6/s4/src/main/java/com/example/lunchbox/OrderStore.java title=OrderStore.java from=code/ch6/s3/src/main/java/com/example/lunchbox/OrderStore.java
:::

::: code code/ch6/s4/src/main/java/com/example/lunchbox/OrderController.java title=OrderController.java from=code/ch6/s3/src/main/java/com/example/lunchbox/OrderController.java
:::

::: steps
`save(String student, int total, List<OrderLine> lines)` | `save` now gets the lines too. `OrderLine` is the record of chapter 4: `dish` and `quantity`.
`for (OrderLine line : lines) {` | The loop of chapter 5, over the lines. Inside it, one `INSERT` for each line, with the order's new id.
`:orderId` | A name with a colon, as before. It is filled with the id the database made for the order.
`DELETE FROM order_lines WHERE order_id = :id` | Cancelling removes the lines first. Then the order row can go.
`orderStore.save(request.student(), total, request.lines())` | The controller hands the lines over.
:::
:::

**Step 2: break it.** Asha adds Idli, then Dosa, then Idli again. The phone sends three lines: Idli × 2, Dosa × 1, and
Idli × 1 again. The third line repeats a dish of the same order, and the primary key of `order_lines` refuses it. That is
four writes: the order, and then its three lines, and the last one fails. Send it, and then ask for all orders:

::: run ch6-s4-ghost show=steps
:::

The phone got `500`, so as far as Asha knows, nothing was saved. The server log has the `DuplicateKeyException` of 6.2
again, now for the pair (order, dish) of `order_lines`. But the list holds an order for Asha, with id 101. The
order row was written before the third line failed, and nothing took it back. Then look at the lines in the file. Lunchbox
is stopped, so the file is free:

::: run ch6-s4-peek show=steps
:::

Two of the three lines were saved. This is **half an order**: a row that the phone was told does not exist, and two lines
of an order that was never confirmed. The canteen packs Idli × 2 and Dosa × 1 for an order nobody finished. And Asha, who
saw an error, will probably order again.

**Step 3: put the writes in one group.** What Lunchbox wants is "all four writes, or none". A database can do that.
It calls the group a *transaction*: the database starts one, the writes inside it are *not final yet*, and then either
**commit** makes them all permanent or **rollback** throws them all away. Spring needs one word from you, on the method
that does the group of writes:

::: piece Piece 34: All or nothing
::: try
goal: Make `save` and `remove` all-or-nothing, so that the request with a repeated dish leaves nothing behind.
expect: The same request answers `500`, and `GET /orders` shows no order for it.
hint: The annotation is `@Transactional`, from `org.springframework.transaction.annotation`.
hint: Put it on the method, just above `public Receipt save`. Do the same for `remove`.
hint: Nothing else changes. Leave the `jdbc.sql` calls as they are.
:::

::: code code/ch6/s5/src/main/java/com/example/lunchbox/OrderStore.java title=OrderStore.java from=code/ch6/s4/src/main/java/com/example/lunchbox/OrderStore.java
:::

::: steps
`@Transactional` | Spring starts a transaction before the method runs. If the method ends normally, Spring commits. If the method throws a `RuntimeException` (an unchecked exception, chapter 4) or an `Error`, Spring rolls back. A checked exception does not roll back by default. The code of the method is the same, and the `JdbcClient` calls inside it join the transaction.
`import org.springframework.transaction.annotation.Transactional;` | `Transactional` is an annotation *type* (chapter 2). It lives in another package, so it needs an import, like any class.
:::
:::

Stop Lunchbox and delete the old file `target/lunchbox.mv.db` first, so that the half order of Step 2 is gone. (If you keep
the file, the first list still shows that old order 101.) Then run the same bad request against this version, list the
orders, place a good order, and list again:

::: run ch6-s5-run show=steps
:::

The bad request answers `500` as before. But the first `GET /orders` is {= out("ch6-s5-run", 1) =}: nothing is left. The good order
that follows gets the number {= grab("ch6-s5-run", r"\{.id.:(\d+)", 2) =}, and not 101. The failed order had been given 101 before its rollback. A number that was handed out is never
given again, even when its row is undone. This is the gap that 6.2's *why* promised.

::: analogy
Packing a tiffin box (a lunch box with a lid). You close the lid only when every item is in. If the vada is missing, you tip everything back out,
and the box is as it was. Commit is closing the lid. Rollback is tipping it out.
**Where it stops being true:** a closed tiffin box can still be opened and emptied. After a *commit*, the database cannot
take the writes back. To undo an order, you need a new transaction, such as the `DELETE` of 5.3.
:::
:::

::: names
::: define transaction
term: Transaction
plain: A group of database writes that succeed or fail together. If all go well they are all kept (commit). If one fails, all are undone (rollback).
textbook: A transaction is a unit of work on a database. It is atomic: either all its changes are made permanent by a commit, or none are, after a rollback. Other transactions do not see its changes until it commits. In Spring, `@Transactional` makes a method run in one transaction; a runtime exception rolls it back.
letters: Databases promise *ACID*: Atomic (all or nothing), Consistent (the rules hold), Isolated (others do not see half-done work) and Durable (a committed write survives a crash).
read: "tran-ZAK-shun".
confused: Not a payment, though banks use them for payments. Not a request: one HTTP request may use one transaction, several, or none.
:::

::: define repository
term: Repository
plain: In Spring Data, an interface that you write with no code in it. Spring makes the class behind it at start. The class already has methods such as `save` and `findById`, and Spring writes their SQL.
textbook: A Spring Data repository is an interface, such as `ListCrudRepository<T, ID>`, that offers `save`, `findById`, `findAll`, `deleteById` and so on for one type `T`. Methods that follow a naming pattern, such as `findByStudent`, become queries: Spring reads the name and generates the statement (a *derived query*).
read: "ri-POZ-i-tor-ee".
confused: Not the place where code is stored (a Git repository). Not a table: it is a Java interface that works on one table.
:::

::: define entity
term: Entity
plain: A class whose objects each match one row of a table. Its fields match the columns, and the field marked `@Id` is the primary key.
textbook: An entity is a type that a persistence framework maps to a table. Each instance corresponds to a row, each field to a column, and a field marked as the identifier to the primary key. In Spring Data JDBC an entity may be a plain Java `record`.
read: "EN-ti-tee".
confused: Not an object that has been saved: an entity is just the class. Not the same as the table, which is in the database.
:::
:::

::: watch
The four writes of the bad order, inside a transaction. Without the transaction there is no `begin` and no `rollback`, and
the first three writes stay (Step 2).

::: seq title="Order with a repeated dish, inside a transaction"
lanes: Lunchbox | Database
Lunchbox -> Database: begin // Spring starts the transaction before the method runs.
Lunchbox -> Database: INSERT INTO orders // The order row. Not final yet.
Lunchbox -> Database: INSERT INTO order_lines (Idli) // First line: not final yet.
Lunchbox -> Database: INSERT INTO order_lines (Dosa) // Second line: not final yet.
Lunchbox --x Database: INSERT INTO order_lines (Idli) // Third line: refused, the pair is already there.
@ Lunchbox: exception leaves the method // Spring sees it.
Lunchbox -> Database: rollback // Every write that was not final yet is thrown away.
@ Database: unchanged // No order row, no lines.
:::
:::

::: why
**Why does one annotation make a method all-or-nothing?** When Spring creates the `OrderStore` bean (chapter 3), it puts
a stand-in object in front of it. A call to `save` reaches the stand-in first. The stand-in starts a transaction on one
connection to the database, calls the real `save`, and then commits or rolls back. Every `jdbc` call inside uses that same
connection, so the database sees one group. You wrote nothing of this. "Under the hood" below names the stand-in.

**Why does the exception cause the rollback?** The stand-in sees whatever leaves the method. A `RuntimeException`, such as
the `DuplicateKeyException` of Step 2, means "something went wrong", so it rolls back. So does an `Error`. (An exception
that Java forces you to catch, a *checked* exception, does not roll back by default. That is a real trap of Spring.)

**Why did `synchronized` not do this job?** It kept two requests from changing a `Map` at once, inside one program. It
could not undo a write that had already happened, and it knew nothing about the file, a crash, or a second copy of
Lunchbox. A transaction is a promise made by the database itself.

**Why a transaction on `remove`, too?** `remove` removes the lines and then the order. If the second delete failed after
the first worked, an order would be left with no lines. Two writes that belong together need the group.
:::

::: example id=ex-lines kind=lines-left title="How many lines are left?"
var: n = 3 | 2..10
ask: An order has {n} lines. The last line repeats a dish that is already in the order, so its `INSERT` fails. The order row was saved first. With no transaction, how many rows of `order_lines` does this order leave behind?
step: The order row is saved first and it stays. | Nothing has failed yet, and nothing takes it back.
step: Lines 1 to {= n-1 =} are saved one after another, and each succeeds. That is {= n-1 =} rows. | Each `INSERT` is kept at once, on its own.
step: Line {n} fails and adds no row. The {= n-1 =} rows already saved stay. | Without a transaction nothing goes back.
final: {= n-1 =} rows of `order_lines`, and the order row: half an order. With `@Transactional`: 0 rows, and no order row.
practice: A made-up order has **{n} lines**. The last one repeats a dish, so its `INSERT` fails. The order row was saved first, and there is no transaction. How many rows of `order_lines` does the order leave behind?
try: n = 2..10
start: n = 4
answer: n - 1
mistake: n => The last line is the one that fails. It adds no row, so one fewer than all the lines are saved.
mistake: 0 => That is the answer *with* a transaction. Here there is none, so every `INSERT` before the failure is kept.
hint: Which lines are saved before the failure?
hint: The failing line adds nothing.
:::

**Step 4: the shortcut.** Look at `OrderStore`: the order's `INSERT`, `SELECT` and `DELETE` are the same four SQL strings that
every table needs. Spring Data writes such statements for you. You give it two things. First, a class whose objects
match the rows of the table: an *entity*. Our `Receipt` will do, with two annotations on it. Second, an interface with no
code in it: a *repository*. The lines stay in our own SQL: Spring Data does the table `orders`, and `JdbcClient` does
`order_lines`.

::: piece Piece 35: Spring Data writes the SQL
::: try
goal: Replace the `SELECT`, `INSERT` and `DELETE` of the `orders` table by a repository. (A side note after the run adds `GET /students/{name}/orders`, with no loop.)
expect: Orders are saved and found as before; the SQL in the log is written by Spring; a student's orders come back from one `WHERE`.
hint: In `pom.xml`, change `spring-boot-starter-jdbc` to `spring-boot-starter-data-jdbc`. Put `@Table("ORDERS")` above `Receipt`, and `@Id` before its `id`.
hint: `public interface OrderRepository extends ListCrudRepository<Receipt, Integer>`, with the method `List<Receipt> findByStudent(String student);` and no body.
hint: Keep `JdbcClient` for the lines. `save` stays `@Transactional`, so both writes share one transaction.
:::

::: code code/ch6/s7/pom.xml title=pom.xml from=code/ch6/s1/pom.xml
:::

::: code code/ch6/s7/src/main/java/com/example/lunchbox/Receipt.java title=Receipt.java from=code/ch5/s3/src/main/java/com/example/lunchbox/Receipt.java
:::

::: code code/ch6/s7/src/main/java/com/example/lunchbox/OrderRepository.java title=OrderRepository.java
:::

::: code code/ch6/s7/src/main/java/com/example/lunchbox/OrderStore.java title=OrderStore.java from=code/ch6/s5/src/main/java/com/example/lunchbox/OrderStore.java
:::

::: code code/ch6/s7/src/main/java/com/example/lunchbox/OrderController.java title=OrderController.java from=code/ch6/s5/src/main/java/com/example/lunchbox/OrderController.java
:::

::: steps
`spring-boot-starter-data-jdbc` | The Spring Data JDBC dependency. It brings the JDBC tools of 6.2 along, so `JdbcClient` still works.
`@Table("ORDERS")` | The objects of this record match the rows of the table `ORDERS`. (The capitals are explained in "When it goes wrong".)
`@Id Integer id` | This field is the primary key. It is an `Integer`, not an `int`, so that it can be `null` before the row has been saved. `null` means "no number yet", and the database fills it in.
`interface OrderRepository extends ListCrudRepository<Receipt, Integer>` | An interface that extends one Spring supplies. The two type arguments are the entity (`Receipt`) and the type of its key (`Integer`). It brings `save`, `findAll`, `findById`, `existsById` and `deleteById` with no code from you.
`List<Receipt> findByStudent(String student);` | A method with no body, for the new address. Spring writes its SQL from the name. This is a side note, explained after the run.
`orders.save(new Receipt(null, student, total))` | A `null` id means a new row, so Spring does an `INSERT`. It returns a new `Receipt` with the number the database made.
`return orders.findAll();` | All the rows of `orders`, as a `List<Receipt>`. Spring writes no `ORDER BY`, so the order is not promised (see 6.2's *why*). If the order matters, sort the list, or use a query that says `ORDER BY`.
`Optional<Receipt> found = orders.findById(id);` | **New: `Optional`.** `findById` gives back an `Optional<Receipt>`: a box that holds one `Receipt`, or holds nothing. A missing order is an empty box, and not a `null` like the missing key of `Map.get` in chapter 5.
`if (found.isEmpty()) {` | `isEmpty()` is `true` when the box holds nothing: the order does not exist. Then we throw the same exception as before.
`return found.get();` | Take the `Receipt` out of the box. `get()` on an empty box throws a `NoSuchElementException`, so check `isEmpty()` first, as here.
`orders.existsById(id)` and `orders.deleteById(id)` | Is there a row with this id? Delete the row with this id. `remove` checks first, so that a missing order still gives the `404`.
`@GetMapping("/students/{name}/orders")` | The address from the chapter 5 project, now with one line behind it.
:::
:::

Start this version, place three orders, ask for Asha's orders, and ask for an order that does not exist:

::: run ch6-s7-run show=steps
:::

Asha's two orders come back, and Ravi's does not. `404` for the missing order has the same body as in chapter 5: the `Optional` was empty, and the same exception was thrown.

Spring Data wrote the SQL. To see it, add two lines to `application.properties`:

::: code code/ch6/s7/src/main/resources/application.properties title=application.properties from=code/ch6/s5/src/main/resources/application.properties
:::

::: steps
`logging.level.org.springframework.jdbc.core.JdbcTemplate=DEBUG` | Show a log line for every SQL statement that `JdbcTemplate` runs. `JdbcTemplate` is the class under `JdbcClient` (6.2, "Under the hood"), and Spring Data JDBC uses it too. `DEBUG` is a more detailed level than the usual one.
`logging.pattern.console=%msg%n` | Print only the message of each log line, with no date and no thread name, so that each statement is short.
:::

This is the log of the first order, and then of the two reads:

::: run ch6-s7-run show=server from="Executing SQL update and returning generated keys" cut=6
:::

::: run ch6-s7-run show=server from="Executing prepared SQL query" 
:::

The first `INSERT` is the one Spring Data wrote for `save`. The two `INSERT`s that follow are ours, for the lines. They are
in the same transaction, so the whole order is saved, or none of it. The last two are the reads.

**Side note: a method with only a name.** The read for Asha has `WHERE "ORDERS"."STUDENT" = ?`. Nobody wrote it. Spring read
the name `findByStudent` (*find*, *by*, the field `student`) and made the `SELECT`. This is called a *derived query*. You can
skip it: nothing else in the chapter needs it.

**Side note: JPA.** JPA (the Java Persistence API) is a bigger tool with the same kind of repository, but it keeps a hidden
session of objects in memory and writes the SQL later, at moments you do not choose. Spring Data JDBC, which Lunchbox uses,
sends one statement for each `save`, right then, so you can read it in the log.

::: turn
::: q from=ex-lines
:::

::: q type=choice kind=lines-left
q: A method annotated `@Transactional` writes an order row and then three line rows. The third line row fails with an exception, which leaves the method. What does the database hold for this order afterwards?
choice: Nothing: the order row and the lines are rolled back.
choice: The order row, and the first two lines.
choice: The order row only.
answer: 1
mistake: 2 => That is what happens with *no* transaction: each earlier write is kept. Here the whole method is one transaction.
hint: What does Spring do when an exception leaves a `@Transactional` method?
hint: Commit keeps everything. Rollback throws everything away.
solution: Nothing. The exception makes Spring roll the transaction back, and the order row and the lines are all undone.
:::

::: q type=choice
q: `OrderStore` calls `orders.save` and `orders.findById`, but nobody in Lunchbox writes a class that has these methods. Why does the call work?
choice: Spring makes the class behind the `OrderRepository` interface when Lunchbox starts, and that class has these methods.
choice: `save` and `findById` are keywords of Java, which work on every interface.
choice: Java writes the class when `OrderRepository.java` is compiled.
answer: 1
mistake: 2 => A keyword is part of the Java language. `save` is a method that `ListCrudRepository` offers.
hint: Who supplies the methods of `ListCrudRepository`?
hint: Look at the word "Repository" in "Official names".
solution: Spring Data makes the class behind the interface at start. That class has `save`, `findById` and the other methods.
:::

::: q type=choice
q: `Optional<Receipt> found = orders.findById(105);` and there is no order 105. Which is true?
choice: `found.isEmpty()` is `true`, and `found` is not `null`.
choice: `found` is `null`.
choice: `found.get()` returns an empty `Receipt`.
answer: 1
mistake: 2 => That is `Map.get`. An `Optional` is never `null`: when there is nothing, the box is empty.
hint: What is an `Optional`: the item itself, or a box?
hint: What does `isEmpty()` say for an empty box?
solution: The box is empty, so `isEmpty()` is `true`. The box itself is never `null`.
:::
:::

::: change
**Ask for an order that is not there.** `GET /orders/999` goes through `findById`, an empty `Optional` and the
`OrderNotFoundException` of chapter 5:

::: run ch6-s7-run show=steps step=5
:::

The same `404` and the same problem detail as in chapter 5. Inside, the store changed a lot. The controller still calls
`all()`, `find`, `save` and `remove` as before this step, and it got only one new method, for `/students/{name}/orders`.
:::

::: wrong
::: trap
**`Table "orders" not found (candidates are: "ORDERS")`.** In the first try of Piece 35 the entity said `@Table("orders")`,
in lower case. Place an order:

::: run ch6-s6-quotes show=steps
:::

::: run ch6-s6-quotes show=server from="org.h2.jdbc.JdbcSQLSyntaxErrorException" cut=2
:::

The table exists, and the message says so: its name is `ORDERS`. H2 writes a name that was typed without quotes in
capitals, so `CREATE TABLE orders` made `ORDERS`. Spring Data JDBC puts names in double quotes, and inside quotes the case
counts. In the log it built the column names itself in capitals (`"STUDENT"`), but used the table name from `@Table` exactly
as typed. The fix is one word: `@Table("ORDERS")`.
:::

::: trap
**`@Transactional` on a method that nobody calls from outside.** A stand-in object (a *proxy*, see "Under the hood") stands in
front of the bean. A call from another bean goes through it. A call from one method of `OrderStore` to another method of
the *same* class goes straight to the real object, and skips the stand-in: that inner method gets no transaction of its own. Put `@Transactional` on the method that the
controller calls. Also, the annotation does nothing on a `private` method.
:::

::: trap
**Catching the exception inside the method.** If `save` caught the `DuplicateKeyException` with a `try`/`catch` and
returned normally, the stand-in would see a normal end and **commit**. The half order would be saved. Let the exception leave
the method, or throw a new one.
:::
:::

::: real
In your own project, do the three steps in order. First, add `order_lines` and the loop (Piece 33), and send the
bad order with Idli twice. Look at the lines with `./sql.sh lunchbox "SELECT * FROM order_lines"` while Lunchbox is stopped.
Second, add `@Transactional`, delete the database file, and send the same order. Third, change to a repository (Piece 35)
and write down: which lines of `OrderStore` disappeared?
:::

::: hood The proxy behind `@Transactional`, the four promises of a transaction, and the repository
The stand-in in front of `OrderStore` is called a **proxy**: an object of the same type, made when Spring starts, with the
real `OrderStore` inside. A call to `save` reaches the proxy, which starts the transaction, calls the real `save`, and then
commits or rolls back. This is how annotations and reflection (chapter 2) are put to work. Chapter 8 builds such a wrapper
by hand.

The database promises four things, remembered as **ACID**. *Atomic*: all or nothing. *Consistent*: the rules of the
schema (primary keys, `NOT NULL`) hold when the transaction ends. *Isolated*: other transactions do not see the half-done
work, so a `GET /orders` that runs between the two inserts does not see an order without lines. *Durable*: after a
commit, a crash does not lose the data. Isolation has levels, and a lower one is faster but lets the others see more.

The `OrderRepository` has no class that you wrote. At start Spring makes a proxy that implements the interface, and fills
each method with the right code: `save`, `findById`, and one for each method name it understands. This is how a
`@Component` can be created for an *interface* (chapter 3), by a library, at start, using reflection (chapter 2).
:::

::: keep
- A **transaction** is a group of writes: commit keeps all of them, rollback keeps none. In Spring, put `@Transactional` on the method that makes the group of writes, and let the exception leave it.
- A **repository** is an interface with no code. Spring makes the class behind it, with `save`, `findAll`, `findById` and `deleteById`. Spring Data JDBC does one `INSERT` for one `save`: no hidden state.
- An **entity** is a class whose objects match the rows of a table: `@Table`, and `@Id` on the key. `findById` returns an `Optional`: a box with an item or nothing, never `null`. Check `isEmpty()` before `get()`.

::: cards
What does a transaction promise? || All its writes are kept (commit) or none is (rollback).
What does `@Transactional` do to a method? || Starts a transaction before it, commits after a normal end, and rolls back if an exception leaves it.
Which exception rolls back by default? || A `RuntimeException`, or an `Error`. A checked exception does not.
What is a repository in Spring Data? || An interface with no code. Spring makes the class behind it, and writes the SQL for `save`, `findById` and the rest.
Why call `isEmpty()` before `get()` on an `Optional`? || `get()` on an empty box throws a `NoSuchElementException`.
What does `findById` return, and why? || An `Optional`: a box with one item or nothing, so that "not found" cannot be a `null` by mistake.
:::
:::

## Lab: how many rows does a search read?
{id=ch6-lab kind=end}

::: lab Reading a statement's plan on 100,000 rows
**Goal.** Compare a lookup by primary key with a lookup by another column, and see in numbers why the first one is fast.

**Safety.** Only a small file under `target/` on your own computer.

**1. Fill a table.** `SYSTEM_RANGE(1, 100000)` is a built-in H2 list of the numbers 1 to 100000. This `INSERT` makes one row
for each number, with a student name built from it. The statement ends with a `SELECT`, which reads the rows to insert:

::: run ch6-lab-fill show=steps
:::

**2. Ask the database for its plan.** `EXPLAIN ANALYZE` runs a statement and then says how it ran, with the number of rows it
had to read (`scanCount`). The first statement looks up by the primary key, the second by the `student` column:

::: run ch6-lab-plan show=steps
:::

**3. Explain it.** The `id` lookup shows `scanCount` {= grab("ch6-lab-plan", r"scanCount: (\d+)", 0) =}. The `student` lookup shows {= grab("ch6-lab-plan", r"scanCount: (\d+)", 1) =}. Each
`scanCount` is one more than the rows read: H2 also counts the last step, which finds that nothing is left. So the `id`
lookup read one row. The `student` lookup read all 100,000 rows of the table, one after the other, like the `for` loop over a
`List` in chapter 5. The primary key has an index, a tree of the ids, so the first lookup walks down it and reads one row.
`student` has no index, so the database must read every row. The cost of the loop is the length of the table, and 100,000
rows are a small table for a database.

**4. Predict, then check.** Add an index on `student` with `CREATE INDEX`, and run the second `EXPLAIN ANALYZE` again.
Before you read the answer, predict `scanCount`. Then compare:

::: run ch6-lab-index show=steps
:::

The plan now names the index, and `scanCount` is {= grab("ch6-lab-index", r"scanCount: (\d+)", 1) =}: one row, as for the primary key. An index makes reads fast, and costs a little
extra on every `INSERT`.

**What you learned:** a lookup by an indexed column reads only a few rows, even in a big table, and a lookup by a column with no index
reads every row. The primary key is indexed for you.
:::

## Field study: the day a database lost six hours
{id=ch6-field kind=end}

::: field A real outage that began with a database and a backup that did not work
**The case.** On 31 January 2017, GitLab.com, a large service for storing and sharing code, lost part of its main
database. GitLab published an open postmortem, a report with the timeline, the causes and the repairs. Read it in the
original: [postmortem of database outage of January 31](https://about.gitlab.com/blog/2017/02/10/postmortem-of-database-outage-of-january-31/).
The points below are told again in our own words, from memory of that report. The figures are as the report gave them and are
not checked again here.

An engineer was tired and working late, to fix a slow copy of the database. A command to delete a data folder was typed
on the wrong server: the main one, and not the copy. The delete was stopped, but most of the data was already gone. The team then found
that several of the backup methods they counted on were not working, or not saved where they thought. They restored from
a copy that had been made about six hours before, and everything written since was lost.

**What it shows.** A database holds the only copy of what the business remembers. The program (Lunchbox, a web app) can be
rebuilt from the source, but the table cannot. A backup that has never been restored may not work.

**How would I build this?** Questions, not answers:

1. Lunchbox keeps its file under `target/`. List three ways that the orders could be lost, and say what you would do for each.
2. How would you check, every week and without any human, that a backup can really be restored?
3. A restore from an old copy loses recent orders. What could Lunchbox store elsewhere, such as a log of every
   `POST`, to find which orders are missing? (Chapter 12.)
:::

## Your piece of Lunchbox
{id=ch6-project kind=end}

::: project Lunchbox 0.6: orders that stay
**What you have now:** `POST /orders` saves the order and its lines in one transaction. `GET /orders`, `GET /orders/{id}` and
`GET /students/{name}/orders` read them. `DELETE /orders/{id}` cancels one, and its lines. All of it is in the file
`target/lunchbox.mv.db`, and stays when Lunchbox stops.

**Finish it:**

1. The canteen wants the day's takings. Add `GET /takings`, which answers one whole number: the sum of all `total` values. Use
   `SELECT SUM(total) FROM orders` through `JdbcClient`, ending with `.query(Integer.class).single()`. **Decide first:** what should it answer
   when there are no orders? Run the statement in `sql.sh` on an empty table before you decide, and write one sentence on what
   you found.
2. Move the database out of `target/`: change the `url` to `jdbc:h2:file:./data/lunchbox`, delete the old file, and add `data/` to
   `.gitignore`. Then run `./mvnw clean package`, and check that the orders are still there after the restart.
3. Break it on purpose. Remove `@Transactional` from `save`, send the order with Idli twice, and look at both tables in the file with `sql.sh`.
   Then put it back, and write down the difference in two lines.

**Done when:** a restart keeps every order; `GET /students/Asha/orders` shows only Asha's orders; the order with a repeated dish leaves
nothing behind; `GET /takings` adds up your orders, and `./mvnw clean` does not delete them.

**Still wrong:** the database address and user name are typed into a file inside the program (chapter 7: configuration); anyone
may read and cancel any order (chapter 9); there is no test that would have caught the missing transaction (chapter 10); the file
is a single H2 file, and a real service uses a database server with backups (chapters 11 and 12); the connection pool is at its
default size (chapter 13).
:::

## The whole picture
{id=ch6-whole kind=end}

::: whole
Lunchbox kept its orders in a `Map`, and a map is memory: when the program stopped, every order was lost. A program must
keep what it needs after a restart in a **table** of a database: a named page of a database with fixed columns, each with a name and a type, where
every order is one row. H2 keeps its tables in a file on disk, and the file is there whether or not a program is running.

A program talks to a database in **SQL**, a language of statements. `CREATE TABLE` defines a table. `INSERT` adds a row,
`SELECT` reads rows, and a `WHERE` condition keeps only the rows for which it is true, so that the database does the
searching. `DELETE` removes rows. Text is written in single quotes, and a reserved word such as `ORDER` cannot name a table.
A column marked as the **primary key** has a value that is different in every row, and the database refuses a row that
repeats it. It also keeps an index on that column, so that a lookup by key does not read every row.

Java sends SQL to a database with **JDBC**, the standard of the language, and Spring's `JdbcClient` wraps it. The SQL is
written as text, with named places such as `:id` that are filled in separately, so that a value can never become SQL.
`update()` runs a statement that changes data, and `query(Receipt.class).list()` runs a `SELECT` and turns each row into a
record by matching column names to field names. The **schema**, the structure of the tables, is defined in `schema.sql`, which Spring runs at start;
it must say `IF NOT EXISTS`, since it runs at every start. A number such as the order id must be made where the data
is kept. Lunchbox gives it to the database as a **generated key**: an identity column whose counter is stored with the
table, which the program reads back after the insert. A counter in memory starts again after a restart and repeats ids.

An order is saved in more than one statement, and a failure between them leaves half an order. A **transaction** makes a
group of writes atomic: a commit keeps all of them, and a rollback undoes all of them. In Spring, `@Transactional` on a
method makes Spring start the transaction before the method and commit after a normal end, and roll back when a runtime
exception leaves it. A repeated dish in an order, caught by the primary key of `order_lines`, then leaves nothing behind.

Writing the same four statements for every table is repetitive, so Spring Data does it. A **repository** is an interface
without code, such as `ListCrudRepository<Receipt, Integer>`, for which Spring generates the implementation, and which
offers `save`, `findById` and `deleteById`. A method named `findByStudent` becomes a `SELECT` with a `WHERE` on that
field. The repository works on an **entity**, a class that maps to one table: here the record `Receipt`, with `@Table` on it and `@Id` on its key. `findById` returns
an `Optional`, a box that holds an item or nothing, so that a missing row cannot be a stray `null`. Spring Data JDBC was chosen over
JPA because one `save` is one statement, with no hidden session.

The result is Lunchbox 0.6: orders and their lines are saved all-or-nothing in a file database, they are still there after a
restart, and a student's orders are found by a statement that Spring Data wrote from a method name.
:::

## Reference
{id=ch6-ref kind=end}

::: reference Chapter 6, for looking up
**SQL (H2)**

| Statement | Meaning |
|---|---|
| `CREATE TABLE IF NOT EXISTS t (c1 INT PRIMARY KEY, c2 VARCHAR(60) NOT NULL)` | make a table, only if it does not exist |
| `id INT GENERATED BY DEFAULT AS IDENTITY (START WITH 101 NO CACHE) PRIMARY KEY` | a column the database numbers itself |
| `PRIMARY KEY (a, b)` | a key of two columns: the pair is different in every row |
| `INSERT INTO t (c1, c2) VALUES (1, 'x')` | add a row; text in single quotes |
| `SELECT c1, c2 FROM t WHERE c2 = 'x' ORDER BY c1` | read chosen columns of chosen rows, in an order |
| `SELECT SUM(c1) FROM t` | one number: the sum of a column |
| `DELETE FROM t WHERE c1 = 1` | remove the chosen rows. No `WHERE`: remove all |
| `EXPLAIN ANALYZE SELECT …` | run it, and show the plan and the rows read |

**JdbcClient** (`org.springframework.jdbc.core.simple`)

| Code | Meaning |
|---|---|
| `jdbc.sql("… :name …")` | start a statement; `:name` is a place to fill |
| `.param("name", value)` | fill a place |
| `.update()` | run a statement that changes data; gives back the number of rows changed |
| `.update(keys)` | the same, and put the generated key in a `GeneratedKeyHolder` |
| `.query(Receipt.class).list()` | run a `SELECT`; each row becomes a `Receipt`; gives a `List` |

**Spring**

| Name | Put it on | Meaning |
|---|---|---|
| `@Transactional` | a public method of a bean | run the method in one transaction |
| `@Table("ORDERS")` | an entity | the table of this class (the name exactly as H2 stores it) |
| `@Id` | a field of the entity | the primary key |
| `ListCrudRepository<T, ID>` | an interface you write | gives `save`, `findById`, `findAll`, `existsById`, `deleteById` |
| `findByStudent(String s)` | a method of the interface | `SELECT … WHERE student = ?` |

**Properties**

| Property | Meaning |
|---|---|
| `spring.datasource.url=jdbc:h2:file:./target/lunchbox` | H2 database in a file (`mem:` keeps it in memory) |
| `spring.datasource.username=sa` | H2's standard user |
| `spring.sql.init.mode=always` | run `schema.sql` at every start |

**Failure messages**

| You see | Meaning | Fix |
|---|---|---|
| `Unique index or primary key violation` | a row repeats a primary key | let the database make the key; or send a different one |
| `NULL not allowed for column "ID"` | the old table has no identity column | delete the database file and start again |
| `Syntax error in SQL statement "CREATE TABLE [*]order …"` | a reserved word used as a name | choose another name: `orders` |
| `Table "orders" not found (candidates are: "ORDERS")` | the case of a quoted name does not match | write `@Table("ORDERS")` |
| `500` after a `DuplicateKeyException` | the database refused a write | read the first cause in the server log |
:::

## Practice paper
{id=ch6-paper kind=end}

::: paper Chapter 6 · 30 marks · 45 minutes
**Q1. (5 marks)** A table `orders` has the columns `id`, `student` and `total`. Write the statement that makes it, with `id`
as the primary key. Then say in one sentence what the primary key stops.

::: fold Model answer and marking
`CREATE TABLE orders (id INT PRIMARY KEY, student VARCHAR(60), total INT)` (3: the name, the three columns, the key).
Types may differ. The primary key stops two rows from having the same `id` (2).
:::

**Q2. (5 marks)** Write one statement that adds a row for Kabir with id 105 and total 25. Write another that lists only the
ids of the rows whose total is more than 60.

::: fold Model answer and marking
`INSERT INTO orders VALUES (105, 'Kabir', 25)` (2: `INSERT INTO`, the values in order, text in single quotes).
`SELECT id FROM orders WHERE total > 60` (3: `SELECT id`, `FROM orders`, the `WHERE` condition).
:::

**Q3. (5 marks)** Lunchbox gave order numbers from a counter in memory and saved the orders in a table. After a restart, the first
new order failed with an error. Say which error and why. Then say what fixes it.

::: fold Model answer and marking
A primary key violation (1). The counter was in memory, so it started again from its first value (1) and repeated an id that
was already in the table (1), which the primary key refuses (1). The table should make the number: an identity column, or
generated key (1).
:::

**Q4. (6 marks)** An order is saved as one row in `orders` and three rows in `order_lines`. The third `INSERT` fails. (a) What is in
the database if there is no transaction? (b) What if `save` has `@Transactional`? (c) What does Spring do to make (b) happen?

::: fold Model answer and marking
(a) The order row and the first two lines, half an order (2). (b) Nothing: no order row and no lines (2). (c) Spring puts a
stand-in object (a proxy) in front of `OrderStore`. It starts a transaction before `save`, and when an exception leaves the
method, it rolls the transaction back (2).
:::

**Q5. (5 marks)** `OrderRepository extends ListCrudRepository<Receipt, Integer>`, and nobody writes a class for it. Who
makes the class, and what can `OrderStore` call on it without writing SQL? Give one reason to choose Spring Data JDBC and
not JPA for Lunchbox.

::: fold Model answer and marking
Spring makes the class when it starts (2). `OrderStore` can call `save`, `findAll`, `findById`, `existsById` and
`deleteById`, and Spring writes the SQL for them (2). One reason, such as one `save` is one statement, or there is no hidden
session (1).
:::

**Q6. (4 marks)** Why does `JdbcClient` code write `WHERE id = :id` and `.param("id", id)`, and not join the value into the SQL text?

::: fold Model answer and marking
The SQL and the values travel separately (2), so a value, such as a name with a quote or one made to look like SQL, can never
become SQL (2). This stops SQL injection.
:::
:::

## Cheat sheet
{id=ch6-cheat kind=end}

::: cheat Chapter 6 on one page
**The picture:** a register. A table is a page with lines drawn on it: a row for each order, a column for each fact. It is kept in a file on disk, so it
stays when the program stops.

**SQL:** `CREATE TABLE IF NOT EXISTS orders (id INT PRIMARY KEY, student VARCHAR(60) NOT NULL, total INT NOT NULL)` ·
`INSERT INTO orders VALUES (101, 'Asha', 100)` · `SELECT cols FROM orders WHERE cond ORDER BY id` · `DELETE FROM orders WHERE id = 1`.
Text in single quotes. A primary key is different in every row. `order` is reserved: write `orders`.

**JdbcClient:** `jdbc.sql("… :x …").param("x", v).update()` · `.update(keys)` for a generated key · `.query(Receipt.class).list()` for rows.
Never join values into the text.

**Settings:** `spring.datasource.url=jdbc:h2:file:./target/lunchbox` · `spring.datasource.username=sa` · `spring.sql.init.mode=always`.
`schema.sql` runs at every start, so `IF NOT EXISTS`. An existing table is not changed by it.

**Numbers:** the table makes ids: `GENERATED BY DEFAULT AS IDENTITY (START WITH 101 NO CACHE)`. A counter in memory repeats
ids after a restart. Used numbers are never given again, even after a rollback.

**Transaction:** `@Transactional` on the method that makes a group of writes. Commit keeps all, rollback keeps none. A
`RuntimeException` leaving the method rolls back. Do not catch it inside. Call it from another bean, and make it `public`.

**Spring Data JDBC:** `@Table("ORDERS")` and `@Id` on the record; `interface OrderRepository extends ListCrudRepository<Receipt, Integer>`;
`findByStudent` becomes a `WHERE`. `findById` gives an `Optional`: `isEmpty()`, then `get()`.

**Never:** number rows in memory. Write `DELETE` with no `WHERE`. Join user text into SQL. Keep the real database under
`target/`. Catch the exception that should roll back.

**Traps seen:** a primary key violation after a restart; `NULL not allowed for column "ID"` on an old table; `CREATE TABLE order` is a
syntax error; `Table "orders" not found (candidates are: "ORDERS")`; a repeated dish leaves half an order without a transaction; a rolled-back id is not reused.
:::
