+++
num = 9
title = "Security"
promise = "After this chapter you can explain why Lunchbox keeps no password, only a salted and slow fingerprint of it, and you can make it do so with BCrypt. You can log a student in with HTTP Basic, give canteen staff powers that students do not have, tell a 401 from a 403, and say where Spring Security's filters stand next to the filters of chapter 8. Last, you can attack your own app, find an open endpoint and a password in a log, and close both with a script that proves it."
time = "90 minutes"
+++

::: open
**The story so far.** Lunchbox 0.8 has a menu, orders in a table, settings, and a chain of filters. It has one more thing, and it is
a problem: it trusts everybody. Any phone can read every order, and any phone can cancel any order. Chapter 7 ended with this
sentence: "anyone may read and cancel any order (chapter 9)". The canteen's staff must be able to do these things. The 600 students must not.

Two questions have to be answered about every request, in this order. **Who are you?** And then **may you do this?** To answer the first
one, Lunchbox needs to know each student's password. To answer it safely, Lunchbox must *not* keep the passwords. 9.1 and 9.2 show how to do that.
9.3 and 9.4 put the two questions in front of the controllers.

**The one picture of this chapter: a door and a sign.** Think of a guard at a door. The guard asks "who are you?" and checks the
answer against a book. The guard's book holds a fingerprint of each person, not the person. If the guard cannot tell who you are, you are turned
away with **401**. Inside, each room has a sign that says which kind of person may enter. If you are known but the sign says no, you are turned away with
**403**.

::: svg caption="A request meets two questions. The first is who you are (9.1 to 9.3). The second is whether you may do this (9.4). A request that fails the first gets 401. A request that passes the first and fails the second gets 403."
<svg viewBox="0 0 360 300" role="img" aria-label="A request goes through two checks. The request carries a name and a password. Check 1, the door, asks who you are, by comparing the typed password with a stored fingerprint; if the person is not known, the answer is 401. Check 2, the sign on the room, asks whether the role of the person may do this; if not, the answer is 403. A request that passes both reaches the controller method, which answers 200 or 201.">
<g font-size="13">
<rect x="14" y="8" width="210" height="42" rx="8" fill="#63e6be" stroke="#141414" stroke-width="3"/>
<text x="119" y="26" text-anchor="middle" font-weight="800" style="fill:#141414">Request</text>
<text x="119" y="43" text-anchor="middle" font-size="11.5" style="fill:#141414">carries a name and a password</text>
<path d="M119 50 V70" class="stroke" stroke-width="3" fill="none"/><path d="M113 64 l6 8 l6 -8" class="stroke" stroke-width="3" fill="none"/>
<rect x="14" y="72" width="210" height="62" rx="8" fill="#ffe066" stroke="#141414" stroke-width="3"/>
<text x="119" y="91" text-anchor="middle" font-weight="800" style="fill:#141414">The door: who are you?</text>
<text x="119" y="108" text-anchor="middle" font-size="11.5" style="fill:#141414">typed password against the</text>
<text x="119" y="123" text-anchor="middle" font-size="11.5" style="fill:#141414">stored fingerprint (9.1 to 9.3)</text>
<path d="M224 103 H252" class="stroke" stroke-width="3" fill="none"/><path d="M246 97 l8 6 l-8 6" class="stroke" stroke-width="3" fill="none"/>
<rect x="256" y="86" width="90" height="34" rx="8" fill="#ff8787" stroke="#141414" stroke-width="3"/>
<text x="301" y="108" text-anchor="middle" font-weight="800" style="fill:#141414">401</text>
<path d="M119 134 V154" class="stroke" stroke-width="3" fill="none"/><path d="M113 148 l6 8 l6 -8" class="stroke" stroke-width="3" fill="none"/>
<rect x="14" y="156" width="210" height="62" rx="8" fill="#74c0fc" stroke="#141414" stroke-width="3"/>
<text x="119" y="175" text-anchor="middle" font-weight="800" style="fill:#141414">The sign: may you do this?</text>
<text x="119" y="192" text-anchor="middle" font-size="11.5" style="fill:#141414">the role of the person against</text>
<text x="119" y="207" text-anchor="middle" font-size="11.5" style="fill:#141414">the rule for this address (9.4)</text>
<path d="M224 187 H252" class="stroke" stroke-width="3" fill="none"/><path d="M246 181 l8 6 l-8 6" class="stroke" stroke-width="3" fill="none"/>
<rect x="256" y="170" width="90" height="34" rx="8" fill="#ff8787" stroke="#141414" stroke-width="3"/>
<text x="301" y="192" text-anchor="middle" font-weight="800" style="fill:#141414">403</text>
<path d="M119 218 V238" class="stroke" stroke-width="3" fill="none"/><path d="M113 232 l6 8 l6 -8" class="stroke" stroke-width="3" fill="none"/>
<rect x="14" y="240" width="210" height="42" rx="8" fill="#fff" stroke="#141414" stroke-width="3"/>
<text x="119" y="258" text-anchor="middle" font-weight="800" style="fill:#141414">The controller method</text>
<text x="119" y="274" text-anchor="middle" font-size="11.5" style="fill:#141414">runs, and answers 200 or 201</text>
</g>
</svg>
:::

A note on words. In this chapter a **door** is the check of who you are, and a **sign** is the check of what you may do. A **thief** is anyone
who has a copy of Lunchbox's data without being allowed to. A **guess** is one password that a thief tries.

::: readiness
In chapter 7, where did the payment key live, and why not in a file in Git? || In the environment of the running program. A repository keeps every old version of every file, so a key that was committed once stays in it. 9.1 asks the same question about a student's password. || hash
What does a status code that starts with 4 tell a client (chapter 1)? || That the client made the mistake. 9.3 and 9.4 use two of them, 401 and 403, for two different mistakes. || login
In what order do the filters of Lunchbox 0.8 see a request (chapter 8)? || The one with the lower `@Order` number sees it first. 9.4 puts Spring Security's filters among them, by the same numbers. || roles
What does `stored.equals(typed)` compare, and what would `stored == typed` compare (chapter 1)? || `equals` compares the letters. `==` asks whether it is the very same object. 9.1 shows a login that fails because of this. || hash
:::
:::

## 9.1 A fingerprint, not the password
{id=hash teaches=hash,salt needs=array,string,exception,map,utf-8,secret time=20}

::: already
Can you say why a program keeps a fingerprint of a password and not the password, and what a salt does? Then
[skip to 9.2](#slow).
:::

::: question
On Monday a thief copies the table of logins of Lunchbox: 600 students, each with a name and a password. Students use one password in many
places, so the thief now holds 600 working passwords, and not only for Lunchbox. If the table holds the passwords as typed, a copy of it is a disaster. What can
Lunchbox keep *instead* of the password, so that it can still say "yes, that is Asha's password" when Asha types it?
:::

::: breath
A **hash** is a short code that a one-way recipe makes from a text. The same text always gives the same code, and there is no known practical way to run the recipe
backwards. Lunchbox keeps the code of the password, and checks a typed password by making its code and comparing the two codes.
:::

::: build
**Step 1: one text in, one fingerprint out.** Java has the recipe already, in the JDK, so there is nothing to add to a `pom.xml`. The class is
`MessageDigest`. Java calls the result a **digest**. We call it a **fingerprint**: a code that stands for a text, as a fingerprint stands for a person.

Three small things in the code need a word first. A hash recipe works on numbers, not on letters, so the text is turned into **bytes**
first (a byte is a small number, one of 256 values; chapter 1 showed how UTF-8 turns characters into bytes). The recipe gives back bytes too. A
byte is not readable, so `HexFormat` writes each byte as two characters, taken from the 16 characters `0` to `9` and `a` to `f`. This way of writing
a number with 16 digits is called **hexadecimal**, or hex. And `getInstance` can fail when the recipe's name is unknown, so the method says
`throws Exception` (chapter 4): it does not handle the failure, it passes it on.

::: piece Piece 46: a fingerprint of a text
::: code code/ch9/h/Fingerprint.java title=Fingerprint.java
:::

::: steps
`MessageDigest.getInstance("SHA-256")` | Choose the recipe. **SHA-256** (the Secure Hash Algorithm, with a result of 256 bits) is one well-known hash recipe. The text in the quotes is its name, spelt exactly.
`text.getBytes(StandardCharsets.UTF_8)` | Turn the text into bytes, with the UTF-8 rule of chapter 1.
`digest.digest(...)` | Run the recipe. It returns the fingerprint as an array of bytes.
`HexFormat.of().formatHex(bytes)` | Write those bytes as hex characters, so a person can read and store them.
`static String hash(String text)` | A method that belongs to the class, so `Fingerprint.hash("idli123")` needs no object. The next programs use it.
`hash("idli123")` twice, then `idli124`, then `Idli123` | The experiment: the same text twice, and two texts that differ by one character.
`.length()` | How many characters the fingerprint has, for a short text and for a long one.
:::
:::

::: run ch9-h-fingerprint
:::

Read it:

- The first two lines have the **same text**, and the same fingerprint, character for character.
- `idli124` differs from `idli123` by one digit. `Idli123` differs by one capital letter. Each of their fingerprints looks unlike the first one. A tiny change in the text
  changes the fingerprint everywhere, so a fingerprint that looks close to another tells you nothing.
- The last two lines: a seven-letter password and a whole sentence both give a fingerprint of {= grab("ch9-h-fingerprint", r"first fingerprint: (\d+)", 0) =} characters.
  The length of a fingerprint is fixed, so it cannot hold the text. There are many more texts than fingerprints, so many texts share one fingerprint, and the fingerprint alone cannot say which of them was typed. And there is no known practical way to find even one text for a given fingerprint of this recipe, except by guessing (9.2).

**Step 2: a login that keeps no password.** Lunchbox does two things with a password. It *registers* it once, and it *checks* it at every login. Register keeps the fingerprint.
Check makes the fingerprint of what was typed and compares it with the stored one. The table is a `Map` of chapter 5, from a name to a text:

::: piece Piece 47: register and log in with fingerprints
::: code code/ch9/h/Login.java title=Login.java
:::

::: steps
`static Map<String, String> table` | The stored data: a name, and its fingerprint. This is what a thief would copy. Here it is a map in memory. In 9.2 it is a table in the database.
`table.put(name, Fingerprint.hash(password))` | Register: keep the fingerprint. The password itself is never stored.
`stored != null && stored.equals(...)` | Check: there is a row for the name, and the stored fingerprint equals the fingerprint of the typed text. A name with no row gives `false`.
`java Login.java` finds `Fingerprint` | Java 25 can run a file that uses a class from another file in the same folder, so `Fingerprint.java` must lie beside `Login.java`.
:::
:::

::: run ch9-h-login
:::

The table holds `asha=` and then {= grab("ch9-h-login", r"asha=(\w{12})", 0) =}… and so on, up to {= grab("ch9-h-fingerprint", r"first fingerprint: (\d+)", 0) =} characters. It does not hold `idli123`. A thief who copies this line has nothing to type into the login. The right password gives `true`, a wrong one gives `false`.

**Step 3: the same password gives the same fingerprint.** That is what makes the check work, and it is also a weakness. Ravi and Asha both chose `idli123`.
Many people choose easy passwords, and many choose the same ones. Here is a thief with the stolen table. He makes a list of common passwords, makes the
fingerprint of each one *once*, and then looks up each stolen fingerprint in his list:

::: piece Piece 48: a thief with a list
::: code code/ch9/h/Thief.java title=Thief.java
:::

::: steps
`stolen.put(...)` three times | The stolen table: Asha and Ravi with the same password, Meera with a long one that is not on any list.
`String[] common = { ... }` | The thief's list of five common passwords. A real list is much longer. Five is enough to see the idea.
`lookup.put(Fingerprint.hash(word), word)` | The list turned around: a fingerprint is the map key, and the password is the value. The thief makes each fingerprint once.
`lookup.get(stored)` | Look one stolen fingerprint up. `null` means "not in the list", as in chapter 5.
`stored.substring(0, 16)` | The first 16 characters, so that a line fits on a screen.
:::
:::

::: run ch9-h-thief
:::

The thief made {= grab("ch9-h-thief", r"thief made: (\d+)", 0) =} fingerprints in all. With them he read **two passwords at once**: the stolen rows of Asha and Ravi are equal, so one lookup finds both. Meera's long
password is not on the list, so her row is not read. A table of 600 rows still costs the thief {= grab("ch9-h-thief", r"thief made: (\d+)", 0) =} fingerprints, because the same list serves every row. That is the weakness.

**Step 4: a few extra letters in front, different for each person.** The fix: before making the fingerprint, put a short text in front of the password. The text is different for every student.
It is kept in the table, beside the fingerprint. At login, read it from the row, put it in front of the typed password, make the fingerprint, and compare. The thief's ready-made list was made for
*bare* passwords, so it no longer fits any row:

::: piece Piece 49: a fingerprint with extra letters in front
::: code code/ch9/h/Salted.java title=Salted.java
:::

::: steps
`salt + ":" + Fingerprint.hash(salt + password)` | The stored text is the extra letters, a colon, and the fingerprint of *extra letters and password together*. The colon only separates the two parts.
`stored.split(":")[0]` | Cut the stored text at the colon into an array of two texts, and take the first one: the extra letters.
`store(salt, typed).equals(stored)` | Check: do the same sum with the same extra letters, and compare with the stored text.
`store("q8z2", "idli123")` and `store("k3x9", "idli123")` | Asha and Ravi get different extra letters. In a real program they are random, and new for each student. Here we typed them, so you can see them.
`asha.contains(ready)` | Does the thief's ready-made fingerprint of `idli123` appear anywhere in the row?
the two `for` loops | The thief starts again. For each row, he must try each password from his list *with that row's extra letters*.
:::
:::

::: run ch9-h-salted
:::

- The stored texts differ: `same stored text? ` {= grab("ch9-h-salted", r"same stored text\? (\w+)", 0) =}. Asha and Ravi have the same password, and the table does not show it.
- The login still works: the right password gives `true`, the wrong one gives `false`.
- The thief's ready-made fingerprint is in neither row.
- But the thief can still *guess*, row by row. He cracked both, because `idli123` is on his list. For two rows he made {= grab("ch9-h-salted", r"for 2 rows: (\d+)", 0) =} fingerprints, which is {= int(grab("ch9-h-salted", r"for 2 rows: (\d+)", 0)) // 2 =} for each row. For the 600 rows of Lunchbox that is
  {= 600 * (int(grab("ch9-h-salted", r"for 2 rows: (\d+)", 0)) // 2) =} fingerprints, and not {= int(grab("ch9-h-salted", r"for 2 rows: (\d+)", 0)) // 2 =}.

The extra letters do not make a weak password strong. They take away the thief's saving: one list for every row.

::: analogy
The office of a school keeps a fingerprint card for each student, not the student. When Asha arrives, the office takes her fingerprint again and compares it with her card. If a thief steals the card box, he
holds cards, and he cannot walk into the school with a card. **Where it stops being true:** a real fingerprint cannot be made from a guess, and a thief cannot try thousands of fingers a second. A thief can try millions of *passwords* a second, because the recipe of a hash is fast (9.2 measures it) and anyone may run it. That is why 9.2 is needed.
:::
:::

::: names
::: define hash
term: Hash
plain: A short code of fixed length that a one-way recipe makes from any text. The same text always gives the same code. There is no known practical way to run the recipe backwards. This chapter also calls it a fingerprint.
textbook: A cryptographic hash function (a hash function made for security work) maps an input of any length to a fixed-length digest. It is designed so that, from a digest, it is practically impossible to find an input that gives it, and practically impossible to find two inputs that give the same digest.
letters: SHA-256 is short for Secure Hash Algorithm. Its code has 256 bits (a bit is one digit, 0 or 1, as in chapter 1; 8 bits make one byte). 256 bits are {= 256 // 8 =} bytes, which are {= 256 // 8 * 2 =} hex characters.
read: "hash", and "SHA-two-fifty-six".
confused: Not encryption (scrambling a text with a secret, so that the same secret turns it back). No secret turns a hash back, and there is no known practical way to do it. Also not the `hashCode` of a Java object, which is a quick number for finding a shelf and was not made to be one-way.
:::

::: define salt
term: Salt
plain: A short text, different for each user, put in front of the password before the fingerprint is made. It is kept in the table, beside the fingerprint. It is not a secret.
textbook: A salt is a value, unique to each stored password, that is combined with the password before it is hashed. Two users with the same password then have different digests, and tables of digests made in advance are of no use.
confused: Not a secret and not a second password. A thief who copies the table copies the salts. A salt does not make a weak password strong. It only stops the thief from using one list of fingerprints against every row.
:::
:::

::: watch
Register Asha, then log her in. The table keeps three things: the name, the extra letters and the fingerprint. The password is used for a moment and forgotten.

::: seq title="Register, then log in, with extra letters"
lanes: Asha | Lunchbox | Table
Asha -> Lunchbox: asha, idli123 // Registering. The password arrives as typed.
@ Lunchbox: choose the extra letters, make the fingerprint of the extra letters and the password together // The password is used for this one sum and is not kept.
Lunchbox -> Table: asha, extra letters, fingerprint // Only these three things are stored.
Asha -> Lunchbox: asha, idli123 // Later: logging in.
Lunchbox -> Table: the row of asha? // Look the name up.
Table -> Lunchbox: extra letters, fingerprint // The extra letters come back with the fingerprint.
@ Lunchbox: make the fingerprint of the extra letters and the typed password, and compare // Equal: the typed password is right.
Lunchbox -> Asha: yes // Without ever having kept the password.
:::
:::

::: why
**Why a fingerprint, and not the password itself?** Lunchbox never needs the password back. It only needs to answer one question: "is what was typed the same as what was registered?" A
fingerprint answers that question. Whatever the thief copies from the table is then of no use as a password.

**Why not encrypt the passwords, which means to scramble each one with a secret?** A scrambled text can be turned back with the secret, and the secret has to live somewhere near the program that uses it. A thief who got into the table often gets
into that place too. A hash has no secret to steal: the program that checks a password needs only the recipe, and the recipe is public. (A fold below says more.)

**Why can the check use "same text gives same fingerprint"?** Because the recipe has no luck in it. At login the fingerprint of `idli123` is made again and it is equal to the one made at registering.

**Why is the same rule a danger?** Equal passwords give equal fingerprints (Step 3). A thief who sees two equal fingerprints knows two people share a password, and one lookup serves them both. And
a list of fingerprints, made once, is good for every table of the same recipe.

**Why do extra letters help, and why may the thief see them?** The fingerprint is made from the extra letters and the password together, so the same password has a different fingerprint in each row. A list made once for bare passwords fits no row. The
thief must now do the work again for each row (Step 4), so a table of 600 rows costs him 600 times as much. The extra letters are not a secret. Their job is not to hide, but to make every row different, and a thief who sees the letters gains nothing from them.

**Why one salt for each student, and not one for the whole table?** With one salt for everybody, Asha and Ravi would again have equal fingerprints, and one list made with that salt would again fit every row.

**Why random, in a real program?** Chosen by hand, salts tend to repeat, and two rows with the same salt and the same password get the same fingerprint again. A salt is not secret, but it must be different in every row. Java has a generator for random numbers that is built for security, `SecureRandom`; 9.2 gets the salt from a tool made for passwords, which uses it (seen in the tool's jar with `javap`).
:::

::: worked kind=read-table title="What does the thief learn from this table?"
**Question.** A stolen table has these rows, made with no extra letters. The fingerprints are shortened here to six characters, to fit a line. A real table has 64 characters, and then equal fingerprints almost certainly come from equal passwords. Use the short codes in the same way. (Name, fingerprint): (Kabir, 5f2c0a), (Tara, 91ab3e), (Zara, 5f2c0a), (Dev, c07d44).
The thief's list holds the fingerprint of the password `qwerty`, which is `91ab3e`. What does the thief learn?

::: steps
Look for equal fingerprints. Kabir and Zara both have `5f2c0a`. | The same text always gives the same fingerprint. In practice two different texts do not give the same one, so equal fingerprints almost certainly mean equal passwords.
So Kabir and Zara have the same password, and the thief does not yet know which one. | A match between two rows tells you they are equal. It does not tell you what they are.
Look up each fingerprint in the list. Tara's `91ab3e` is the list's fingerprint of `qwerty`. | A list made once can be looked up in for any row.
So Tara's password is `qwerty`. | In practice, the fingerprint is the same only if the text is the same.
Dev's `c07d44` is not in the list. | A password that is on no list is not found this way.
**Final:** Kabir and Zara almost certainly share a password; Tara's password is `qwerty`; Dev's is still hidden. |
:::
:::

::: worked kind=salt-test title="Testing one guess against one row that has extra letters"
**Question.** A stolen row is `m5p1:` followed by a fingerprint. A thief wants to test the guess `dosa2024`. Which text must he make the fingerprint of, and what does he compare it with?

::: steps
Read the row: the text before the colon, `m5p1`, is the extra letters. | The extra letters are stored in the row, so the thief can read them.
Put the extra letters in front of the guess: `m5p1dosa2024`. | The stored fingerprint was made from the extra letters and the password together, so the guess must be treated in the same way.
Make the fingerprint of `m5p1dosa2024`. | One guess costs one fingerprint.
Compare it with the part of the row after the colon. | Equal means the guess is right. Different means he must try the next guess, with the same extra letters.
**Final:** the fingerprint of `m5p1dosa2024`, compared with the part of the row after the colon. |
:::
:::

::: turn
::: q type=choice kind=read-table
q: A stolen table, made with no extra letters, has the rows (Anita, e41b90), (Omar, 3d7a12), (Pia, e41b90), (Raj, 88c5f0). Fingerprints are shortened to six characters. In a real table all 64 characters are compared; here, treat equal short codes as equal fingerprints. What does the thief conclude, before he looks at any list?
choice: Anita and Pia almost certainly have the same password.
choice: Omar and Raj have the same password.
choice: All four passwords are different.
answer: 1
mistake: 2 => Compare the fingerprints. The same text always gives the same fingerprint, so, in practice, only equal fingerprints point to equal passwords.
mistake: 3 => Look at the fingerprints of Anita and Pia again. The same text always gives the same fingerprint, so two equal fingerprints point to one password.
hint: Which two rows have the same fingerprint?
hint: The same text always gives the same fingerprint, so two rows with equal fingerprints almost certainly have equal passwords.
solution: Anita and Pia both have `e41b90`, so they almost certainly have the same password. The thief does not yet know which password it is.
:::

::: q type=choice kind=read-table
q: A stolen table now has extra letters. The rows are (Rhea, `k1`, a4c2e8), (Sam, `z9`, 7b03d5). The fingerprints are shortened to six characters, and each is made from the extra letters and the password together. The two fingerprints differ. What can the thief say?
choice: Rhea and Sam have different passwords.
choice: Rhea and Sam may have the same password or different ones; the table does not show which.
choice: Rhea and Sam have the same password, because the extra letters are only added on the left.
answer: 2
mistake: 1 => The extra letters are different too, so different fingerprints are expected even for equal passwords. The row does not tell you.
mistake: 3 => The fingerprints are not equal, and the extra letters are different, so this does not show it either.
hint: The fingerprint is made from the extra letters and the password together. Are the extra letters of the two rows equal?
hint: The same password with different extra letters gives different fingerprints.
solution: The extra letters are different (`k1` and `z9`), so the fingerprints would differ even if the passwords were equal. The table does not show whether the passwords are the same. That is exactly what the extra letters are for.
:::

::: q type=choice kind=salt-test
q: A stolen row is `t3b8:` followed by a fingerprint, and a thief wants to test the guess `qwerty`. What must he make the fingerprint of?
choice: `qwerty`
choice: `t3b8qwerty`
choice: `t3b8`
answer: 2
mistake: 1 => That is the fingerprint he would use if the table had no extra letters. This row was made from the extra letters and the password together.
mistake: 3 => The extra letters alone are not the password. The fingerprint in the row was made from the extra letters and the password together.
hint: Which text did the program make the stored fingerprint from?
hint: The row begins with the extra letters, and Salted.java puts them in front of the password.
solution: The stored fingerprint was made from the extra letters followed by the password, so he makes the fingerprint of `t3b8qwerty` and compares it with the part after the colon.
:::
:::

::: change
**Change the recipe.** `SHA-256` is a name. Other names are other recipes, and each gives a fingerprint of its own length. The same text `idli123` with four names:

::: run ch9-h-algorithms
:::

The lengths are {= grab("ch9-h-algorithms", r"MD5: (\d+)", 0) =}, {= grab("ch9-h-algorithms", r"SHA-1: (\d+)", 0) =}, {= grab("ch9-h-algorithms", r"SHA-256: (\d+)", 0) =} and {= grab("ch9-h-algorithms", r"SHA-512: (\d+)", 0) =} characters. MD5 and SHA-1 are two older hash recipes. Public reports (not run here) say that people have made two different texts with the same MD5 fingerprint (shown in 2004) and with the same SHA-1 fingerprint (shown in 2017). Such a pair is called a **collision**. A collision breaks signatures and certificates, so guidance says not to choose MD5 or SHA-1 for new work. For passwords the main problem is a different one: speed. Do not move to a longer recipe such as SHA-512 either, as if long meant safe for passwords. 9.2 shows why *all* of these are poor for passwords, for a
reason that has nothing to do with the length.
:::

::: wrong
::: trap
**A recipe name with a wrong character.** One digit is wrong in `"SHA-265"`:

::: run ch9-h-badname show=steps
:::

The program stops with `NoSuchAlgorithmException`, and the message names the text that Java could not find. Check the name letter by letter. A mistake in a salt or in a password is not caught like this: the program has no way to know what you meant.
:::

::: trap
**`==` between two fingerprints.** `==` asks whether two names point to the very same object, and two fingerprints made one after the other are two objects:

::: run ch9-h-doubleequals show=steps
:::

The letters are equal, so `equals` gives `true`. The two objects are different, so `==` gives `false`. A login written with `==` would answer "wrong password" to every student, including the right one.
:::
:::

::: real
Make a folder, put the program `Fingerprint.java` of Piece 46 in it, and run `java Fingerprint.java`. (This is the same in Git Bash and PowerShell.)
Compare the first line of your output with the first line above: the fingerprints are **equal**, character for character. They are the same on every computer, because the recipe is public and has no luck in it.
Then change `idli123` to your own first name, in lower case, and run again. Last, put the file `Login.java` of Piece 47 in the same folder and run it. Do **not** type a real password of yours into any program of this chapter: a program that prints
what it is given leaves the password in your terminal's history.
:::

::: hood Why encryption is the wrong tool, and what is inside SHA-256
Encryption has two directions: a secret turns a text into scrambled text, and the same secret turns it back. A password store does not need the second direction, so to offer it is a risk with no use. If
the secret is stored beside the data, a thief with one has both. The recipe SHA-256 is made to go in one direction only. Its public standard (a document called FIPS 180-4, not run here) describes it as taking the text in blocks of {= 512/8 =} bytes,
and mixing each block with the earlier result in 64 rounds of simple steps on eight numbers of 32 bits each. The 256 bits that remain are {= 256/8 =} bytes. Each byte is two hex characters, so {= 256/8*2 =} characters. That
is the number your run printed.
Java also has `MessageDigest.isEqual`, which compares two fingerprints in a time that does not depend on where they first differ. `equals` may stop at the first different character, and a clever
attacker can in theory use that time. (Checked in the source of JDK 25, `java/security/MessageDigest.java`, in its Javadoc, which is Java's own documentation: the time depends only on the length of the first fingerprint.)
:::

::: keep
- A **hash** is a short, fixed-length code that a one-way recipe makes from a text. The same text gives the same code, and there is no known practical way to run it backwards. Lunchbox keeps the fingerprint of a password, never the password.
- A login makes the fingerprint of what was typed and compares. This works because the recipe has no luck in it.
- A **salt** is extra text, different for each user, put in front of the password before the fingerprint is made. It is stored beside the fingerprint and is not secret. It stops one list from serving every row. It does not make a weak password strong.

::: cards
Why does Lunchbox keep a fingerprint and not the password? || It never needs the password back. It only has to check "is what was typed the same as what was registered?" If a thief copies the table, he has no password to type.
How does a login work with fingerprints? || Make the fingerprint of the typed password, and compare it with the stored one. Equal means right.
What is the weakness of a hash with no salt? || Equal passwords give equal fingerprints. A thief reads shared passwords at once, and one list of fingerprints, made once, is good for every row.
What is a salt, and where is it kept? || Extra text, different for each user, put in front of the password before the fingerprint is made. It is kept in the table, beside the fingerprint, and it is not secret.
What does a salt not do? || It does not make a weak password strong. A thief can still guess row by row. It only costs him a new try for each row.
Why is `==` wrong for comparing two fingerprints? || It asks whether they are the same object. Use `equals`, which compares the letters.
:::
:::

## 9.2 Guessing, and a hash that is slow on purpose
{id=slow teaches=brute-force,work-factor needs=hash,salt,interface,implementation,bean,component,controller,validation,record,table time=25}

::: already
Can you say what brute force is, why a fast hash is a poor choice for passwords, and what the cost of BCrypt (a slow recipe made for passwords) means? Then
[skip to 9.3](#login).
:::

::: question
A 4-digit PIN has a fingerprint too, and the thief has copied it. How many guesses must he make, at most? Make a guess before you read on: does the whole search take seconds or days on a laptop? (The run below measures it.) And what changes when each guess takes as long as one check of BCrypt, a recipe made for passwords that is slow on purpose, which Lunchbox will use?
:::

::: breath
A thief who has a fingerprint can still try passwords one after the other. This is **brute force**, and the salt of 9.1 does not stop it. What helps is to make each single fingerprint slow to make. A
setting called the **work factor** says how slow. One honest login pays it once. A thief pays it for every guess.
:::

::: build
**Step 1: the thief's loop.** Here is brute force on a PIN, as a program. The first line plays the victim, who has chosen a PIN and so has a fingerprint. The loop plays the thief: it tries
every number of the right length, from `000…0` up, and stops when a guess has the stolen fingerprint. The program has four small things that are new:

- `long` is an `int` with room for much bigger numbers (an `int` stops at about two billion).
- `args[0]` is the first word after the program name on the command line (chapter 7 met `args`).
- `String.valueOf(number)` turns a number into text.
- The `while` loop puts zeros in front of that text, so that `42` becomes `0042` for a 4-digit PIN.

::: piece Piece 50: guess every PIN
::: code code/ch9/h/Guess.java title=Guess.java
:::

::: steps
`String stolen = Fingerprint.hash(pin)` | What the thief holds: the fingerprint of the PIN, and nothing else. The program knows the PIN only so that it can make this line.
`limit` | The number of PINs of that length. It starts at 1 and is multiplied by 10 once for each digit, so for 4 digits it is 10 × 10 × 10 × 10.
`for (long number = 0; number < limit; number++)` | Try every number from 0 up to the last one.
`while (guess.length() < digits)` | Put zeros in front until the guess has the right length.
`Fingerprint.hash(guess).equals(stolen)` | One guess costs one fingerprint. Equal means the PIN is found.
`(number + 1)` | The first guess is number 0, so the count of guesses is one more than the number.
`System.currentTimeMillis()` | The clock of chapter 8, to measure the time.
:::
:::

Run it on four PINs: two with 4 digits and two with 6.

::: run ch9-h-guess
:::

- The PIN `4821` was found after {= int(grab("ch9-h-guess", r"found after (\d+) guesses", 0)) =} guesses. That is the PIN plus one, because the first guess is `0000`.
- The PIN `9999` is the last of the 4-digit PINs: {= int(grab("ch9-h-guess", r"found after (\d+) guesses", 1)) =} guesses. A 4-digit PIN has 10 choices for each of 4 digits, so {= 10**4 =} PINs. *At most* {= 10**4 =} guesses.
- A 6-digit PIN: at most {= int(grab("ch9-h-guess", r"found after (\d+) guesses", 3)) =} guesses, and it took {= grab("ch9-h-guess", r"found after 1000000 guesses, (\d+) ms", 3) =} milliseconds on this computer. That is
  {= round(1000000 / int(grab("ch9-h-guess", r"found after 1000000 guesses, (\d+) ms", 3)) * 1000) =} guesses in each second. (The shorter runs are slower for each guess, because Java has only just started and is still getting
  ready. The longest run shows the real speed.)

So a 6-digit PIN falls in a fraction of a second. With a fast recipe, brute force is a real attack against any short secret, however long the fingerprint is. The recipe SHA-256 was made to be fast, for checking big files. A fast recipe helps the thief. Steps 2 and 3 make the recipe slow.

**Step 2: make every guess cost more.** What if one fingerprint took much longer? A simple way: make the fingerprint of the fingerprint, again and again. The number of times is the number of **rounds**. The thief must do the same rounds for every guess.

::: piece Piece 51: hash again and again
::: code code/ch9/h/Stretch.java title=Stretch.java
:::

::: steps
`slowHash(String text, int rounds)` | Make the fingerprint of the text, then the fingerprint of that, and so on, `rounds` times. Every round starts from the one before it.
`slowHash("warm-up", 20000)` | A first call that is not measured. Java is faster once it has run a method a few times, and this stops the first line from looking slower than it is.
`int[] roundsList = { 1000, 10000, 100000, 1000000 }` | Four sizes, each ten times the one before.
:::
:::

::: run ch9-h-stretch
:::

Ten times the rounds takes about ten times as long. With {= grab("ch9-h-stretch", r"1000000 rounds: (\d+) ms", 0) =} ms for one fingerprint of a million rounds, Asha does not notice the wait: she logs in once. The thief
pays it for every guess. For all {= 10**4 =} PINs of 4 digits he now needs about {= 10**4 * int(grab("ch9-h-stretch", r"1000000 rounds: (\d+) ms", 0)) / 1000 =} seconds, and not the {= round(10**4 * int(grab("ch9-h-guess", r"found after 1000000 guesses, (\d+) ms", 3)) / 1000000, 1) =} ms that the same {= 10**4 =} guesses take with plain SHA-256, at the speed of the long run of Step 1.

**Step 3: a recipe made for this.** A loop that you invent yourself is a risk: experts have not checked it. A recipe made for passwords is **BCrypt**. Spring Security has it in a small library, `spring-security-crypto`, behind
an interface of chapter 3. An **encoder**, here, is an object that turns a password into a stored text and checks a typed password against one. `PasswordEncoder` has two main methods: `encode(password)` makes the stored text, and `matches(typed, stored)` says whether a typed password fits a stored text. (A third method, `upgradeEncoding`, comes in "Change one thing".) The class
`BCryptPasswordEncoder` is the one implementation we choose. It is not in the JDK, so Lunchbox's `pom.xml` gets one more dependency (Piece 53 shows it). First, a plain program, as in 9.1. The program has to run outside Spring, so Maven copies
the jars it needs into `target/tools`, as it did for H2 in chapter 6:

::: run ch9-s1-tools show=steps
:::

::: piece Piece 52: BCrypt by hand
::: code code/ch9/s1/BcryptDemo.java title=BcryptDemo.java
:::

::: steps
`new BCryptPasswordEncoder()` | The implementation, with its default cost.
`PasswordEncoder encoder` | We talk to the interface, as chapter 3 taught: the type is the interface, and the object is the implementation.
`encoder.encode("idli123")` twice | The same password, encoded twice.
`encoder.matches("idli123", first)` | Check a typed password against a stored text. It needs no salt from us. The salt is inside the stored text.
`new BCryptPasswordEncoder(cost)` | The same class with a cost that we choose. The `for` loop times one `encode` for each cost from 6 to 12.
:::
:::

::: run ch9-s1-bcrypt
:::

Four things to read:

1. **The stored text has parts**, which the table below the list shows. BCrypt makes a new random salt for every `encode` and writes it into the stored text itself. We keep nothing separate.
2. **The same password gives two different stored texts** (`same text? ` {= grab("ch9-s1-bcrypt", r"same text\? (\w+)", 0) =}), because each has its own salt. Yet both are accepted by `matches`: it reads the salt out of the text it is given.
3. **A wrong password gives `false`.**
4. **The time doubles when the cost goes up by one.** Cost 10 took {= grab("ch9-s1-bcrypt", r"cost 10: (\d+) ms", 0) =} ms, and cost 11 took {= grab("ch9-s1-bcrypt", r"cost 11: (\d+) ms", 0) =} ms. The number of rounds is 2 multiplied by itself *cost* times: cost 10 means 2^10 = {= 2**10 =} rounds of BCrypt's main step.

Here is the first line of the run, cut into its parts. The whole line is {= len(grab("ch9-s1-bcrypt", r"^(\S+)", 0)) =} characters long:

| Part | The characters | What they are |
|---|---|---|
| 1 | `{= grab("ch9-s1-bcrypt", r"^(\$2a\$)", 0) =}` | the version of BCrypt's format, with its `$` signs |
| 2 | `{= grab("ch9-s1-bcrypt", r"^\$2a\$(\d+)\$", 0) =}` | the cost |
| 3 | `$` | a separator |
| 4 | `{= grab("ch9-s1-bcrypt", r"^\$2a\$\d+\$(.{22})", 0) =}` | the 22 characters after the third `$`: the **salt** |
| 5 | `{= grab("ch9-s1-bcrypt", r"^\$2a\$\d+\$.{22}(\S+)", 0) =}` | the rest: the fingerprint, {= len(grab("ch9-s1-bcrypt", r"^\$2a\$\d+\$.{22}(\S+)", 0)) =} characters |

**Step 4: BCrypt in Lunchbox.** Lunchbox needs three things: a table for students, a way to register, and *one* `PasswordEncoder` that all its code shares. The third needs a new mark. In chapter 3, `@Component` on a class we wrote made Spring create one object of
it, a bean. `BCryptPasswordEncoder` is not our class, so we cannot write `@Component` on it. Instead we write a method that returns the object we want and mark the *method* with **`@Bean`**. Spring calls it once and keeps the result as a bean. The
method sits in a class marked `@Configuration` (chapter 2 named it: a class that may define beans). Everything else is chapters 3, 4 and 6.

::: piece Piece 53: the encoder is a bean
::: code code/ch9/s1/pom.xml title=pom.xml from=code/ch8/s3/pom.xml
:::

::: code code/ch9/s1/src/main/java/com/example/lunchbox/PasswordConfig.java title=PasswordConfig.java
:::

::: steps
`spring-security-crypto` | The dependency. The version is not written: Spring Boot's parent decides it (chapter 2).
`@Configuration` | The class may define beans.
`@Bean` | **New: `@Bean`.** On a method. Spring calls the method once and keeps the object it returns, as a bean.
`public PasswordEncoder passwordEncoder()` | The return type is the interface. Any class that asks for a `PasswordEncoder` gets this object.
`new BCryptPasswordEncoder()` | The implementation. To change the cost for the whole of Lunchbox, change this one line.
:::
:::

::: piece Piece 54: register a student
::: try
goal: Add a table `students` with `name`, `password_hash` and `role`, a record `Student`, a `StudentStore` with `add` and `find`, and `POST /students` that registers a student: the password is encoded, the role is always `STUDENT`, and the answer holds the name and the role, never the password and never the stored text.
expect: `POST /students` with `{"name":"Asha","password":"idli123"}` answers 201. The same name again answers 409. The table holds a stored text that starts with `$2a$10$`.
hint: Copy `OrderStore` of chapter 6 for the JDBC part: `JdbcClient`, `:name` parameters and `.query(Student.class).optional()`.
hint: Take the `PasswordEncoder` as a constructor parameter, like any other bean.
hint: The role must not come from the request. Write `"STUDENT"` in the code.
:::

::: code code/ch9/s1/src/main/resources/schema.sql title=schema.sql from=code/ch8/s3/src/main/resources/schema.sql
:::

::: code code/ch9/s1/src/main/resources/application.properties title=application.properties from=code/ch8/s3/src/main/resources/application.properties
:::

::: code code/ch9/s1/src/main/java/com/example/lunchbox/StudentStore.java title=StudentStore.java
:::

::: code code/ch9/s1/src/main/java/com/example/lunchbox/RegisterRequest.java title=RegisterRequest.java
:::

::: code code/ch9/s1/src/main/java/com/example/lunchbox/StudentController.java title=StudentController.java
:::

Three more files are short. `Student` is the record `Student(String name, String passwordHash, String role)`. `Account` is the record `Account(String name, String role)`, the answer. `NameTakenException` is an exception like `OrderNotFoundException` of chapter 4. `ApiErrors` has one new method, which turns that exception into a 409:

```java
    @ExceptionHandler(NameTakenException.class)
    public ProblemDetail nameTaken(NameTakenException e) {
        ProblemDetail problem = ProblemDetail.forStatusAndDetail(HttpStatus.CONFLICT, e.getMessage());
        problem.setTitle("Name taken");
        return problem;
    }
```

::: steps
`CREATE TABLE IF NOT EXISTS students` | The table. `name` is the primary key, so two rows cannot have one name. `password_hash` has room for 100 characters, and a BCrypt stored text is {= len(grab("ch9-s1-bcrypt", r"^(\S+)", 0)) =} characters long.
`Student` | A record, one row of the table. `StudentStore` reads and writes it with `JdbcClient`, as `OrderStore` does for orders.
`@Valid @RequestBody RegisterRequest request` | The request body, checked as in chapter 4. The record has `@NotBlank` on both fields and `@Size(max = 72)` on the password (the first trap in "When it goes wrong" says why 72).
`students.find(request.name()).isPresent()` | Is the name taken? Then `NameTakenException`, which `ApiErrors` turns into a 409.
`encoder.encode(request.password())` | The only place where the password is used. What goes into the table is the result.
`new Student(request.name(), hash, "STUDENT")` | The role is typed here. A request cannot choose it.
`new Account(request.name(), "STUDENT")` | The answer: the name and the role. No password, no stored text.
`application.properties` | Four values differ from chapter 8's file. The list is below the table.
`ApiErrors` | One new method (above). The 400 message now says "request" and not "order", because a registration is not an order.
:::
:::

The `application.properties` of this version differs from chapter 8's file in four values:

1. The database address ends in `;AUTO_SERVER=TRUE`, so that a second program (the SQL shell below) may open the file while Lunchbox runs.
2. `lunchbox.hours.opens` is `00:00` (chapter 8: `12:40`).
3. `lunchbox.hours.closes` is `23:59` (chapter 8: `13:00`). Values 2 and 3 widen the hours of 8.2 to the whole day.
4. `lunchbox.rush.limit` is `100` (chapter 8: `5`).

The hours and the limit are widened so that our tests are not refused. A later run puts the limit back to 5 with a setting on the command line.

::: run ch9-s1-register show=steps
:::

Asha registers (201 and a `Location`). The same name again gives 409. Ravi registers with the **same password**, `idli123`. Then the SQL shell of chapter 6 shows the table, which is exactly what a thief would copy:
Asha's stored text starts `{= grab("ch9-s1-register", r"Asha \| STUDENT \| (.{10})", 3) =}…` and Ravi's starts `{= grab("ch9-s1-register", r"Ravi \| STUDENT \| (.{10})", 3) =}…` (the whole texts are in the run above). The passwords are equal. The stored texts are not.

::: analogy
A safe with a slow lock. Asha opens the safe once a day, and a lock that takes a second to turn does not trouble her. A burglar who has a million codes to try would need a million seconds. The work factor is the time the lock takes to turn.
**Where it stops being true:** a real lock does not get easier to open when you buy a faster tool, and a hash does. Computers get faster every year, so the cost that was slow enough ten years ago is now too low. That is why the cost is written *into* every stored text: Lunchbox can raise it for new passwords and still check old ones (see "Change one thing").
:::
:::

::: names
::: define brute-force
term: Brute force
plain: Trying every possibility, one after the other, until one works. Against a stolen fingerprint it means making the fingerprint of one guess after another, and comparing.
textbook: A brute-force attack is an exhaustive search of the space of candidate secrets. Its cost is the number of candidates multiplied by the cost of testing one.
confused: Not a clever trick, and not breaking the recipe. The thief runs the same public recipe that Lunchbox runs. A list of likely passwords, as in 9.1, is a shorter version of the same idea.
:::

::: define work-factor
term: Work factor
plain: A setting that says how much work one fingerprint takes. In BCrypt it is called the cost. Cost 10 means 2^10 rounds, and each +1 doubles the time.
textbook: A work factor, or cost parameter, is an adjustable parameter of a password-hashing function that sets the computation needed for one hash. It can be raised as hardware becomes faster.
letters: BCrypt is named after Blowfish, a scrambling recipe called a **cipher**, that it is built on, and the *crypt* of old Unix password files (from its public description, not run here).
read: "bee-crypt".
confused: Not the length of the password, and not the length of the fingerprint. It is the time that one check takes.
:::
:::

::: watch
Registering a student, from the request to the table. The password is used by one method and is never stored.

::: seq title="POST /students, step by step"
lanes: Asha | StudentController | PasswordEncoder | StudentStore
Asha -> StudentController: POST /students, name and password // The password arrives in the body, once.
StudentController -> StudentStore: find(name) // Is the name taken? A taken name stops here with 409.
StudentController -> PasswordEncoder: encode(password) // BCrypt: a new random salt, the cost rounds, the stored text.
PasswordEncoder -> StudentController: the stored text // Salt and cost are inside it.
StudentController -> StudentStore: add(name, stored text, STUDENT) // The row. The password itself is not in it.
StudentController -> Asha: 201, name and role // No password, and no stored text, in the answer.
:::
:::

::: why
**Why is a fast hash a poor choice for passwords?** A hash recipe like SHA-256 was made for speed, to check big files. A thief gains from that: his work is the number of guesses times the time of one guess, and speed makes the second number small. The recipe is public, so he
can use the very same fast program. The salt of 9.1 cannot help against a guess that is *right* for one row.

**Why does a slow hash help Lunchbox and hurt the thief?** The two do different amounts of work. Asha logs in once. The thief makes a million guesses. If one fingerprint takes {= grab("ch9-s1-bcrypt", r"cost 10: (\d+) ms", 0) =} ms (BCrypt, cost 10), a million guesses take
{= round(10**6 * int(grab("ch9-s1-bcrypt", r"cost 10: (\d+) ms", 0)) / 1000 / 3600) =} hours on one core of this computer. The same million guesses with plain SHA-256 took {= grab("ch9-h-guess", r"found after 1000000 guesses, (\d+) ms", 3) =} ms. The honest side pays the cost once, and the thief pays it a million times.

**How slow should the cost be?** As slow as the server can afford, not slower. Think of the 12:40 rush. If all 600 students log in within one minute, the server must do 600 checks: at cost 10 that is
{= round(600 * int(grab("ch9-s1-bcrypt", r"cost 10: (\d+) ms", 0)) / 1000) =} seconds of work for one core. Cost 12 would be four times that, because each +1 doubles. The first rule: raise the cost until a login takes the longest time you are
happy to give to every login, and then raise it again when computers are faster. (Spring's default is cost 10, which is the `10` that the run shows.)

**Why BCrypt, and not the loop of Step 2?** Our loop works, but no expert has examined it, and it does nothing about the salt. BCrypt has been used and attacked in public for many years. It makes the salt itself, writes the salt and the cost into the stored text, and `matches` needs only that text.

**A slow check can also be used against us.** An attacker who sends thousands of login requests makes the server do thousands of slow checks, and the canteen cannot log in. Chapter 8's rate limit is the tool for this. 9.4 shows where it must stand.
:::

::: example id=ex-guesses kind=pin-guesses title="How long to try every PIN"
var: n = 4 | 1..9
var: r = 1000 | 100..100000
ask: A PIN has {n} digits. A thief's program makes {r} guesses each second. At most how many seconds does it need to try every possible PIN?
step: Each of the {n} digits has 10 choices, so there are 10^{n} = {= 10^n =} PINs. | The choices of the digits multiply: 10, then 10 × 10, and so on, one factor of 10 for each digit.
step: {= 10^n =} guesses at {r} guesses each second take {= 10^n =} / {r} = {= 10^n / r =} seconds. | Time is the number of guesses divided by the number of guesses in each second.
final: {= 10^n / r =} seconds, at most.
practice: A made-up PIN has **{n} digits**. A thief's program makes **{r} guesses each second**. At most how many seconds does it need to try every possible PIN?
try: n = 1..9, r = 100..100000
start: n = 5, r = 2000
answer: 10^n / r
mistake: 10*n / r => Each digit has 10 choices, and the choices of the digits multiply. Ten times n is far too few.
mistake: 10^n => That is the number of PINs. The question asks for a time, in seconds. How many PINs does the thief try each second?
mistake: n^10 / r => The 10 is the number of choices for each digit, and n is the number of digits. Which one is multiplied by itself, and which one says how many times?
hint: First count the PINs. How many choices has one digit, and how many digits are there?
hint: {n} digits with 10 choices each: the choices multiply, so there are 10^{n} PINs.
hint: Then divide the number of PINs by the number of guesses in each second.
:::

::: fast
**Each extra digit makes the time 10 times as long.** It works because a PIN with one more digit has 10 times as many possibilities (10 × 10^n = 10^(n+1)): there are ten times as many PINs, and the thief makes the same number of guesses each second. **When it fails:** when the thief does not need to try every PIN
(a password on the thief's list, like `idli123` in 9.1, is found after the {= grab("ch9-h-thief", r"thief made: (\d+)", 0) =} fingerprints of his list, however many digits or letters it has), and when the time of one guess changes with the length. Check with the same numbers: 4 digits and 1000 guesses each second need {= 10**4 / 1000 =} seconds, and 5 digits need {= 10**5 / 1000 =} seconds, which is
{= 10 * (10**4 / 1000) =}, ten times as much.
:::

::: worked kind=bcrypt-cost title="How long does a higher cost take?"
**Question.** On this book's computer BCrypt with cost 10 took {= grab("ch9-s1-bcrypt", r"cost 10: (\d+) ms", 0) =} ms. About how long does cost 13 take, if every +1 doubles the time?

::: steps
How far up is 13 from 10? 13 − 10 = {= 13 - 10 =} steps. | Each step up in cost is one doubling.
Three doublings multiply the time by 2 × 2 × 2 = 2^{= 13 - 10 =} = {= 2**(13-10) =}. | Doubling is repeated multiplying by 2.
Multiply: {= grab("ch9-s1-bcrypt", r"cost 10: (\d+) ms", 0) =} ms × {= 2**(13-10) =} = {= int(grab("ch9-s1-bcrypt", r"cost 10: (\d+) ms", 0)) * 2**(13-10) =} ms. | The time at cost 13 is the time at cost 10 times the number of doublings.
**Final:** about {= int(grab("ch9-s1-bcrypt", r"cost 10: (\d+) ms", 0)) * 2**(13-10) =} ms. |
:::
:::

::: worked kind=which-hash title="Which recipe for the passwords of Lunchbox?"
**Question.** Choose the best way to store a password: (a) SHA-256 once, (b) SHA-256 once, with a salt in front, (c) BCrypt with cost 10. Say what each stops, and what it leaves open.

::: steps
(a) SHA-256 once. Equal passwords give equal fingerprints, and one list serves every row (9.1). Each guess is fast, as Step 1 showed. | It stops reading a password out of the table, and nothing else.
(b) SHA-256 once, with a salt. The list no longer serves every row (9.1), but each guess is still one fast fingerprint. | It stops the shared list. It leaves brute force, row by row, as fast as before.
(c) BCrypt with cost 10. A random salt in every row, and each guess costs the time of one BCrypt check (Step 3). | It stops the shared list, and it makes each guess slow.
Compare: (a) leaves the shared list and fast guessing open. (b) closes the shared list and leaves fast guessing open. (c) closes the shared list and makes each guess slow. | A slow hash does not stop a thief who has a long time, or a password on his list. It raises the price.
**Final:** (c) BCrypt with cost 10. |
:::
:::

::: turn
::: q from=ex-guesses
:::

::: q type=number kind=bcrypt-cost
q: On one laptop, BCrypt with cost 7 takes 6 ms. If every +1 doubles the time, about how many milliseconds does cost 10 take?
answer: =6 * 2**3
mistake: 18 => That is 6 + 6 + 6: three steps up, each adding 6. Each step up *doubles* the time, so the steps multiply.
mistake: 12 => That is one doubling. How many steps up are there from cost 7 to cost 10?
hint: Count the steps from 7 to 10.
hint: Each step doubles the time, so three steps double it three times: 2 × 2 × 2.
solution: 10 − 7 = {= 10 - 7 =} steps up. Three doublings multiply the time by 2^3 = {= 2**3 =}. 6 ms × {= 2**3 =} = **{= 6 * 2**3 =} ms**.
:::

::: q type=choice kind=which-hash
q: A school stores each password as SHA-256 of the password with a random salt in front, made once. A thief copies the table. Which statement is true?
choice: The thief cannot guess any password, because every row has its own salt.
choice: The thief cannot use one list against every row, but he can still make guesses row by row, and each guess is fast.
choice: The thief can read every password from the table, because SHA-256 can be run backwards.
answer: 2
mistake: 1 => A salt only separates the rows. A guess that is right for one row still works for that row, and nothing slows the guess down.
mistake: 3 => SHA-256 cannot be run backwards. The thief makes guesses and compares, which is brute force.
hint: What does a salt change? What does it leave as it was?
hint: One guess is one fingerprint of the salt and the guess together. Is that slow?
solution: A salt makes every row different, so one list cannot serve all rows (9.1). It does not slow a guess down. A thief can still guess row by row, with one fast fingerprint for each guess. BCrypt adds the missing part: a work factor.
:::
:::

::: change
**Raise the cost later.** Computers get faster, so the cost must go up. Will the rows that were stored with the old cost still work? A stored text made with cost 6, checked by an encoder that is set to cost 12:

::: run ch9-s1-change
:::

The stored text starts `$2a$06$`: the cost is part of it. The encoder of cost 12 read the 6 from the text, did cost-6 work, and answered `true`. So Lunchbox can raise the cost in `PasswordConfig` for *new* passwords with no trouble to the old
ones. (To give old rows the new cost, you make a new stored text from the typed password when its owner next logs in, because that is the only time Lunchbox has the password. Spring Security has a method for this, `upgradeEncoding`, a third method of `PasswordEncoder` that we saw with `javap`, the JDK's tool for reading compiled classes. It is not run here.)
:::

::: wrong
::: trap
**A password that BCrypt cannot take.** BCrypt reads at most 72 bytes of a password. Here is Lunchbox *without* the `@Size(max = 72)` rule on `RegisterRequest`, and a request with a password of 73 letters:

::: run ch9-s1x-long show=steps
:::

::: run ch9-s1x-long show=server from="Servlet.service()" cut=2
:::

The answer is a 500, which means *our* mistake, and the log says why: the encoder refused the password. The version of Piece 54 has the rule, and answers a 400 with `size must be between 0 and 72`:

::: run ch9-s1-long show=steps
:::

A character can be more than one byte (chapter 1's UTF-8), so `@Size` and the 72 bytes agree only for English letters and digits. A rule by bytes is a good exercise for "Your piece of Lunchbox".
:::

::: trap
**`encode` is not a way to check.** A login written as `encoder.encode(typed).equals(stored)` fails even for the right password. Each `encode` makes a new random salt, so the two texts differ: look at the first two lines of the `BcryptDemo` run (`same text? ` {= grab("ch9-s1-bcrypt", r"same text\? (\w+)", 0) =}). The call that checks is `matches(typed, stored)`.
:::
:::

::: real in Git Bash
Make a copy of Lunchbox 0.9 (the `s1` folder of this chapter's code, or your own with Pieces 52 to 54). In its folder, copy the jars that the demo needs, then run the demo:

```
./mvnw -q dependency:copy-dependencies -DincludeArtifactIds=h2,spring-security-crypto,commons-logging -DoutputDirectory=target/tools
java -cp "target/tools/*" BcryptDemo.java
```

In PowerShell, write `.\mvnw.cmd` in place of `./mvnw` and put the two `-D` words in double quotes, so that the commas are not split. The second line is the same. (This book's own runs use Git Bash, so the PowerShell line is not run here.)
Compare **your** time for cost 10 with the {= grab("ch9-s1-bcrypt", r"cost 10: (\d+) ms", 0) =} ms of the book: is your laptop faster or slower? Work out how many BCrypt checks it can make in one second at cost 10, and
at cost 12. Then change the loop to go up to cost 14 and say, before you run it, how long it will take.
:::

::: hood Where BCrypt's slowness comes from, and what is newer
BCrypt (a recipe from 1999, from its public description; not run here) is built on a scrambling recipe (a cipher) called Blowfish, whose setup step is slow, and BCrypt repeats that setup {= 2**10 =} times at cost 10. The setup also fills a small table of about 4 kilobytes (a few thousand bytes) that must be read and written all the time. That is awkward for a graphics card, which has thousands of
simple cores and little memory for each. Newer recipes, **scrypt** and **Argon2**, ask for much more memory on purpose, and the guidance of OWASP (a non-profit group that publishes free security advice; see the field study at the end of the chapter) names Argon2id first. BCrypt remains in wide use.
OWASP names it for legacy systems (older systems, where Argon2id and scrypt are not available), with a cost of 10 or more and the limit of 72 bytes. Spring Security also has classes for the newer recipes.
:::

::: keep
- **Brute force** is trying every possibility. A fast hash lets a thief try millions each second: a 6-digit PIN fell in a fraction of a second. A salt does not slow it down.
- A **work factor** makes one fingerprint slow on purpose, so one login costs a moment and a million guesses cost hours. In BCrypt, cost *c* means 2^*c* rounds, so each +1 doubles the time.
- Use BCrypt through `PasswordEncoder`: `encode` to store, `matches` to check. The salt and the cost are inside the stored text. `@Bean` on a method in a `@Configuration` class makes one shared encoder.

::: cards
What is brute force? || Trying every possible secret, one after the other, until one gives the stolen fingerprint. A salt does not stop it, because the thief runs the same public recipe.
How many guesses do the PINs of n digits need, at most? || 10^n: ten choices for every digit, and the choices multiply. Each extra digit makes it ten times more.
Why is SHA-256 a poor hash for passwords? || It is fast, and speed helps the thief: the time of an attack is the number of guesses times the time of one guess.
What does cost 10 mean in BCrypt, and what does +1 do? || 2^10 rounds. Each +1 doubles the time of one check.
What is inside a BCrypt stored text? || The version, the cost, a random 22-character salt, and the fingerprint. `matches` needs nothing else.
Why is `encode(typed).equals(stored)` not a login check? || `encode` makes a new random salt every time, so the texts differ. Use `matches(typed, stored)`.
What does `@Bean` on a method do? || Spring calls the method once and keeps the returned object as a bean. It is the way to make a bean of a class that we did not write.
:::
:::

## 9.3 Who is asking? Logging in with HTTP Basic
{id=login teaches=authentication,http-basic,security-filter-chain needs=hash,salt,work-factor,filter,filter-chain,interface,implementation,bean,status-code,header,http-method,controller code_glosses=lambdas time=25}

::: already
Can you say what the status 401 means, what `curl -u` puts into a request, and what Spring Security's chain of filters is? Then
[skip to 9.4](#roles).
:::

::: question
Asha has an account, and Lunchbox holds a fingerprint of her password. A request now arrives: `GET /orders`. Is it Asha? HTTP keeps nothing from one request to the next (chapter 1), so with the simplest login Asha has to prove who she is again with *each* request.
What does she send, and what does Lunchbox do with it, without ever holding her password?
:::

::: breath
**Authentication** is finding out who is calling. With **HTTP Basic**, the caller puts a name and a password in a header of every request, and the server checks them each time and answers 401 if they are wrong. Spring Security does the checking
in a **security filter chain**: a chain of filters, as in chapter 8, that stands in front of the controllers.
:::

::: build
**Step 1: add the starter, and change nothing else.** One dependency brings Spring Security, and it replaces `spring-security-crypto` of 9.2, which the starter brings along:

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-security</artifactId>
</dependency>
```

Build the jar and start it as before. Then ask for the menu, which was open a minute ago, and try to register Asha:

::: run ch9-s2a-locked show=steps
:::

Everything is closed, even the menu and the registration. The status is **401**, and the headers hold the other half of the story: `WWW-Authenticate: Basic realm="Realm"`. The server says: "I do not know who you are. Tell me, in the way called Basic."
(`Set-Cookie` and the headers that start with `X-` or `Cache-` are added by the chain too, and are not our subject here.) The server log has a second surprise:

::: run ch9-s2a-locked show=server from="Using generated security password" cut=3
:::

Spring Security made a user called `user` with a password that changes at every start. That is only meant for a quick demo. Lunchbox needs its own students, so we do not use it.

**Step 2: what a Basic request carries.** In HTTP Basic the caller writes `name:password`, turns it into letters by a plain rule (called Base64), and sends it in the header `Authorization` of *every* request. `curl -u Asha:idli123` builds that header. Here is the header
that curl sent, and then the same header turned back into plain text by the shell:

::: run ch9-s2-header show=steps step=2
:::

::: run ch9-s2-header show=steps step=3
:::

The password is there, as readable as at the start. Base64 is a way to write bytes as letters. It is not a lock: nothing is needed to read it back. Anybody who can see the request can read the password, so in a real service HTTP Basic is used only over an encrypted connection (HTTPS: the same HTTP, inside an encrypted connection).
The runs of this book use plain HTTP, on one laptop only.

**Step 3: where Spring Security finds the students.** A new part of Spring Security reads the header, looks the name up, and compares fingerprints. The look-up is *our* job, and it is an interface of chapter 3, `UserDetailsService`, with one method:
`loadUserByUsername(name)` gives back what is stored for the name. We give back the **stored fingerprint**. Spring Security calls `matches` of 9.2 itself, with the password that was typed. At a login, our code does not see the typed password (only registration does).
`User.withUsername(...)` is a chain of method calls, as in chapter 8, that builds the answer. `roles(...)` records the role of the student: 9.4 uses it.

::: piece Piece 55: the students are the users
::: code code/ch9/s2/src/main/java/com/example/lunchbox/StudentLogin.java title=StudentLogin.java
:::

::: steps
`implements UserDetailsService` | **New: `UserDetailsService`.** The interface has one method. Spring Security finds our class by its type, because a `@Service` is a bean.
`students.find(name)` | The `StudentStore` of 9.2. It gives an `Optional`, as in chapter 6.
`throw new UsernameNotFoundException(name)` | There is no such name. Spring Security turns this exception into a failed login, which answers 401.
`User.withUsername(student.name())` | Start to build the answer: a user with this name.
`.password(student.passwordHash())` | The **stored text**, not the password. It starts with `$2a$` and Spring Security compares it with the `PasswordEncoder` bean of 9.2.
`.roles(student.role())` | The role. Spring Security keeps it as an **authority**, its word for a permission label. `STUDENT` becomes the authority `ROLE_STUDENT`: the prefix `ROLE_` says that the label is a role.
`.build()` | Finish the chain and return the object.
:::
:::

**Step 4: the rules at the door.** One more class says which doors are open, and how a caller logs in. It defines a bean, a `SecurityFilterChain`, so it uses `@Configuration` and `@Bean` of 9.2. The rules are written in a form that needs a word first. Several methods take a **lambda**: a small
piece of code with no name that you hand to another method, which runs it. You write it as `name -> what to do with name`. For example `rules -> rules.anyRequest().authenticated()` means: "here is the object `rules`; call `anyRequest().authenticated()` on it". Spring Security gives each lambda the object it
is building, and the lambda adds one setting to it. You do not have to write your own lambdas in this chapter. You only copy this shape.

::: piece Piece 56: the chain
::: code code/ch9/s2/src/main/java/com/example/lunchbox/SecurityConfig.java title=SecurityConfig.java
:::

::: steps
`public SecurityFilterChain chain(HttpSecurity http)` | **New: `SecurityFilterChain`.** The bean is the chain itself. Spring gives us `http`, an object that builds a chain. `throws Exception` is as in chapter 4: `build()` may fail.
`authorizeHttpRequests(rules -> rules ...)` | The list of rules for addresses. They are read from the top, and the first rule that fits the request decides.
`.requestMatchers(HttpMethod.GET, "/menu").permitAll()` | Rule 1: anyone may `GET /menu`, with no login.
`.requestMatchers(HttpMethod.POST, "/students").permitAll()` | Rule 2: anyone may register. Nobody has an account yet, so registering cannot need one.
`.anyRequest().authenticated()` | Rule 3: every other request needs a login. This is the line that closes the orders.
`http.httpBasic(Customizer.withDefaults())` | Switch on HTTP Basic, with its default settings. `Customizer.withDefaults()` means "no changes".
`http.csrf(csrf -> csrf.disable())` | Switch off one protection, CSRF protection. The paragraph below the table says what it is. It is made for browsers that keep a login in a cookie, and it is not needed for a phone app that sends its password each time. The first trap in "When it goes wrong" shows what happens without this line.
`return http.build()` | Build the chain and hand it to Spring, which keeps it as a bean.
:::
:::

**What CSRF is.** CSRF is short for cross-site request forgery. A **cookie** is a small text that a server asks the browser to keep, and that the browser then sends back by itself with every later request to that server. If a browser keeps a login in a cookie, a bad web page in another tab can make the browser send a request to the server, for example "cancel order 101", and the browser adds the cookie by itself. The server cannot tell that you did not mean it. A **CSRF token** is a secret random text that the server gives to its own pages, and asks for again with each request that changes data. The bad page cannot read it, so its forged request has no token and is refused. A phone app adds `Authorization` itself, in its own code, so a forged page has nothing to ride on. (A browser that was given a Basic login does add it by itself, so for a page in a browser the question comes back, as the trap in "When it goes wrong" says.)

Start this version (`s2` of the chapter's code), register Asha, and call `/orders` with and without a login, with a wrong password, and with a name that does not exist. Last, she places an order. The two flags of the new commands: `-w "%{http_code}\n"`
makes curl print the status code after the answer, and `-u name:password` is the Basic login.

::: run ch9-s2-login show=steps
:::

Read the seven requests:

1. `/orders` with no login: **401**, and the header `WWW-Authenticate`.
2. `/menu` with no login: 200. Rule 1 lets everybody in.
3. Registering Asha needs no login: Rule 2.
4. `/orders` as Asha: **200**. The list is empty because nobody has ordered yet.
5. The wrong password: **{= grab("ch9-s2-login", r"(\d{3})", 4) =}**.
6. A name that does not exist: **{= grab("ch9-s2-login", r"(\d{3})", 5) =}**. The same status as in 5, and nothing says which of the two was wrong, so the answer of the login does not tell a thief which names exist. (Registration does tell: a name that is taken gets a 409 in 9.2. So this protects the login only.)
7. An order as Asha: **201**. Asha is logged in, so the order is accepted.

**Step 5: look at the chain itself.** The chain is a list of filters, as in chapter 8. Spring Boot can print it at start, if two named parts of the program that write log lines are switched to the log level called DEBUG, which asks for more detail than the usual level. Add these two words to the command line, as in chapter 7:

```
--logging.level.org.springframework.boot.web.servlet=DEBUG
--logging.level.org.springframework.security.web.DefaultSecurityFilterChain=DEBUG
```

The first prints the line that starts `Mapping filters`. The second prints the line that starts `Will secure any request`:

::: run ch9-s2-filters show=server from="Mapping filters" cut=2
:::

::: run ch9-s2-filters show=server from="Will secure any request" cut=2
:::

The first line is chapter 8's list of filters of the whole server, with one new member: `springSecurityFilterChain`, with `order=-100`. A lower number stands further out, as in 8.1, so Spring Security stands *outside* `timingFilter` (order 1) and `rushLimitFilter` (order 2). 9.4 comes back to this.
The second line is what is *inside* that one filter: the filters of Spring Security's own chain, in the order a request meets them. Four of them matter now. The first two:

| Filter | What it does for a request |
|---|---|
| `SecurityContextHolderFilter` | Sets up the place where "who is calling" is kept for this one request, and clears it at the end |
| `BasicAuthenticationFilter` | Reads the `Authorization` header. If there is one, it asks `StudentLogin` and the `PasswordEncoder`. A failure stops the request here with 401 |

And the other two:

| Filter | What it does for a request |
|---|---|
| `AnonymousAuthenticationFilter` | If nobody logged in, it records the caller as "anonymous", so later filters always have a caller to ask about |
| `AuthorizationFilter` | The last one. It checks the rules of the chain. 9.4 shows what it does |

(`ExceptionTranslationFilter` turns "not allowed" into the 401 or the 403 that the client sees. The other {= len(grab("ch9-s2-filters", r"Will secure any request with filters: (.+)").split(", ")) - 5 =} of the {= len(grab("ch9-s2-filters", r"Will secure any request with filters: (.+)").split(", ")) =} filters of the printed list do jobs that this chapter does not need.)

::: analogy
A school gate with a visitor book. The guard at the gate is a filter that stands in front of the school. A visitor shows a card with a name and a secret word. The guard looks the name up in the book, which holds only a fingerprint of each secret word. If the card fits, the visitor walks in. Otherwise the guard sends the visitor back to the road with "who are you?", which is 401.
**Where it stops being true:** the guard of a school remembers a face after the first visit. HTTP Basic does not remember anyone. The visitor must show the card at every door, and the guard checks it again each time, with a slow BCrypt check.
:::
:::

::: names
::: define authentication
term: Authentication
plain: Finding out who is calling. The caller proves a name with a secret that only that person should know, here a password. The answer to a failed proof is 401.
textbook: Authentication is the process of verifying the identity that a caller asserts, by checking credentials the caller presents against stored data.
letters: Often shortened to "authn", to tell it from authorization ("authz"), which is the next topic.
confused: Not the same as authorization, which asks what a known caller may *do* (9.4). A caller can be authenticated and still not allowed.
:::

::: define http-basic
term: HTTP Basic
plain: A way to log in over HTTP. The caller writes `name:password`, turns it into letters with Base64, and sends it in the `Authorization` header of every request. The server answers 401 with `WWW-Authenticate: Basic` when it is missing or wrong.
textbook: HTTP Basic authentication is a scheme (RFC 7617) in which the client sends the user name and password, joined with a colon and encoded in Base64, in the Authorization request header. It provides no confidentiality, and the RFC says it is not considered secure unless it is used with an external secure system such as TLS (Transport Layer Security, the encryption that HTTPS uses).
letters: RFC means "request for comments", the name of the numbered documents that define the internet's rules.
confused: Not safe by itself. Base64 is not encryption, and anyone who sees the request can read the password. It is the simplest real login, and it needs HTTPS.
:::

::: define security-filter-chain
term: Security filter chain
plain: The chain of filters that Spring Security puts in front of the controllers. One of them reads the login, one checks the rules, and one turns "not allowed" into a status code. In Spring it is a bean of type `SecurityFilterChain`.
textbook: A `SecurityFilterChain` is an ordered list of servlet filters that applies to the requests that match it. Spring Security registers a single servlet filter, `FilterChainProxy`, which passes each request to the first matching chain.
confused: Not chapter 8's filter chain, but one filter *inside* it. The server has one chain of filters (chapter 8), and `springSecurityFilterChain` is one member of it, with a chain of its own inside.
:::
:::

::: watch
One request with a login, from the header to the controller. Every step to the right can stop the request with 401.

::: seq title="GET /orders with -u Asha:idli123"
lanes: Asha | BasicAuthenticationFilter | StudentLogin | Controller
Asha -> BasicAuthenticationFilter: GET /orders, Authorization: Basic ... // The name and password are in the header.
BasicAuthenticationFilter -> StudentLogin: loadUserByUsername("Asha") // Which fingerprint is stored for this name?
StudentLogin -> BasicAuthenticationFilter: Asha, stored text, role // No row for the name: UsernameNotFoundException, and 401.
@ BasicAuthenticationFilter: PasswordEncoder.matches(typed, stored text) // The slow BCrypt check of 9.2. A wrong password: 401.
BasicAuthenticationFilter -> Controller: the request, with "Asha" attached // The caller is now known for this request only.
Controller -> Asha: 200 // The controller method does not know about passwords at all.
:::
:::

::: why
**Why send the password with every request?** HTTP keeps nothing between two requests (chapter 1). A server may add a memory of its own, called a session, that a cookie points to. HTTP Basic does not use it: each request carries its own proof. This is the price of the simplest login. Other logins send a short-lived token (a secret text) instead of the password. This book does not build one.

**Why 401 and a `WWW-Authenticate` header?** 401 means "I do not know who you are". The header says how to tell: here, with Basic. A browser reads it and shows a box for a name and a password.

**Why does `UserDetailsService` give back the stored fingerprint, and not a yes or a no?** Checking is the job of the `PasswordEncoder`, which has the salt, the cost and the comparison. Our class only has to find the row. That is the whole of what is ours to write, and it
can be no longer than Piece 55.

**Why the same 401 for a wrong password and for an unknown name?** A different answer tells a thief which names exist. Spring Security goes further: for a name that does not exist, it makes a BCrypt check against a dummy value, so that both answers should also take
about the same time (the Under the hood part has a run of six samples each). This hides the names from the *login*. Registration still says "Name taken" with a 409 (9.2), so a thief can ask that way. A real service has to decide whether that is acceptable.

**Why are the menu and the registration open?** The menu is public. Registering is how an account is made, so asking for an account in order to make one would lock everybody out.

**Why is a wrong login refused even on an open address?** `BasicAuthenticationFilter` stands before `AuthorizationFilter` (Step 5). It reads any `Authorization` header it finds, whatever the address, and a failed check ends the request with 401. The rules (`permitAll` and the others) are read later, so they cannot rescue a request whose login has failed.

**Why must the order of the rules be right?** The first rule that fits decides, so put the specific rules above `anyRequest()`. A rule written below `anyRequest()` could never be reached, so Spring Security refuses to start with that mistake, and says so.
:::

::: worked kind=trace-login title="Where does a login fail?"
**Question.** A request is `GET /orders` with `-u Asha:idli124`. Asha's password is `idli123`. Name each part of Lunchbox that the request meets, in order, and say where it ends and with what status. Does `OrderController` run?

::: steps
`springSecurityFilterChain` has order -100, so it comes before `timingFilter` (order 1) and `rushLimitFilter` (order 2). | A lower order number stands further out (8.1).
`BasicAuthenticationFilter` reads `Authorization: Basic ...` and finds the name `Asha` and the password `idli124`. | A header is present, so this filter has work to do.
It asks `StudentLogin` for the name `Asha` (the method `loadUserByUsername`). The answer: Asha, the stored text, the role `STUDENT`. | The name exists, so there is a stored text to compare with.
`PasswordEncoder.matches("idli124", stored text)` gives `false`. | The fingerprint of `idli124` and the one stored are not the same.
The login fails. The filter stops the request and answers 401 with `WWW-Authenticate: Basic`. | Authentication failed: we do not know who this is.
`timingFilter`, `rushLimitFilter` and `OrderController` are never reached. | A filter that stops a request keeps it from every part that is further in.
**Final:** `BasicAuthenticationFilter` ends it with 401. `OrderController` does not run. |
:::
:::

::: turn
::: q type=choice kind=trace-login
q: A request is `GET /orders` with `-u Zara:dosa2024`, and no student called Zara exists. Which part ends the request, and with what status?
choice: `BasicAuthenticationFilter` does, after `StudentLogin` throws `UsernameNotFoundException`, with 401.
choice: `OrderController` does, with 404, because there is no such student.
choice: `PasswordEncoder` does, with 403, because the password does not match.
answer: 1
mistake: 2 => The controller is further in than the filter. The request is stopped before the controller method can run.
mistake: 3 => The `PasswordEncoder` compares fingerprints; it does not answer the client. And 403 means "known, but not allowed", which is not the case for a name nobody knows.
hint: Which part reads the `Authorization` header, and which part looks the name up?
hint: If the name is not found, there is no stored text to compare with. What does `StudentLogin` do then?
solution: The `BasicAuthenticationFilter` asks `StudentLogin`. `StudentLogin` throws `UsernameNotFoundException`, the login fails, and the filter answers **401**. The controller never runs.
:::

::: q type=choice kind=trace-login
q: Lunchbox runs with the chain of Piece 56. A client sends `GET /menu` with the header `Authorization: Basic` and a **wrong** password. What does it get?
choice: 200, because `/menu` is open to everybody.
choice: 401, because the login is checked whenever a login is sent, even on an open address.
choice: 403, because the password is wrong and the menu is protected.
answer: 2
mistake: 1 => The rule `permitAll` says that a request with no login may pass. This one has a login, and `BasicAuthenticationFilter` stands before the rules and checks it first.
mistake: 3 => 403 is for a caller that is known and not allowed. Here the caller is not known, because the password was wrong.
hint: Which comes first, the filter that reads the header, or the filter that checks the rules?
hint: Look at the order of the filters in the chain: `BasicAuthenticationFilter` is before `AuthorizationFilter`.
solution: `BasicAuthenticationFilter` reads the header first. A wrong password fails the login, and the filter answers **401** before the rules are asked. The "Change one thing" part of 9.3 shows this with a real run.
:::
:::

::: change
**An open address, and a wrong password.** `/menu` is open to everybody. What does it answer when the caller sends a login, and the login is wrong?

::: run ch9-s2-open show=steps step=1
:::

::: run ch9-s2-open show=steps step=2
:::

With no login the menu answers 200. With a wrong password it answers **401**. In this chain, a login that is sent is checked even where no login was needed, and a failed check gives 401.
:::

::: wrong
::: trap
**The right password, and still 401.** Spring Security checks one more thing on a request that changes data (POST, PUT, DELETE): a CSRF token (Step 4 says what CSRF and a token are). A phone app that sends its password each time has no such token. Here is the
chain of Piece 56 *without* the line `csrf.disable()`. Only `/students` is excused from the check, so that Asha can register at all. This run also asks Spring Security for log lines at the level DEBUG, to see more:

::: run ch9-s2x-csrf show=steps
:::

::: run ch9-s2x-csrf show=server from="Invalid CSRF token" cut=4
:::

Asha registered, but her order got **401**, although her name and password were right. The log tells the whole story in four lines. (1) The request has no CSRF token, so it is refused. (2) The refusal is a **403**, as Spring Security means it. (3) The server then asks for its own error page, `GET /error`, to write the answer, and that page needs a login like every other address (Rule 3). (4) That second request is anonymous, because the CSRF check stands before `BasicAuthenticationFilter`, so the login was never read. An anonymous caller at a closed address gets 401. The 403 turned into a 401 on its way out, and the 401 misleads. Piece 56 switches this protection off: it protects logins that a browser keeps in a cookie, and Lunchbox's phone app sends its login in a header each time. If you build a browser page on the same
server, the question comes back.
:::

::: trap
**A rule below `anyRequest()`.** Rules are read from the top. With this order nobody could register, because `anyRequest()` takes every request first:

```java
.anyRequest().authenticated()
.requestMatchers(HttpMethod.POST, "/students").permitAll()
```

Spring Security refuses to start with this order, and says why:

::: run ch9-s2y-order show=server from="Caused by: java.lang.IllegalStateException" cut=2
:::

Put `anyRequest()` last.
:::
:::

::: real in Git Bash
Build `s2` of the chapter's code (or your own with Pieces 55 and 56). Start it with the payment key of chapter 7 written before the command:

```
PAYMENT_KEY=pay_test_FAKE_0000 java -jar target/lunchbox-0.0.1-SNAPSHOT.jar
```

Register yourself with an invented password. Then run `curl -i -u YourName:YourPassword http://localhost:8080/orders` and,
with `-v` in place of `-i`, find the `Authorization:` line. Decode the part after `Basic ` with `echo THE-PART | base64 -d`, and check that your password comes back. Then open `http://localhost:8080/orders` in a browser and see the box that it
shows (the box is made by the header `WWW-Authenticate`). Do not use a real password anywhere in this chapter.
:::

::: real in PowerShell
Use this box if you work in PowerShell. Only three things are different. Start the jar in two steps, `$env:PAYMENT_KEY = "pay_test_FAKE_0000"; java -jar target\lunchbox-0.0.1-SNAPSHOT.jar`, and afterwards remove the variable with `Remove-Item Env:PAYMENT_KEY`. In Windows PowerShell, `curl` is another name for a different command, so write `curl.exe`. To decode the header, write this in place of `base64 -d`:

```
[Text.Encoding]::UTF8.GetString([Convert]::FromBase64String("THE-PART"))
```

(This book's own runs use Git Bash, so these PowerShell lines are not run here.)
:::

::: hood The dummy check, and the one filter that holds all the others
The statement about time in the Why part can be run. Six requests for a name that exists with a wrong password, and six for a name that does not exist:

::: run ch9-s2-timing show=steps
:::

The times are in seconds, and the first request of the first group is a little slower (Java is warming up). All the rest are in one range, near the {= grab("ch9-s1-bcrypt", r"cost 10: (\d+) ms", 0) =} ms that a cost-10 BCrypt check takes. In these twelve samples the two groups look alike. Twelve samples do not prove that no difference exists, and the dummy check has a limit: it uses the cost that the encoder has now, so a stored row made with another cost (as in "Raise the cost later") would take a different time. The class that does the check, `DaoAuthenticationProvider`,
has a private method `mitigateAgainstTimingAttack` (checked in the jar of Spring Security 7.2.0 with `javap`, the JDK's tool for reading compiled classes). Without such a dummy check, an unknown name would be answered much faster than a wrong password, and the speed could tell a thief which names are real.

The filter `springSecurityFilterChain` of Step 5 is one servlet filter, of the class `FilterChainProxy` (that class is in the jar, checked). It may hold *several* chains and gives each request to the first chain whose matcher (its test for which requests it takes) fits. This is how one application can have one
set of rules for `/api/**` and another for the rest. Lunchbox has one chain that fits every request.
:::

::: keep
- **Authentication** answers "who are you?". A failed answer is **401**. With **HTTP Basic**, the caller sends `name:password` (in Base64, which is not a lock) in the `Authorization` header of every request, so a real service needs HTTPS.
- Spring Security checks the login in the **security filter chain**, one filter of the server (order -100, outside chapter 8's filters). `BasicAuthenticationFilter` reads the header, asks our `UserDetailsService` for the stored fingerprint, and lets the `PasswordEncoder` compare.
- The rules of the chain are read from the top, and the first that fits decides. `permitAll` for the menu and for registering, `anyRequest().authenticated()` last. A login that is sent is checked even on an open address.

::: cards
What does 401 mean, and what header comes with it? || "I do not know who you are." `WWW-Authenticate: Basic` says how to tell: with HTTP Basic.
What does `curl -u Asha:idli123` send? || The header `Authorization: Basic` and the Base64 of `Asha:idli123`, in every request. Base64 can be read back by anyone.
Why must HTTP Basic run over HTTPS? || The password is in every request, and Base64 is not encryption. Anyone who can see the request can read the password.
What does a `UserDetailsService` do? || Gives Spring Security the stored data for a name: the stored fingerprint and the role. Spring Security compares it with the password through the `PasswordEncoder`.
Why does an unknown name get the same 401 as a wrong password? || So that the answer of the login does not tell a thief which names exist (registration still does, with its 409). Spring Security also does a dummy check, and the times were alike in our samples.
Where does the security filter chain stand, next to chapter 8's filters? || It is one filter of the server, order -100, so it is outside `timingFilter` (1) and `rushLimitFilter` (2).
Which rule decides when two rules fit? || The first one, reading from the top. `anyRequest()` goes last.
:::
:::

## 9.4 Staff and students: what may you do?
{id=roles teaches=authorization,role needs=authentication,http-basic,security-filter-chain,filter,filter-chain,status-code,http-method,controller,record,validation time=20}

::: already
Can you say the difference between 401 and 403, what a role is, and why Spring Security's filters must stand *outside* chapter 8's rate limit? Then
[skip to the lab](#ch9-lab).
:::

::: question
Asha is logged in, and she is a student. She can read every order, cancel any order, and (once the canteen can change a price from a phone) change the price of Idli. Meera works at the canteen and may do all of it. How does Lunchbox let Meera in and keep Asha out, and
how does each of them tell "who are you?" (401) from "you may not" (403)?
:::

::: breath
**Authorization** is deciding what a known caller may do. Every student has a **role**, a label such as `STUDENT` or `STAFF`, kept in the table. Each rule of the chain says which role may use which address and method. A caller who is not known gets 401. A caller who
is known and not allowed gets 403.
:::

::: build
**Step 1: something worth protecting.** Lunchbox cannot change a price yet. Add `PUT /menu/{dish}`, with a body such as `{"price":35}`, that sets the price of a dish. The prices are in `NormalPrices`, which now keeps a map of the prices that were changed, and asks it first. (`synchronized` is as in 8.3: two requests may arrive at the same moment.)
`change` first calls `priceOf`, so a dish that is not on the menu is refused with the 400 of chapter 4.

::: piece Piece 57: a price that staff can change
::: try
goal: Add `PUT /menu/{dish}` with a body `{"price":35}`. It sets the price of the dish, answers the dish with its new price, and refuses a price below 1 and a dish that is not on the menu.
expect: `GET /menu` shows the new price for the dish after the PUT. A price of 0 and the dish `Pizza` both answer 400.
hint: A record with one component, `@Min(1) int price`, is the body, as in chapter 4.
hint: Keep the changed prices in a `Map<String, Integer>` in `NormalPrices` (chapter 5) and look in it first in `priceOf`.
hint: Add `void change(String dish, int price)` to the `PriceList` interface, and a `change` method to `MenuService`.
:::

::: code code/ch9/s3a/src/main/java/com/example/lunchbox/PriceChange.java title=PriceChange.java
:::

::: code code/ch9/s3a/src/main/java/com/example/lunchbox/NormalPrices.java title=NormalPrices.java from=code/ch8/s3/src/main/java/com/example/lunchbox/NormalPrices.java
:::

::: code code/ch9/s3a/src/main/java/com/example/lunchbox/MenuController.java title=MenuController.java from=code/ch8/s3/src/main/java/com/example/lunchbox/MenuController.java
:::

::: steps
`@Min(1) int price` | The new price, a whole number of at least 1.
`Map<String, Integer> changed` | The prices that were changed: dish name to price. `priceOf` looks here first, then falls back to the old rules.
`priceOf(dish);` in `change` | The call is made only to refuse an unknown dish: it throws `UnknownDishException`, which `ApiErrors` answers with 400.
`@PutMapping("/menu/{dish}")` | A PUT replaces the thing at an address (chapter 5). `@PathVariable String dish` and `@Valid @RequestBody PriceChange change` are as in chapters 4 and 5.
`PriceList` and `MenuService` | `PriceList` gets one more method, `change`. `MenuService` gets `change`, which calls it and returns the `Dish`.
:::
:::

**Step 2: who is staff?** Registration (9.2) always sets the role `STUDENT`, so no request can make a staff member. Meera first registers like any student, with `POST /students`. Then the **administrator** (the person who looks after Lunchbox's database) promotes her with the SQL shell of chapter 6:

```
UPDATE students SET role = 'STAFF' WHERE name = 'Meera'
```

No address of Lunchbox creates staff, so there is nothing for an attacker to call. `StudentLogin` reads the role from the row at *every* login, so the change works at once.

**Step 3: authentication alone is not enough.** The server runs with the chain of 9.3 (a login is needed, nothing more) and the new PUT. A small script, `matrix.sh`, makes three requests for each of three callers, and prints the status codes. The callers are nobody (no login), Asha (a student) and Meera (staff):

::: run ch9-s3a-matrix show=steps step=4
:::

Read it by rows: each row is one caller, and the columns are the three requests. The first row (nobody) is right: the menu is open (200), and the other two need a login (401). But look at Asha's row: **200, 200, 200**. She is known, so she passes the one rule that is there (`authenticated()`), and she reads all orders and changes a price. A login says who you are. It does not say what you may do.

**Step 4: add the sign on each room.** The same chain gets three more rules, one for each address that only staff may use. `hasRole("STAFF")` means "the caller has the role `STAFF`". The rules are read from the top, so they stand above `anyRequest()`:

::: piece Piece 58: roles in the chain
::: code code/ch9/s3/src/main/java/com/example/lunchbox/SecurityConfig.java title=SecurityConfig.java from=code/ch9/s2/src/main/java/com/example/lunchbox/SecurityConfig.java
:::

::: steps
`.requestMatchers(HttpMethod.PUT, "/menu/**").hasRole("STAFF")` | **New: `hasRole`.** Only a caller with the role STAFF may PUT to any address under `/menu/`. The `**` stands for any ending.
`.requestMatchers(HttpMethod.GET, "/orders").hasRole("STAFF")` | Only staff may list all orders.
`.requestMatchers(HttpMethod.DELETE, "/orders/**").hasRole("STAFF")` | Only staff may cancel an order.
`GET /menu` and `GET /orders/{id}` are not in the new rules | `GET /menu` stays open by its own rule. `GET /orders/{id}` is handled by `anyRequest().authenticated()`, so any logged-in student may read it. The trap in "When it goes wrong" shows what that means.
Nothing else changed | `StudentLogin` already gave the role to Spring Security (Piece 55). The new rules only use it.
:::
:::

Start this version (`s3` of the code), promote Meera, and run the same script again. Then look at Asha's refused request in full, and let Meera change a price:

::: run ch9-s3-matrix show=steps step=4
:::

::: run ch9-s3-matrix show=steps step=5
:::

::: run ch9-s3-matrix show=steps step=6
:::

::: run ch9-s3-matrix show=steps step=7
:::

Asha's row is now **200, 403, 403**: the menu is open to her, and the other two are refused. The 403 says: "I know who you are, and you may not". Meera's row is 200 three times, and her price change shows up on the menu. The caller with no login still gets 401: not known.

**Step 5: where Spring Security stands next to chapter 8's filters.** In 9.3 the chain was outside `timingFilter` and `rushLimitFilter`. What does that mean for a thief who guesses Asha's password? Run eight guesses. The file of this version says `lunchbox.rush.limit=100` (the list in 9.2), so this run puts the limit back to 5 in each ten seconds with `--lunchbox.rush.limit=5` on the command line, which beats the file (chapter 7):

::: run ch9-s3-guess show=steps step=2
:::

Eight answers, **all 401**: no limit stopped him. And the log (the lines of `timingFilter` and `rushLimitFilter` from chapter 8) knows nothing about these eight requests:

::: run ch9-s3-guess show=server from=">> POST /students" cut=3
:::

Only the registration appears. The guesses were stopped by Spring Security, which stands outside both filters, so neither filter ever saw them. The limit of chapter 8 protects the orders but *not the login*, the very place where it is needed. The fix is one line in `application.properties`, which moves Spring Security's filter to order 3, inside the two filters of chapter 8:

::: piece Piece 59: security inside the limit
::: code code/ch9/s4/src/main/resources/application.properties title=application.properties from=code/ch9/s3/src/main/resources/application.properties
:::

::: steps
`spring.security.filter.order=3` | The order number of `springSecurityFilterChain` (it was -100, as the run of 9.3 showed). Now `timingFilter` (1) and `rushLimitFilter` (2) stand outside it, and it stands inside them.
:::
:::

The same eight guesses with that line:

::: run ch9-s4-guess show=steps step=2
:::

::: run ch9-s4-guess show=server from=">> GET /orders"
:::

The first four guesses answer 401 (an answer with no text after the code), and the next four answer 429 with the message of chapter 8. The registration was the first of the five requests that the limit allows. Every guess is in the log, refused ones too, as chapter 8 wanted. The limit now stands in front of the slow BCrypt check, so the guesses that come after the limit, from one client address, make the server do no more checks. (A thief who sends from many client addresses is another matter: the limit counts each client address by itself.) This is the answer to the last "Why" of 9.2.

::: analogy
A building with a front door and a sign on each room. A person with no pass is sent back at the front door: that is 401. A person with a visitor's pass who tries the staff room finds a sign that says "staff only": that is 403. The pass says who you are, and the sign says where you may go. The person at the front desk who counts how many times
someone knocks stands *outside* the front door, so that the knocking is counted before the pass is checked.
**Where it stops being true:** a room sign belongs to a room. In Lunchbox the sign is on an address and a method, not on the data. The sign "any student may read an order" does not know *whose* order it is. The trap in "When it goes wrong" shows that.
:::
:::

::: names
::: define authorization
term: Authorization
plain: Deciding what a known caller may do. The rule looks at who the caller is, here at the caller's role, and at what is asked for, here an address and a method. If the rule says no, the answer is 403.
textbook: Authorization is the process of determining whether an authenticated principal (the caller whose identity has been checked) may perform a requested operation on a resource, by evaluating access rules against the principal's attributes.
letters: Often shortened to "authz".
confused: Not authentication. 401 asks who you are. 403 says: I know who you are, and the answer is no. In Spring Security a wrong password is a 401, not a 403. That is Spring's rule here, and it follows RFC 9110: 401 is for a request without valid credentials, and 403 is for a request that the server understood and refuses.
:::

::: define role
term: Role
plain: A label that says what kind of user someone is, here `STUDENT` or `STAFF`. Rules mention roles, not names, so that a new member of staff needs no new rule.
textbook: A role is a named set of permissions that is assigned to users. Access rules give a permission to a role, and a user holds the permissions of the roles assigned to them.
confused: Not a user and not a group of people: it is a label that the rules read. One person can hold more than one role. In Spring Security, `roles("STAFF")` and `hasRole("STAFF")` agree because Spring adds the same prefix `ROLE_` to both (seen in the jar of Spring Security with `javap`).
:::
:::

::: watch
Two requests for the same address, `PUT /menu/Idli`: one from Asha, one from Meera. The request meets the login first, and the rule second.

::: seq title="PUT /menu/Idli by a student and by staff"
lanes: Caller | BasicAuthenticationFilter | AuthorizationFilter | MenuController
Caller -> BasicAuthenticationFilter: PUT /menu/Idli, -u Asha // The login is checked first (9.3). It is right.
BasicAuthenticationFilter -> AuthorizationFilter: caller Asha, role STUDENT // The caller is known.
AuthorizationFilter -> Caller: 403 // The rule for PUT /menu/** wants STAFF. The refusal leaves through ExceptionTranslationFilter (9.3). The controller is not reached.
Caller -> BasicAuthenticationFilter: PUT /menu/Idli, -u Meera // Now Meera.
BasicAuthenticationFilter -> AuthorizationFilter: caller Meera, role STAFF // Known again.
AuthorizationFilter -> MenuController: the rule is satisfied // STAFF is what the rule wants.
MenuController -> Caller: 200, the dish with its new price // The method runs.
:::
:::

::: why
**Why two questions, in this order?** A rule that mentions a role needs a caller. So the login comes first. Then the rule has a name and a role to read. A caller that fails the first question never reaches the second.

**Why 403 for Asha and not 401?** 401 means "I do not know who you are", and asking again with the same login will not help. Asha is known. Trying again with the same login will give 403 again. A different login, or a different role for Asha, would change the answer. The two codes tell a client what to do next: log in, or ask somebody else.

**Why must the role come from the table and not from the request?** If the registration request could say `"role":"STAFF"`, every student would be staff after one request. So the role is typed in the code (`"STUDENT"`, Piece 54), and in this app the way to staff is a change made inside the database.

**Why do we write rules for addresses and methods?** The same address means different things to different methods: `GET /orders` reads, `DELETE /orders/101` destroys. A rule per method lets everyone read the menu and only staff change it.

**Why is the position of Spring Security a choice, and where should it be?** A refused request that Spring Security stops never reaches a filter that stands inside it. Outside the limit, guesses are not counted and not logged (the run above). Inside it, they are counted and logged, and the limit protects the slow BCrypt check. So the rate limit and the
log belong *outside* Spring Security. The one property above does that, without touching the filters of chapter 8.

**What does this not do?** The rules look at an address and a method, and at a role. They do not look at the data. The trap in "When it goes wrong" shows a student reading another student's order. Later chapters of this book add tests (chapter 10) that would catch it.
:::

::: worked kind=which-status title="Which status does each caller get?"
**Question.** The chain of Piece 58 is running. Which status does each caller get? (a) no login, `GET /orders`. (b) Asha, with the right password, `GET /orders`. (c) Meera, with the right password, `GET /orders`. (d) Meera, with a wrong password, `GET /orders`.

::: steps
(a) Is there a login? No. The rule for `GET /orders` is `hasRole("STAFF")`, which needs a caller. | Without a login the caller is "anonymous", and anonymous holds no role.
So the caller is unknown, and the answer is **401**. | 401 is for a caller that is not known.
(b) Login: right. Asha is known, with the role STUDENT. The rule wants STAFF (a role name, written in capitals). | The login passes, and then the rule is asked.
Known, and not allowed: **403**. | 403 is for a caller that is known and refused.
(c) Login: right. Meera is known, with the role STAFF. | The rule wants STAFF, and she has it.
The request reaches the controller: **200**. | Both questions answered yes.
(d) Login: wrong password. The login fails before any rule is read. | The filter that checks the login stands in front of the filter that checks the rules (9.3).
**401**, although Meera is staff. | A failed login makes the caller unknown.
**Final:** (a) 401, (b) 403, (c) 200, (d) 401. |
:::
:::

::: turn
::: q type=choice kind=which-status
q: The chain of Piece 58 is running. Asha is a student. She sends `DELETE /orders/101` with the right password. Which status does she get?
choice: 401, because only staff may cancel orders.
choice: 403, because she is known and the role STUDENT is not allowed to cancel.
choice: 200, because she is logged in.
answer: 2
mistake: 1 => 401 means the caller is not known. Asha logged in with the right password, so she is known.
mistake: 3 => Logging in is the first question only. The rule for `DELETE /orders/**` is the second, and it wants STAFF.
hint: Is Asha known? Then which question is left?
hint: Which role does the rule for `DELETE /orders/**` want, and which role has Asha?
solution: Asha is known (the password is right), so there is no 401. The rule for `DELETE /orders/**` wants the role STAFF and she has STUDENT, so the answer is **403**.
:::

::: q type=choice kind=which-status
q: The chain of Piece 58 is running. Meera is staff. She sends `PUT /menu/Idli` with a wrong password. Which status does she get?
choice: 200, because her role is STAFF.
choice: 403, because her password is wrong.
choice: 401, because the login fails before the rule is read.
answer: 3
mistake: 1 => The role is read only after the login has passed. With a wrong password, nothing is known about the caller yet.
mistake: 2 => 403 is for a caller who is known. A wrong password means the caller is not known.
hint: Which of the two questions comes first, and does Meera pass it?
hint: A role is only known for a caller that has logged in.
solution: The login is checked first and it fails, so the caller is not known and the answer is **401**. Her role never matters.
:::
:::

::: change
**Promote Asha, with no restart.** Roles are read from the table at every login. Asha is a student and is refused. Then the administrator changes her row, and Asha asks again with the same password:

::: run ch9-s3-promote show=steps
:::

First **403**, then, after one `UPDATE` and with no restart of Lunchbox, **200**. The role is not kept in the jar or in memory: it is read from the row each time. That is also the way to *remove* a role from a student who leaves the canteen's staff.
:::

::: wrong
::: trap
**Logged in is not the same as allowed to see this.** The rules of Piece 58 look at roles. The rule for `GET /orders/{id}` is only "logged in". Ravi orders. Then Asha reads Ravi's order, and places an order *in Ravi's name*, because the name in the body is not compared with the login:

::: run ch9-s3-bola show=steps step=3
:::

::: run ch9-s3-bola show=steps step=4
:::

::: run ch9-s3-bola show=steps step=5
:::

Asha reads order 101, which is Ravi's, and creates order 102 as Ravi. Roles cannot see this: both are students. The rule needs to know *whose* order it is. This family of mistakes is so common that OWASP, the group of the field study, puts it first in its list of the ten biggest risks for programming interfaces, in the edition of 2023: item `API1:2023`, "Broken Object Level Authorization" (read on 11 December 2026, at api-security.owasp.org; the list may change). The fix is a check in the code: compare the name on the login with the student of the order. "Your piece of Lunchbox" asks you to write it.
:::
:::

::: real in Git Bash
Take `matrix.sh` from the chapter's code, start the version of Piece 58 and register Asha and Meera with invented passwords (promote Meera with the `UPDATE` of Step 2). Run `bash matrix.sh` and compare *your* three rows with the ones above. Then promote Asha with `UPDATE students SET role = 'STAFF' WHERE name = 'Asha'` and run the script
again: her row must change with no restart. In the end set her back to `STUDENT`. (In PowerShell, `bash matrix.sh` works if `bash` is on your path; Git for Windows can put it there. Otherwise use Git Bash.) If your Meera row shows 403, look at the spelling of the role in the table: the rule wants `STAFF`, in capitals.
:::

::: hood A safer last rule, and what the order number is
The last rule of Piece 58 is `anyRequest().authenticated()`: "every address that no rule names is open to anybody who has logged in". A new controller that a developer adds next month is then open to every student, by default. A stricter last line is `anyRequest().denyAll()`: every address that no rule names is closed to everybody, and each new address needs a rule that opens it. The cost is one more line for each new address,
and the gain is that a forgotten rule leaves the address closed, not open. (Not run here.)
The number -100 of 9.3 is the default for `springSecurityFilterChain`, and the property `spring.security.filter.order` changes it. The run above shows the effect: with 3 the filter stands after `timingFilter` (1) and `rushLimitFilter` (2). The line of `Mapping filters` shows the new number:

::: run ch9-s4-filters show=server from="Mapping filters" cut=2
:::
:::

::: keep
- **Authorization** decides what a *known* caller may do. A **role** is a label (`STUDENT`, `STAFF`) kept in the table and read at each login. The role is never taken from the request.
- A rule in the chain names an address, a method and a role: `.requestMatchers(HttpMethod.PUT, "/menu/**").hasRole("STAFF")`. The first rule that fits decides, so the specific rules go above `anyRequest()`.
- **401** is "not known" (no login, or a wrong login). **403** is "known, and not allowed". Spring Security's filters stand outside chapter 8's by default. To count and log guesses, set `spring.security.filter.order=3`.

::: cards
What is the difference between 401 and 403? || 401: the server does not know who you are (no login, or a wrong login). 403: it knows, and the answer is no.
What is authorization? || Deciding what a known caller may do, from the caller's role and the address and method asked for.
What is a role, and where does Lunchbox keep it? || A label such as `STAFF` or `STUDENT`. It is a column of the `students` table, and it is read at every login.
Why must a request never be able to choose its own role? || Otherwise anyone could register as staff. The role is typed in the code, and staff are made by a change inside the database.
What does `hasRole("STAFF")` check? || That the caller, already logged in, has the role STAFF. A caller that is not logged in is refused with 401, and a caller with another role with 403.
Why does a wrong password on a staff address give 401 and not 403? || The login is checked before the rules. A failed login means the caller is not known, so no role is read.
Why does the rate limit have to stand outside Spring Security? || Refused logins stop in Spring Security. A filter inside it never counts or logs them. Outside, every guess is counted, and the slow BCrypt check is protected.
Which mistake do roles not catch? || A student reading or ordering in another student's name. The rule must compare the login with the owner of the data.
:::
:::

## Lab: attack your own Lunchbox
{id=ch9-lab kind=end}

::: lab Open endpoint, password in the log
**Goal.** Attack a copy of Lunchbox that has two mistakes in it, find both from the outside, close them, and prove with a script that they are closed.

**Safety.** Only your own computer, only your own copy of Lunchbox (`lab` in this chapter's code), only invented passwords. Never send these requests to a server that is not yours: that is an attack on somebody else, and it may be a crime where you live.

**0. The two mistakes.** A developer wanted to look at the students while testing, and left four changes behind. Together they make two mistakes. Three of the changes are shown below. The fourth is a method `all()` in `StudentStore`, which the controller calls. They are in the `lab` folder, and, apart from the script `check.sh`, which is new, they are the only difference in the code from the final project of 9.4:

::: code code/ch9/lab/src/main/java/com/example/lunchbox/DebugController.java title=DebugController.java
:::

```java
                .requestMatchers("/debug/**").permitAll()
```

```java
        System.out.println("new student: " + request);
```

The first block is an address that returns every row of the table. The second line, in the security rules of Piece 58, makes every address under `/debug/` open "for testing". The third is a line in the registration code that prints the request, to see what arrives. Use Git Bash for the whole lab: `check.sh` is a Bash script that uses `grep`, and Git Bash has both. Build the lab (`./mvnw -q package -DskipTests`) and start it so that its output is also written to a file. The file is how the script will look at the log:

```
PAYMENT_KEY=pay_test_FAKE_0000 java -jar target/lunchbox-0.0.1-SNAPSHOT.jar 2>&1 | tee target/lab.log
```

(`2>&1` joins the error output to the normal output, and `tee` copies it to the file as well as to the screen.)

**1. Attack the open endpoint.** Register Asha, as a student would. Then, with no login, ask for the address the developer left behind:

::: run ch9-lab-attack show=steps step=1
:::

::: run ch9-lab-attack show=steps step=2
:::

A caller with no name and no password has the whole table: the names, the roles and the stored fingerprints. The thief did not need to steal the database. He asked. Now the slow check of BCrypt (9.2) is all that stands between the thief and the passwords. It should not have to be.

**2. Attack the log.** Passwords go into the log when somebody prints the request. Search the file for the words that the line printed:

::: run ch9-lab-attack show=steps step=4
:::

The first line is Asha's request, with her password in plain letters. A log is read by many people and copied to many places. A password in it is a password that is no longer secret. The record's own `toString` wrote it, as in chapter 7.

**3. Let a script find both.** The script `check.sh` sends one request for each address that must be closed, with no login. It then registers a student with an easy-to-find password and searches the log file for it. Every line says PASS or FAIL, and the exit code is the number of problems:

::: run ch9-lab-attack show=steps step=3
:::

The script found {= grab("ch9-lab-attack", r"(\d+) problem", 2) =} problems: the open address and the password in the log. The five other addresses are closed, with 401.

**4. Close both.** Delete `DebugController.java` and the rule line that opens `/debug/`. Change the printing line so that it prints only the name. Last, make the record hide its own password: its `toString` writes `password=****`, so printing the record later does not show the password. The folder `labfixed` has all four fixes:

::: code code/ch9/labfixed/src/main/java/com/example/lunchbox/RegisterRequest.java title=RegisterRequest.java from=code/ch9/s4/src/main/java/com/example/lunchbox/RegisterRequest.java
:::

::: code code/ch9/labfixed/src/main/java/com/example/lunchbox/StudentController.java title=StudentController.java from=code/ch9/lab/src/main/java/com/example/lunchbox/StudentController.java
:::

**5. Run the same script again.** Build and start `labfixed` the same way, and run `bash check.sh` again. The address that was open now answers 401, as every other address does, and the log holds the name only:

::: run ch9-labfixed-check show=steps step=2
:::

::: run ch9-labfixed-check show=steps step=3
:::

::: run ch9-labfixed-check show=steps step=4
:::

**6. Predict, then check.** Add a new address `GET /students/{name}/hash` that returns one stored fingerprint, and say, before you run the script, whether it passes. (Hint: which rule catches it? Look at the last rule of Piece 58.) Then add a line to `check.sh` for it, so the script tests what you just built.

**What you learned:** a hole is easier to find from the outside, with a script, than by reading code. The open `/debug/` address is the kind of fault that OWASP lists as Security Misconfiguration (settings or rules left wrong; item `API8:2023` in its list of 2023, which names unnecessary features that are left enabled). The password in the log is a second fault of its own: a secret written where many people can read it. A script that stays in the project turns a fix into a check that can be run again after every change. It will not find a hole that nobody wrote a line for. That is why chapter 10 adds real tests.
:::

## Field study: a leak of fingerprints with no salt
{id=ch9-field kind=end}

::: field A leak of passwords, and the guidance written after such leaks
**The case.** On 5 June 2012, the passwords of nearly 6.5 million LinkedIn accounts were stolen. This is as the page [2012 LinkedIn hack](https://en.wikipedia.org/wiki/2012_LinkedIn_hack) of Wikipedia tells it, read on 11 December 2026. Wikipedia is a secondary source, and the numbers are not checked against LinkedIn's own words. The page says the passwords had been hashed without a salt, so that experts could read many of them back with standard lists of ready-made fingerprints (the thief's list of 9.1). It also says that in May 2016 another 100 million addresses and hashed passwords turned up, said to come from the same 2012 theft, and that LinkedIn then made the passwords of all users who had not changed them since 2012 stop working.

**The guidance.** OWASP, a non-profit group that publishes free security advice, keeps the [Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html), read on 11 December 2026. It says, in our words: use Argon2id first. If it is not available, use scrypt. BCrypt is for legacy systems (older systems where Argon2id and scrypt are not available), with a work factor of 10 or more. PBKDF2 (an older recipe that repeats one simple step many times) only where a rule requires tools approved under FIPS-140 (a standard of the United States government); then it wants 600,000 rounds when its inner step is SHA-256, and other inner steps need other numbers. Give every password its own random salt. And, since BCrypt reads only 72 bytes, set a longest password length to match. The page may have changed since this was read.

**What it shows.** The page says that LinkedIn's table had no salt, Step 4 of 9.1. With a salt, the thief could not have made one list to use on every row, and each guess would have been one row's work. The page does not say how fast the hash was. The advice since then goes further and asks for a slow hash and a work factor, 9.2: then every guess costs time as well. Lunchbox's BCrypt, cost 10, is the minimum of this guidance for BCrypt, and BCrypt is not its first choice. The choice is yours to make with your own hardware: the run in 9.2 shows what each extra step of cost costs.

**How would I build this?** Questions, not answers:

1. Which step of 9.1 would have helped LinkedIn's users, and which would not (hint: a user with the password `123456`)?
2. In 9.2 the cost of 10 took {= grab("ch9-s1-bcrypt", r"cost 10: (\d+) ms", 0) =} ms, and each extra step doubles it. How many milliseconds is cost 13? What does it do to a rush of 600 logins at once?
3. Spring Security has a class `Argon2PasswordEncoder` in the same library as `BCryptPasswordEncoder` (checked in the jar). What would you change in `PasswordConfig` to use it (hint: it needs the library BouncyCastle as one more dependency, as the jar shows), and what would happen to the rows that are already stored?
4. The 2016 part says LinkedIn made old passwords stop working. What does a service have to be able to do, in its code, to do that to every user at once?
:::

## Your piece of Lunchbox
{id=ch9-project kind=end}

::: project Lunchbox 0.9: a door and a sign
**What you have now:** students register, and the table keeps a BCrypt stored text with the cost and a random salt inside. Every request meets Spring Security's filter chain, which stands inside chapter 8's timing filter and rate limit (`spring.security.filter.order=3`). `GET /menu` and `POST /students` are open. `PUT /menu/{dish}`, `GET /orders` and `DELETE /orders/{id}` are for the role STAFF. Everything else needs a login. `check.sh` tries six addresses with no login, and looks for one test password in the log.

**Finish it:**

1. Close the hole of the Trap in 9.4. Make `GET /orders/{id}` answer 403 unless the caller is the student of that order or has the role STAFF. (Hint: Spring gives a controller method the caller if it has a parameter of the type `Authentication`; its `getName()` is the login name.) Check with the three requests of that Trap.
2. Take the name of an order from the login, not from the body. In `POST /orders`, answer 403 if `student` in the body is not the login name. Say in one line why a server must not believe a name that the client typed.
3. Add a rule for passwords: at least 8 characters, and at most 72 *bytes*. (`@Size` counts characters. To count bytes, turn the text into bytes with `getBytes(StandardCharsets.UTF_8)` and take the `length` of the result.) Say what a password of 40 letters `₹` does.
4. Raise the cost to 12 in `PasswordConfig`. Register a new student, log in with her and with Asha (made at cost 10), and write down both times. Say why Asha's login still works.
5. Break it on purpose. Take `spring.security.filter.order=3` out and run the eight guesses of 9.4 again. Put the line `.anyRequest().authenticated()` *above* the line for `POST /students` and read the error. Take `csrf.disable()` out and say what Asha's order gets. Write one line for each: what you did and what you saw.
6. Add to `check.sh` a login as Asha and a check that she gets 403 on `GET /orders/` plus the id of another student's order.

**Done when:** `bash check.sh` prints 0 problems; Asha reading Ravi's order gets 403; the eight guesses give four 401 and four 429; and no password appears in the log, in a response or in a file.

**Still wrong:** the logins travel in plain HTTP on your laptop, and HTTP Basic needs HTTPS on a real server; no test checks any of these rules (chapter 10); there is no way to change a password, no lock after many wrong guesses, and no way to log out; changed prices live in a map in memory and are lost at restart; the rate limit counts each client address by itself, so a whole school behind one address shares one limit; and a thief that has the table can still guess row by row, only slowly (9.2).
:::

## The whole picture
{id=ch9-whole kind=end}

::: whole
A service that has accounts has to decide what it stores about a password, and it should store nothing from which the password can be read back. A **hash** is a function that maps a text of any length to a code of fixed length, is the same for the same text, and cannot practically be run backwards. The service keeps the hash and, at a login, hashes what was typed and compares. Plain hashing leaves two weaknesses: equal passwords give equal hashes, and a table of hashes made once serves every row. A **salt**, a random value that is unique to each user and stored beside the hash, is combined with the password before hashing, so that equal passwords give different hashes and no shared table helps. A salt is not secret, and it does not make a weak password strong.

What remains is guessing. **Brute force** tries every candidate secret and has a cost equal to the number of candidates times the cost of testing one; a PIN of n digits has 10^n candidates, and a general-purpose hash such as SHA-256 tests millions in a second. A password-hashing function adds a **work factor**, a parameter that makes one hash slow on purpose. BCrypt's cost *c* means 2^*c* rounds, and its stored text carries the version, the cost and the salt, so that `PasswordEncoder.matches` needs only that text and the cost can be raised for new passwords without breaking old ones.

Spring Security applies this at the edge of the application. **Authentication** establishes who a caller is. With **HTTP Basic** the caller sends a name and password, Base64-encoded, in the `Authorization` header of every request, which is why it needs an encrypted connection. A `UserDetailsService` supplies the stored text for a name; the `PasswordEncoder` compares; a failure is answered with 401 and the header `WWW-Authenticate`. All of this runs in the **security filter chain**, an ordered list of servlet filters that Spring Security registers as one filter of the server, `springSecurityFilterChain`, with a default order of -100. A filter of chapter 8 with a higher order number stands inside it and never sees a request that it refuses; so the rate limit and the log are given lower numbers, here by setting the order of the chain to 3.

**Authorization** decides what an authenticated caller may do. Each user holds a **role**, read from the table at each login and never from the request, and the rules of the chain give addresses and methods to roles. A caller that is not known is refused with 401, a caller that is known and not allowed with 403, and the login is checked before the rules. Roles do not see ownership: a student may still read another student's order unless the code compares the login with the owner of the data.

The one real thing that combines the chapter is Lunchbox 0.9 under its own script. `bash check.sh` sends a request with no login to each closed address and searches the log for a password. On the lab version it reports {= grab("ch9-lab-attack", r"(\d+) problem", 2) =} problems, and on the fixed version {= grab("ch9-labfixed-check", r"(\d+) problem", 2) =}. On the fixed version a caller with no login gets 401 on the staff addresses, Asha, a student, gets 403, Meera, who is staff, gets 200, and eight wrong guesses end in four 401 and four 429.
:::

## Reference
{id=ch9-ref kind=end}

::: reference Chapter 9, for looking up
**Which status, when**

| The request | Status | Why |
|---|---|---|
| no login, closed address | 401 | not known; `WWW-Authenticate: Basic` |
| wrong password, any address (even an open one) | 401 | the login is checked first |
| unknown name | 401 | the same as a wrong password |
| right login, role not allowed | 403 | known, and not allowed |
| right login, role allowed | the controller's own status | both questions answered yes |
| more than the limit from one address | 429 | chapter 8's rate limit, when it stands outside Spring Security |

**Commands**

| To do | Command |
|---|---|
| Log in with curl | `curl -u Asha:idli123 http://localhost:8080/orders` |
| See the header that was sent | `curl -v -u Asha:idli123 URL`, then find the line `> Authorization: Basic ...` |
| Decode it | give the part after `Basic ` to the command `base64 -d` (the Real part of 9.3 shows how) |
| Print the status code after the answer | `curl -sS -w "%{http_code}\n" URL` |
| Make a student staff (in Git Bash) | `./sql.sh lunchbox "UPDATE students SET role = 'STAFF' WHERE name = 'Meera'"` |
| Run the lab's script (in Git Bash) | `bash check.sh` (Lunchbox running, output also in `target/lab.log`) |

**Spring and Java**

| Name | Meaning |
|---|---|
| `MessageDigest.getInstance("SHA-256")` | the hash recipe of the JDK; `digest(bytes)` gives the bytes of the hash |
| `HexFormat.of().formatHex(bytes)` | write bytes as hex characters |
| `PasswordEncoder` | interface: `encode(password)` stores, `matches(typed, stored)` checks |
| `BCryptPasswordEncoder(cost)` | the implementation; the default cost is 10; each +1 doubles the time |
| `@Bean` | on a method in a `@Configuration` class: Spring keeps the result as a bean |
| `UserDetailsService` | interface: `loadUserByUsername(name)` returns the stored text and the role |
| `SecurityFilterChain` | the bean that holds the rules and the login method, built from `HttpSecurity` |
| `.requestMatchers(HttpMethod.PUT, "/menu/**").hasRole("STAFF")` | the rule for one method and address; the first rule that fits decides |
| `.permitAll()` / `.authenticated()` | anyone / anyone who has logged in |
| `spring.security.filter.order=3` | the order number of Spring Security's filter (default -100) |

**Failure messages and their meaning**

| You see | Meaning | Fix |
|---|---|---|
| `NoSuchAlgorithmException: SHA-265 MessageDigest not available` | the name of the recipe is spelt wrong | `SHA-256` |
| `password cannot be more than 72 bytes` (a 500) | BCrypt cannot take it | refuse long passwords with a rule, `@Size(max = 72)` |
| `Can't configure requestMatchers after anyRequest` | a rule stands below `anyRequest()` | put `anyRequest()` last |
| 401 on a POST with the right password, and `Invalid CSRF token` in the log | the protection for browsers is on | `csrf.disable()` for a phone app (Piece 56) |
| 403 for Meera | her row says `STUDENT` | `UPDATE students SET role = 'STAFF' ...` |
| a login written as `encode(typed).equals(stored)` fails for the right password | `encode` makes a new salt each time | use `matches(typed, stored)` |
:::

## Practice paper
{id=ch9-paper kind=end}

::: paper Chapter 9 · 30 marks · 45 minutes
**Q1. (5 marks)** A stolen table has the rows (Rohan, 8d3f21), (Mira, c9a0b7), (Arjun, 8d3f21). Each fingerprint is made by SHA-256 with no salt, and is shortened here to six characters (treat equal short codes as equal fingerprints). What can the thief conclude, before he looks at any list? Why can Lunchbox check a login at all without keeping the password?

::: fold Model answer and marking
Rohan and Arjun almost certainly have the same password (2), because the same text always gives the same fingerprint and, in practice, two different texts do not give the same one (1). Mira's differs, so her password is different (not asked, no mark). Lunchbox hashes the password that was typed, and compares the result with the stored fingerprint (1). It never needs the password itself (1).
:::

**Q2. (5 marks)** A thief has a list of 1,000 common passwords. The table has 600 rows. How many fingerprints does he have to make if the table has no salt, and how many if every row has its own salt? Say what the salt does not do.

::: fold Model answer and marking
With no salt he makes the fingerprint of each password in the list once, {= 1000 =} fingerprints, and looks every row up in it (2). With a salt each row needs its own list, so 600 × 1000 = {= 600*1000 =} fingerprints (2). A salt does not make a weak password strong: a password on his list is still found, and he is only slowed down by the number of rows (1).
:::

**Q3. (6 marks)** A 6-digit PIN is stored as a fingerprint. A thief's program makes 4,000,000 guesses each second. How many seconds does it need, at most, to try every PIN? If every guess instead costs 0.05 seconds (a BCrypt check), how many hours is that?

::: fold Model answer and marking
A 6-digit PIN has 10^6 = {= 10**6 =} possibilities, since each of the 6 digits has 10 choices (2). The time at most is 1,000,000 / 4,000,000 = {= 10**6 / 4000000 =} seconds (2). With BCrypt: 1,000,000 × 0.05 = {= 10**6 * 0.05 =} seconds, which is {= round(10**6 * 0.05 / 3600, 1) =} hours (2).
:::

**Q4. (5 marks)** The chain of Piece 58 is running. Give the status for each: (a) `GET /orders` with no login. (b) `GET /orders` by Asha, a student, with the right password. (c) `PUT /menu/Idli` by Meera, staff, with the right password. (d) `GET /menu` with a wrong password.

::: fold Model answer and marking
(a) 401 (1): not known. (b) 403 (1): known, and the role STUDENT is not allowed. (c) 200 (1): the role is STAFF, and the controller answers. (d) 401 (1): a login that is sent is checked first, even on an open address (1).
:::

**Q5. (5 marks)** Spring Security's filter has order -100. `timingFilter` has order 1 and `rushLimitFilter` has order 2. A thief sends 8 wrong passwords for Asha with the limit set to 5. What happens, and what one line of `application.properties` changes it? What does the log show after the change?

::: fold Model answer and marking
A lower number stands further out (1), so Spring Security stands outside both filters. Its 401 answers stop each request before the other two filters see it: all 8 get 401, are not counted and are not logged (2). `spring.security.filter.order=3` puts it inside them (1). Then the requests past the limit get 429, and every request, refused ones too, is in the log (1).
:::

**Q6. (4 marks)** A reviewer finds that anyone with no login can call `GET /debug/students` and sees stored fingerprints, and that the log contains `new student: RegisterRequest[name=Asha, password=idli123]`. Name both mistakes, and say how to close each.

::: fold Model answer and marking
An address left open (1): delete the controller and the rule that opens it, so that `anyRequest().authenticated()` closes it (1). A password in the log (1): do not print the request, or print only the name, and let the record hide the password in its own `toString` (1).
:::
:::

## Cheat sheet
{id=ch9-cheat kind=end}

::: cheat Chapter 9 on one page
**The picture:** a door and a sign. First "who are you?" (authentication, wrong or missing: **401**). Then "may you do this?" (authorization, known but not allowed: **403**).

**Keep a fingerprint, not the password:** a hash is the same for the same text and has no known practical way back. A salt (random, different for each user, stored beside it, not secret) stops one list from fitting every row. A slow hash (work factor) makes each guess cost time: BCrypt cost *c* is 2^*c* rounds, +1 doubles. PIN of *n* digits: 10^*n* guesses at most.

**Use BCrypt:** `PasswordEncoder` with `encode` to store and `matches(typed, stored)` to check, one bean from `@Bean new BCryptPasswordEncoder()`. Never `encode(typed).equals(stored)`. At most 72 bytes.

**HTTP Basic:** header `Authorization: Basic base64(name:password)` in every request: `curl -u name:password`. Base64 is not a lock: in a real service, HTTPS only. A wrong login gets 401, even on an open address.

**The chain:** `SecurityFilterChain` bean. Rules from the top, first fit decides, `anyRequest()` last. `permitAll()` for `GET /menu` and `POST /students`; `hasRole("STAFF")` for price change, all orders and cancel. Roles come from the table, never from the request. `csrf.disable()` for a phone app, not for a page that uses cookies.

**Next to chapter 8:** `springSecurityFilterChain` has order -100: outside the timing filter and the rate limit. `spring.security.filter.order=3` puts the limit and the log in front of the slow login check.

**Never:** keep a password, log a request that holds one, leave a `/debug/` address open, take the role or the student name from the request body, send a Basic login over plain HTTP in production.

**Traps seen:** `SHA-265` is not an algorithm; `==` between two fingerprints made one after the other is false; a password over 72 bytes is a 500; 401 on a right password may be CSRF; a rule below `anyRequest()` stops the start; logged in is not allowed to see this order.
:::
