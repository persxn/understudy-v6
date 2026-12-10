"""Fixes to chapter 6 after a reader review (2026-12-10).
Each pair must match exactly once; the script refuses to write if any does not."""
from pathlib import Path

BOOK = Path(__file__).resolve().parent.parent
EDITS = {
"ch6.md": [
# 1: "a ruled page" -> plain words
(r'''A school register is a ruled page. Each column has a heading.''',
 r'''A school register is a page with lines drawn on it. Each column has a heading.'''),
(r'''Keep the orders on a ruled page in a file on disk: one row for each order''',
 r'''Keep the orders on a page with lines drawn on it, in a file on disk: one row for each order'''),
(r'''- A **table** is a ruled page in a database file:''',
 r'''- A **table** is a page with lines drawn on it, in a database file:'''),
(r'''A table is a ruled page: a row for each order''',
 r'''A table is a page with lines drawn on it: a row for each order'''),

# 2 + 3: the Maven command in a steps table; chmod and the Windows way
(r'''(It prints nothing when it works.) Now a helper file of one line. A file of terminal commands is called a shell script.
Save it as `sql.sh` in the project folder. On Linux or macOS, run `chmod +x sql.sh` once, so that the file may be run:
''',
 r'''::: steps
`./mvnw` | The Maven Wrapper of chapter 2. (On Windows, in Command Prompt or PowerShell, write `mvnw.cmd`.)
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
'''),

# 4: count commands, not "statements", the same way everywhere (the real run has five commands, then a refused sixth)
(r'''**Step 4: four statements.** SQL is written as **statements**: each one is an instruction to the database. The first one
makes the page. Everything after `orders (` is a list of columns, each with a name and what it holds:''',
 r'''**Step 4: five commands.** SQL is written as **statements**: each one is an instruction to the database. Each `./sql.sh`
line below is a terminal command that carries one statement or more. The first command makes the page. Everything after
`orders (` is a list of columns, each with a name and what it holds:'''),
(r'''The second statement adds one row. The values come in the order of the columns, and text is in single quotes:''',
 r'''The second command adds one row. The values come in the order of the columns, and text is in single quotes:'''),
(r'''`Update count: 1`: one row was added. Three more at once, separated by `;`, and then the statement that reads the whole
page back. `*` means "every column":''',
 r'''`Update count: 1`: one row was added. The third command carries three statements, separated by `;`: three more rows. The
fourth command reads the whole page back. `*` means "every column":'''),
(r'''The fourth statement asks a question. `WHERE` keeps only the rows for which a condition is true:''',
 r'''The fifth command asks a smaller question. `WHERE` keeps only the rows for which a condition is true:'''),
(r'''The five statements of this section, as a conversation between the terminal and the table. The page changes only when a
statement changes it.''',
 r'''The five commands of this section, and a sixth that is refused, as a conversation between the terminal and the table. The
page changes only when a statement changes it.'''),
(r'''::: seq title="Four statements and a refusal"''',
 r'''::: seq title="Five commands and a refusal"'''),

# 5: order_lines before it exists
(r'''and each line is one row of a table `order_lines`. After {d} school days''',
 r'''and each line is one row of a table `order_lines` (6.3 makes it). After {d} school days'''),

# index: a tree, not a HashMap
(r'''In chapter 5 a
`List` search looked at about half the items, and a `HashMap` looked at about one. The primary key of a table has a helper
structure, called an index, that works like the map: a lookup by `id` does not read every row. The lab at the end of the
chapter measures it.''',
 r'''In chapter 5 a
`List` search looked at about half the items. The primary key of a table has a helper structure, called an **index**. It
is not a `HashMap`, which works out where a key is. It is a *tree*: the ids are kept in order, and each step of the
search rules out most of the rows, like opening a dictionary in the middle and then choosing one half. A lookup by `id`
walks down a few levels and does not read every row. The lab at the end of the chapter counts the rows read.'''),

# L371: what "wait two seconds" means
(r'''That is why the runs of this chapter wait two seconds before they stop the program. A cut in the power loses at most that
last moment, and never leaves the file broken.''',
 r'''So the runs in this book wait two seconds after the last request, and only then stop Lunchbox: the last change has time to
reach the file. A cut in the power loses at most that last moment, and never leaves the file broken.'''),

# 6.2 step 1: names and parameters
(r'''If the four methods keep their names, the controller
does not know that anything changed. This is why chapter 3 split the program into parts.''',
 r'''If the four methods keep their names and their
parameters, the controller does not know that anything changed. (Step 5 changes one parameter list, and then the
controller changes too.) This is why chapter 3 split the program into parts.'''),

# 6: what is new in OrderStore
(r'''Here it is. All its Java is from earlier chapters. The `Map` is gone. Each method holds
one SQL statement:''',
 r'''Here it is. The `Map` is gone, and each method holds one SQL
statement. Two things in the Java are new: the chain of calls that starts with `jdbc.sql` and goes on with `.param`, and
`Receipt.class`. The table under the code explains each. The rest is from earlier chapters:'''),
(r'''The four methods keep their names, so the controller does not change.''',
 r'''The four methods keep their names and their parameters, so the controller does not change.'''),

# 18: short rows instead of long inline chains; no "..." that looks like Java
(r'''`jdbc.sql("INSERT INTO orders (id, student, total) VALUES (:id, :student, :total)")` | The SQL as text. `:id`, `:student` and `:total` are *names with a colon*: places to be filled in. The call is a chain of method calls, like `ResponseEntity.created(where).body(receipt)` in chapter 4.
''',
 r'''`jdbc.sql(` | **New: a chain of calls.** `sql` takes the SQL text and gives back an object. Calling `.param` on it fills one place and gives back an object again, and the last call, `.update()`, runs the statement. Each call works on what the one before gave back. Chapter 4 had a shorter chain: `ResponseEntity.created(where).body(receipt)`.
`INSERT INTO orders (id, student, total)` | The first half of the SQL text: the table, and its columns in order.
`VALUES (:id, :student, :total)` | The second half: one place for each column. `:id`, `:student` and `:total` are *names with a colon*: places to be filled in.
'''),
(r'''`.query(Receipt.class).list()` | Run a `SELECT`, turn each row into a `Receipt`, and give back a `List<Receipt>`. `Receipt.class` is the class itself, handed over as a value, like `LunchboxApplication.class` in `main` since chapter 2. JdbcClient matches columns to the fields of the record by name: `id`, `student`, `total`.
`List<Receipt> found = … WHERE id = :id` | One order, or none. A list answers both: it has one item, or it is empty.
''',
 r'''`.query(Receipt.class).list()` | Run a `SELECT`, turn each row into a `Receipt`, and give back a `List<Receipt>`.
`Receipt.class` | **New.** The class itself, handed over as a value, like `LunchboxApplication.class` in `main` since chapter 2. It tells JdbcClient which type to build for each row. JdbcClient matches the columns to the fields of the record by name: `id`, `student`, `total`.
`List<Receipt> found` | `find` runs a `SELECT` with `WHERE id = :id`. The answer is one order, or none, and a list holds both: it has one item, or it is empty.
'''),
(r'''`int rows = jdbc.sql("DELETE FROM orders WHERE id = :id")…update();` | The number of rows removed. `0` means that no order had that number, and that is the `404` case. It replaces `orders.remove(id) == null`.''',
 r'''`int rows` | The number that `update()` gives back at the end of the `DELETE` chain: how many rows were removed. `0` means that no order had that number, and that is the `404` case. It replaces `orders.remove(id) == null`.'''),

# 15: name the exception where the first 500 appears
(r'''`500`: the server failed. The log of the server says why:

::: run ch6-s2-second show=server from="org.h2.jdbc.JdbcSQLIntegrityConstraintViolationException" cut=2''',
 r'''`500`: the server failed. The log of the server says why. Spring wraps the database's error in an exception of its own, and
its name is `DuplicateKeyException`: a key was repeated.

::: run ch6-s2-second show=server from="org.springframework.dao.DuplicateKeyException" cut=2'''),

# 7: the controller changes in Piece 32
(r'''It sends the student and the total, and gets the number back:

::: piece Piece 32''',
 r'''It sends the student and the total, and gets the number back. The controller calls `save`, so it changes by two lines:

::: piece Piece 32'''),

# 8: BY DEFAULT
(r'''It starts at 101, as before.
`GeneratedKeyHolder keys''',
 r'''It starts at 101, as before. `BY DEFAULT` means: the database numbers the row by default, that is, when the `INSERT` gives no `id`. If an `INSERT` does give an `id`, H2 uses that one. (`ALWAYS`, the other choice, refuses an `id` from the program with an error.)
`GeneratedKeyHolder keys'''),

# 9: getKey()
(r'''Take the number out. `getKey()` gives a `Number`; `intValue()` makes it an `int`.''',
 r'''Take the number out. `getKey()` gives the key as a `Number`. `Number` is a general type: `Integer` and `Long` are special kinds of it (chapter 4). Java does not know which kind the database used, so `intValue()` asks for it as a plain `int`.'''),

# 10: where total and the id come from now
(r'''`orderStore.save(request.student(), total)` | The controller asks the store to save, and uses the receipt that comes back. `OrderService.nextNumber()` and its counter are deleted: nothing in memory hands out numbers any more.''',
 r'''`int total = orderService.total(request.lines());` | Unchanged: the total still comes from `OrderService`, as in chapter 5.
`Receipt receipt = orderStore.save(request.student(), total);` | The id no longer comes from `OrderService`. The controller asks the store to save, and the receipt that comes back already holds the number the database made. `nextNumber()` and its counter are deleted from `OrderService`: nothing in memory hands out numbers any more.'''),

# 19: the stale-file trap, in plain words
(r'''The identity version of `schema.sql` is put on the
database file of the previous version (copied here from the earlier project), where `orders` already exists without an
identity column. `CREATE TABLE IF NOT EXISTS` sees the table and does nothing. Then a POST arrives:''',
 r'''Your old file already has the old
table, so the new `schema.sql` does nothing: `CREATE TABLE IF NOT EXISTS` sees that `orders` is there and skips it. Here the
new version is started on the file that Step 3 made (copied from the earlier project), where `orders` has no identity
column. Then a POST arrives:'''),
(r'''`NULL not allowed for column "ID"`: the old table has no one to number its rows. The fix while learning is to delete the
database file (`target/lunchbox.mv.db`) and start again. Changing a table that holds real data is a job for a tool called a
migration tool, which a real service uses.''',
 r'''`NULL not allowed for column "ID"`: the new `save` sends no `id`, and the old table has nothing that makes one. The fix
while learning is to delete the database file (`target/lunchbox.mv.db`) and start again. Changing a table that holds real
data is a job for a tool called a migration tool, which a real service uses.'''),

# 20: trap title says what the text says
(r'''**Stopping the program with its file in use.** An H2 file is opened by one program at a time. If a second program, for
example `sql.sh`, opens the same file while Lunchbox is running, it will be refused. Stop Lunchbox first.''',
 r'''**Opening the file while Lunchbox is running.** An H2 file is opened by one program at a time. If a second program, for
example `sql.sh`, opens the same file while Lunchbox is running, H2 refuses it with `Database may be already in use`. Stop
Lunchbox first.'''),

# technical: H2's dialect
(r'''a change of the `url`, the user name and a dependency. The SQL of this chapter works in both.''',
 r'''a change of the `url`, the user name and a dependency. But the SQL of this chapter is H2's dialect, its own way of writing
some parts, and a few things would change. `NO CACHE` is an H2 word, and PostgreSQL writes that setting differently. The
table name that 6.3 writes in capitals (`ORDERS`) comes from H2, which turns names without quotes into capitals, and
PostgreSQL turns them into lower case. `SYSTEM_RANGE` in the lab is H2 only, and PostgreSQL has `generate_series`.
`CREATE TABLE`, `INSERT`, `SELECT`, `WHERE` and `DELETE` are the same.'''),

# ---------------- 6.3 ----------------
# 11: count the writes
(r'''`order_lines`. Saving an order is now several writes. What if the third write fails? What is left in the database? And
now that the SQL is so regular, can Spring write the simple parts for us?''',
 r'''`order_lines`. Saving an order is now several writes: one for the order, and one for each line. What if the last write
fails? What is left in the database? And now that the SQL is so regular, can Spring write the simple parts for us?'''),

# 12 + 11 + 15: Step 2
(r'''**Step 2: break it.** Asha taps Idli twice, and the phone sends three lines: Idli × 2, Dosa × 1, and Idli × 1 again.
The third line repeats a dish of the same order, and the primary key of `order_lines` refuses it. Send it, and then ask for
all orders:''',
 r'''**Step 2: break it.** Asha adds Idli, then Dosa, then Idli again. The phone sends three lines: Idli × 2, Dosa × 1, and
Idli × 1 again. The third line repeats a dish of the same order, and the primary key of `order_lines` refuses it. That is
four writes: the order, and then its three lines, and the last one fails. Send it, and then ask for all orders:'''),
(r'''The phone got `500`, so as far as Asha knows, nothing was saved. But the list holds an order for Asha, with id 101. The''',
 r'''The phone got `500`, so as far as Asha knows, nothing was saved. The server log has the `DuplicateKeyException` of 6.2
again, now for the pair (order, dish) of `order_lines`. But the list holds an order for Asha, with id 101. The'''),

# 11 + 13: Step 3
(r'''What Lunchbox wants is "all three writes, or none". A database can do that.
It calls the group a *transaction*: the database starts one, the writes inside it are only *tentative*, and then either''',
 r'''What Lunchbox wants is "all four writes, or none". A database can do that.
It calls the group a *transaction*: the database starts one, the writes inside it are *not final yet*, and then either'''),

# technical: which exceptions roll back; annotation type
(r'''If the method throws an exception, Spring rolls back. The code of the method is the same, and the `JdbcClient` calls inside it join the transaction.''',
 r'''If the method throws a `RuntimeException` (an unchecked exception, chapter 4) or an `Error`, Spring rolls back. A checked exception does not roll back by default. The code of the method is the same, and the `JdbcClient` calls inside it join the transaction.'''),
(r'''| An annotation is a class too (chapter 2), so it needs an import.''',
 r'''| `Transactional` is an annotation *type* (chapter 2). It lives in another package, so it needs an import, like any class.'''),

# 14: delete the old file first
(r'''Run the same bad request against this version, then list the orders, place a good order, and list again:''',
 r'''Stop Lunchbox and delete the old file `target/lunchbox.mv.db` first, so that the half order of Step 2 is gone. (If you keep
the file, the first list still shows that old order 101.) Then run the same bad request against this version, list the
orders, place a good order, and list again:'''),

# entity: "match a row"
(r'''plain: A class whose objects are the rows of one table. Its fields are the columns, and the field marked `@Id` is the primary key.''',
 r'''plain: A class whose objects each match one row of a table. Its fields match the columns, and the field marked `@Id` is the primary key.'''),
(r'''plain: In Spring Data, an interface that you write with only method names and no code. Spring makes the class behind it at start, and writes the SQL from the names.''',
 r'''plain: In Spring Data, an interface that you write with no code in it. Spring makes the class behind it at start. The class already has methods such as `save` and `findById`, and Spring writes their SQL.'''),

# 11 + 13: the watch
(r'''The same three writes, with and without a transaction around them.''',
 r'''The four writes of the bad order, inside a transaction. Without the transaction there is no `begin` and no `rollback`, and
the first three writes stay (Step 2).'''),
(r'''The order row. The database holds it as tentative.''', r'''The order row. Not final yet.'''),
(r'''First line: tentative too.''', r'''First line: not final yet.'''),
(r'''Second line: tentative too.''', r'''Second line: not final yet.'''),
(r'''Every tentative write is thrown away.''', r'''Every write that was not final yet is thrown away.'''),

# 15 + 16: the why block keeps only the transaction reasons; Optional, JPA and the proxy move to where they are taught
(r'''When Spring creates the `OrderStore` bean (chapter 3), it
does not hand out the object itself. It wraps it in a stand-in object, a *proxy*: a class of the same type, made at start,
that holds the real one inside. A call to `save` goes to the proxy. The proxy starts a transaction on one connection, calls
the real `save`, and then commits or rolls back. Every `jdbc` call inside uses that same connection, so the database
sees one group. You wrote nothing of this. This is how annotations and reflection (chapter 2) are put to work. Chapter 8
builds such a wrapper by hand.''',
 r'''When Spring creates the `OrderStore` bean (chapter 3), it puts
a stand-in object in front of it. A call to `save` reaches the stand-in first. The stand-in starts a transaction on one
connection to the database, calls the real `save`, and then commits or rolls back. Every `jdbc` call inside uses that same
connection, so the database sees one group. You wrote nothing of this. "Under the hood" below names the stand-in.'''),
(r'''The proxy catches whatever leaves the method. A `RuntimeException`, such as
the `DuplicateKeyException` here, means "something went wrong", so the proxy rolls back. (An exception that Java forces
you to catch, a *checked* exception, does not roll back by default. That is a real trap of Spring.)''',
 r'''The stand-in sees whatever leaves the method. A `RuntimeException`, such as
the `DuplicateKeyException` of Step 2, means "something went wrong", so it rolls back. So does an `Error`. (An exception
that Java forces you to catch, a *checked* exception, does not roll back by default. That is a real trap of Spring.)'''),
(r'''Two writes that belong together need the group.

**Why Spring Data JDBC, and not JPA (the Java Persistence API)?** Both give you a repository. JPA, which Hibernate implements, keeps a "session" of objects in
memory, tracks which have changed, and writes SQL later, at moments you do not choose. It loads related rows on demand.
It is powerful, and it takes weeks to understand. Spring Data JDBC has none of that: one `save` is one `INSERT` or
`UPDATE`, right then, with no hidden state. Its entity can be a plain `record`, and its SQL can be read in the log. For a
reader who has just written SQL by hand, that is the simplest honest step. The repository interface you write is almost
the same in JPA, so what you learn here carries over.

**Why `Optional<Receipt>` from `findById`?** Chapter 5 showed the trap in `Map.get`: it returns `null` for a missing key,
and a `null` used as a number crashes. `findById` is made not to do that. It returns an **`Optional`**: a box that holds one
`Receipt`, or holds nothing. You cannot use the box as a `Receipt`. You must ask `isEmpty()` first, and then `get()` the
item. The missing case is then in the type, where the compiler can remind you of it.
:::''',
 r'''Two writes that belong together need the group.
:::'''),

# Step 4: Optional is taught in the steps row where find uses it; entity wording; the lines stay in our SQL
(r'''First, a class for the rows of the
table: an *entity*. Our `Receipt` will do, with two annotations on it. Second, an interface with no code in it: a
*repository*.

A word first about `Optional`, which the new `find` uses. It is a box that holds one item or nothing. It is
what `Map.get` should have been: you ask the box `isEmpty()`, and only if the answer is `false` do you take the item out with
`get()`. A missing order is then a state you must handle. No `null` can be used by mistake.

::: piece Piece 35''',
 r'''First, a class whose objects
match the rows of the table: an *entity*. Our `Receipt` will do, with two annotations on it. Second, an interface with no
code in it: a *repository*. The lines stay in our own SQL: Spring Data does the table `orders`, and `JdbcClient` does
`order_lines`.

::: piece Piece 35'''),
(r'''goal: Replace the `SELECT`, `INSERT` and `DELETE` of the `orders` table by a repository, and add `GET /students/{name}/orders` without writing a loop.''',
 r'''goal: Replace the `SELECT`, `INSERT` and `DELETE` of the `orders` table by a repository. (A side note after the run adds `GET /students/{name}/orders`, with no loop.)'''),

(r'''`List<Receipt> findByStudent(String student);` | A method with no body. Spring reads the name: *find*, *by*, the field `student`. It makes `SELECT … WHERE student = ?` itself. This is called a derived query.''',
 r'''`List<Receipt> findByStudent(String student);` | A method with no body, for the new address. Spring writes its SQL from the name. This is a side note, explained after the run.'''),
(r'''`Optional<Receipt> found = orders.findById(id);` | The box of the story above. `isEmpty()` is `true` when the order does not exist, and then we throw the same exception as before.''',
 r'''`return orders.findAll();` | All the rows of `orders`, as a `List<Receipt>`. Spring writes no `ORDER BY`, so the order is not promised (see 6.2's *why*). If the order matters, sort the list, or use a query that says `ORDER BY`.
`Optional<Receipt> found = orders.findById(id);` | **New: `Optional`.** `findById` gives back an `Optional<Receipt>`: a box that holds one `Receipt`, or holds nothing. A missing order is an empty box, and not a `null` like the missing key of `Map.get` in chapter 5.
`if (found.isEmpty()) {` | `isEmpty()` is `true` when the box holds nothing: the order does not exist. Then we throw the same exception as before.
`return found.get();` | Take the `Receipt` out of the box. `get()` on an empty box throws a `NoSuchElementException`, so check `isEmpty()` first, as here.
`orders.existsById(id)` and `orders.deleteById(id)` | Is there a row with this id? Delete the row with this id. `remove` checks first, so that a missing order still gives the `404`.'''),

# 17: show the property lines; side notes; what the log shows
(r'''Spring Data wrote the SQL. To see it, the settings now ask the log to show every statement. This is the log of the
first order, and then of the two reads:''',
 r'''Spring Data wrote the SQL. To see it, add two lines to `application.properties`:

::: code code/ch6/s7/src/main/resources/application.properties title=application.properties from=code/ch6/s5/src/main/resources/application.properties
:::

::: steps
`logging.level.org.springframework.jdbc.core.JdbcTemplate=DEBUG` | Show a log line for every SQL statement that `JdbcTemplate` runs. `JdbcTemplate` is the class under `JdbcClient` (6.2, "Under the hood"), and Spring Data JDBC uses it too. `DEBUG` is a more detailed level than the usual one.
`logging.pattern.console=%msg%n` | Print only the message of each log line, with no date and no thread name, so that each statement is short.
:::

This is the log of the first order, and then of the two reads:'''),
(r'''The last two are the reads. The one for Asha has
`WHERE "ORDERS"."STUDENT" = ?`: that came from the *name* `findByStudent`.
:::''',
 r'''The last two are the reads.

**Side note: a method with only a name.** The read for Asha has `WHERE "ORDERS"."STUDENT" = ?`. Nobody wrote it. Spring read
the name `findByStudent` (*find*, *by*, the field `student`) and made the `SELECT`. This is called a *derived query*. You can
skip it: nothing else in the chapter needs it.

**Side note: JPA.** JPA (the Java Persistence API) is an older, bigger tool with the same kind of repository. It keeps a
hidden session of objects in memory and writes the SQL later, at moments you do not choose. Spring Data JDBC, which Lunchbox
uses, sends one statement for each `save`, right then, so you can read it in the log, and what you learn about repositories
carries over to JPA.
:::'''),

# quiz: the repository, not the derived query
(r'''q: A Spring Data repository has the method `List<Receipt> findByStudent(String student);` and no other code for it. What makes it work?
choice: Spring reads the method's name and writes `SELECT … WHERE student = ?` itself.
choice: Java finds the matching rows with a loop when the program starts.
choice: You must also write the SQL in a `.sql` file named `findByStudent`.
answer: 1
mistake: 3 => No file is needed. The name of the method *is* the instruction.
hint: Look at the SQL in the log above.
hint: What in the method tells Spring which column to compare?
solution: Spring Data reads the name: *find*, *by*, the field `student`. It builds the `SELECT` with a `WHERE` on that column.''',
 r'''q: `OrderStore` calls `orders.save(...)` and `orders.findById(...)`, but nobody in Lunchbox writes a class that has these methods. Why does the call work?
choice: Spring makes the class behind the `OrderRepository` interface when Lunchbox starts, and that class has these methods.
choice: `save` and `findById` are keywords of Java, which work on every interface.
choice: Java writes the class when `OrderRepository.java` is compiled.
answer: 1
mistake: 2 => A keyword is part of the Java language. `save` is a method that `ListCrudRepository` offers.
hint: Who supplies the methods of `ListCrudRepository`?
hint: Look at the word "Repository" in "Official names".
solution: Spring Data makes the class behind the interface at start. That class has `save`, `findById` and the other methods.'''),

# 7: the controller claim at the end of Piece 35
(r'''The same `404` and the same problem detail as in chapter 5. The store changed completely, and its callers did not notice.
This works because the four method names did not change in 6.2.''',
 r'''The same `404` and the same problem detail as in chapter 5. Inside, the store changed a lot. The controller still calls
`all()`, `find`, `save` and `remove` as before this step, and it got only one new method, for `/students/{name}/orders`.'''),

# traps: the stand-in
(r'''The proxy stands in front of the bean. A call from another
bean goes through it. A call from one method of `OrderStore` to another method of the *same* class goes straight to the real
object, and skips the proxy: that inner method gets no transaction of its own.''',
 r'''A stand-in object (a *proxy*, see "Under the hood") stands in
front of the bean. A call from another bean goes through it. A call from one method of `OrderStore` to another method of
the *same* class goes straight to the real object, and skips the stand-in: that inner method gets no transaction of its own.'''),
(r'''returned normally, the proxy would see a normal end and **commit**.''',
 r'''returned normally, the stand-in would see a normal end and **commit**.'''),

# hood: the proxy is explained here
(r'''::: hood A transaction is a promise with four parts, and the repository is a proxy too
The database promises four things''',
 r'''::: hood The proxy behind `@Transactional`, the four promises of a transaction, and the repository
The stand-in in front of `OrderStore` is called a **proxy**: an object of the same type, made when Spring starts, with the
real `OrderStore` inside. A call to `save` reaches the proxy, which starts the transaction, calls the real `save`, and then
commits or rolls back. This is how annotations and reflection (chapter 2) are put to work. Chapter 8 builds such a wrapper
by hand.

The database promises four things'''),

# keep, cards, whole
(r'''A **repository** is an interface with no code. Spring writes `save`, `findById`, and any `findBy…` method from its name. Spring Data JDBC does one `INSERT` for one `save`: no hidden state.''',
 r'''A **repository** is an interface with no code. Spring makes the class behind it, with `save`, `findAll`, `findById` and `deleteById`. Spring Data JDBC does one `INSERT` for one `save`: no hidden state.'''),
(r'''An **entity** is the class of a table's rows: `@Table`, and `@Id` on the key. `findById` returns an `Optional`: a box with an item or nothing, never `null`.''',
 r'''An **entity** is a class whose objects match the rows of a table: `@Table`, and `@Id` on the key. `findById` returns an `Optional`: a box with an item or nothing, never `null`. Check `isEmpty()` before `get()`.'''),
(r'''What is a repository in Spring Data? || An interface with no code. Spring makes the class, and writes SQL from the method names.
What does `findByStudent` become? || `SELECT … WHERE student = ?`.''',
 r'''What is a repository in Spring Data? || An interface with no code. Spring makes the class behind it, and writes the SQL for `save`, `findById` and the rest.
Why call `isEmpty()` before `get()` on an `Optional`? || `get()` on an empty box throws a `NoSuchElementException`.'''),
(r'''makes a proxy start the transaction before the method and commit after a normal end''',
 r'''makes Spring start the transaction before the method and commit after a normal end'''),

# paper
(r'''(c) A proxy starts a
transaction before `save`. When an exception leaves the method, the proxy rolls it back (2).''',
 r'''(c) Spring puts a
stand-in object (a proxy) in front of `OrderStore`. It starts a transaction before `save`, and when an exception leaves the
method, it rolls the transaction back (2).'''),
(r'''**Q5. (5 marks)** `OrderRepository extends ListCrudRepository<Receipt, Integer>` has the method
`List<Receipt> findByStudent(String student);`. Who writes the body, and how is the SQL decided? Give one reason to choose Spring Data JDBC
and not JPA for Lunchbox.''',
 r'''**Q5. (5 marks)** `OrderRepository extends ListCrudRepository<Receipt, Integer>`, and nobody writes a class for it. Who
makes the class, and what can `OrderStore` call on it without writing SQL? Give one reason to choose Spring Data JDBC and
not JPA for Lunchbox.'''),
(r'''No one writes a body: Spring makes the class when it starts (2). It reads the method name, *find by student*, and builds a `SELECT` with
`WHERE student = ?` (2). One reason, such as one `save` is one statement, or there is no hidden session (1).''',
 r'''Spring makes the class when it starts (2). `OrderStore` can call `save`, `findAll`, `findById`, `existsById` and
`deleteById`, and Spring writes the SQL for them (2). One reason, such as one `save` is one statement, or there is no hidden
session (1).'''),

# lab: a tree, and the exact scanCount
(r'''## Lab: does a table search like a list or like a map?''',
 r'''## Lab: how many rows does a search read?'''),
(r'''**3. Explain it.** The `id` lookup read {= grab("ch6-lab-plan", r"scanCount: (\d+)", 0) =} rows. The `student` lookup read {= grab("ch6-lab-plan", r"scanCount: (\d+)", 1) =}: every row of the table, once. The first works like
the `HashMap` of chapter 5, the second like the `for` loop over a `List`. The primary key has an index, and `student` has
none. The cost of the loop is the length of the table, and 100,000 rows are a small table for a database.''',
 r'''**3. Explain it.** The `id` lookup shows `scanCount` {= grab("ch6-lab-plan", r"scanCount: (\d+)", 0) =}. The `student` lookup shows {= grab("ch6-lab-plan", r"scanCount: (\d+)", 1) =}. Each
`scanCount` is one more than the rows read: H2 also counts the last step, which finds that nothing is left. So the `id`
lookup read one row. The `student` lookup read all 100,000 rows of the table, one after the other, like the `for` loop over a
`List` in chapter 5. The primary key has an index, a tree of the ids, so the first lookup walks down it and reads one row.
`student` has no index, so the database must read every row. The cost of the loop is the length of the table, and 100,000
rows are a small table for a database.'''),
(r'''The plan now names the index, and `scanCount` is {= grab("ch6-lab-index", r"scanCount: (\d+)", 1) =}. An index makes reads fast''',
 r'''The plan now names the index, and `scanCount` is {= grab("ch6-lab-index", r"scanCount: (\d+)", 1) =}: one row, as for the primary key. An index makes reads fast'''),
(r'''a lookup by an indexed column costs about one step, whatever the size, and a lookup by a column with no index
reads every row.''',
 r'''a lookup by an indexed column reads only a few rows, even in a big table, and a lookup by a column with no index
reads every row.'''),

# second pass, after the first build: PowerShell explained at first use; no "repositories"; a stray ":::" shown on the page;
# no "..." that looks like Java in the Piece 34 hints
(r'''(On Windows, in Command Prompt or PowerShell, write `mvnw.cmd`.)''',
 r'''(On Windows, in Command Prompt or in PowerShell, another terminal that comes with Windows, write `mvnw.cmd`.)'''),
(r'''so you can read it in the log, and what you learn about repositories
carries over to JPA.
:::''',
 r'''so you can read it in the log. What you learn about a repository here
carries over to JPA.'''),
(r'''just above `public Receipt save(...)`.''', r'''just above `public Receipt save`.'''),
(r'''Leave the `jdbc.sql(...)` calls as they are.''', r'''Leave the `jdbc.sql` calls as they are.'''),
# third pass: the JPA note is two sentences; no "..." or "…" that looks like Java in a code span
(r'''**Side note: JPA.** JPA (the Java Persistence API) is an older, bigger tool with the same kind of repository. It keeps a
hidden session of objects in memory and writes the SQL later, at moments you do not choose. Spring Data JDBC, which Lunchbox
uses, sends one statement for each `save`, right then, so you can read it in the log. What you learn about a repository here
carries over to JPA.''',
 r'''**Side note: JPA.** JPA (the Java Persistence API) is a bigger tool with the same kind of repository, but it keeps a hidden
session of objects in memory and writes the SQL later, at moments you do not choose. Spring Data JDBC, which Lunchbox uses,
sends one statement for each `save`, right then, so you can read it in the log.'''),
(r'''`for (OrderLine line : lines) { … }` | One `INSERT` for each line, with the order's new id.''',
 r'''`for (OrderLine line : lines) {` | The loop of chapter 5, over the lines. Inside it, one `INSERT` for each line, with the order's new id.'''),
(r'''Spring's short front for it: `sql(...)`, `param(...)`, then `update()` or `query(Receipt.class).list()`.''',
 r'''Spring's short front for it: `sql`, then `param` for each place, then `update()` or `query(Receipt.class).list()`.'''),
(r'''q: `OrderStore` calls `orders.save(...)` and `orders.findById(...)`, but nobody''',
 r'''q: `OrderStore` calls `orders.save` and `orders.findById`, but nobody'''),
(r'''`@Table("ORDERS")` | This record is a row of the table `ORDERS`.''',
 r'''`@Table("ORDERS")` | The objects of this record match the rows of the table `ORDERS`.'''),
],
"outlines/ch6.toml": [
(r'''a register (a ruled page).''', r'''a register (a page with lines drawn on it).'''),
(r'''#       Optional<Receipt> (NEW: feature `optional`, taught here with the null problem of ch5's Map.get).''',
 r'''#       Optional<Receipt> (NEW: feature `optional`, taught in the steps row where `find` first uses it, with the null problem of ch5's Map.get).
#   6.3 is kept small: transactions and the repository (with its entity) are the core. The proxy is a "stand-in" in the text and
#       is named only in the Under-the-hood fold. Derived queries and JPA are two short, labelled side notes.'''),
(r'''picture = "a register: a ruled page with one column per fact (id, student, total) and one row per order; four SQL statements write and read it"''',
 r'''picture = "a register: a page with lines drawn on it, one column per fact (id, student, total) and one row per order; five terminal commands carry the SQL that writes and reads it"'''),
(r'''and the third write fails.''', r'''and the last write fails.'''),
(r'''glossed = []
words = []

[[section]]
id = "jdbc"''',
 r'''glossed = []
words = ["powershell"]

[[section]]
id = "jdbc"'''),
],
}

# Pairs before this number have been applied by an earlier run (some were reworded by later pairs), so a pair that no longer
# matches is skipped. Every pair from this number on must match exactly once.
FIRST_NEW_PAIR = {"ch6.md": 77, "outlines/ch6.toml": 99}

problems = []
results = {}
for name, pairs in EDITS.items():
    path = BOOK / name
    text = path.read_text(encoding="utf-8", newline="")
    for i, (old, new) in enumerate(pairs, 1):
        n = text.count(old)
        if n == 1:
            text = text.replace(old, new)
        elif n == 0 and i < FIRST_NEW_PAIR[name]:
            pass  # applied (or later reworded) by an earlier run of this script
        else:
            problems.append(f"{name} pair {i}: matches {n} times: {old[:80]!r}")
    results[path] = text

if problems:
    print("REFUSING TO WRITE:")
    print("\n".join(problems))
    raise SystemExit(1)
for path, text in results.items():
    path.write_text(text, encoding="utf-8", newline="")
    print("wrote", path)
