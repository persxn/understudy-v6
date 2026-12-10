"""Third pass on chapter 4 (re-score 6/10): the remaining stops, verified by reading the text."""
from pathlib import Path

P = Path(__file__).resolve().parents[1] / "ch4.md"
EDITS = [
("""**A small idea first: kinds of kinds.** Every dosa is a dish. Imagine a made-up class `Dish` and a class `Dosa`
(Lunchbox's real `Dish` is a record, so it stays as it is). In Java we write `class Dosa extends Dish`, and
`extends` means "is a kind of". Whatever a `Dish` can do, a `Dosa` can do too, and a `Dosa` fits wherever a `Dish` is
asked for. We say `Dosa` is *below* `Dish` (Java calls this *inheritance*).""",
"""**A small idea first: kinds of kinds.** Every dog is an animal. In Java we can write `class Animal { }` and
`class Dog extends Animal { }`: `extends` means "is a kind of". Whatever an `Animal` can do, a `Dog` can do too,
and a `Dog` fits wherever an `Animal` is asked for. We say `Dog` is *below* `Animal` (Java calls this
*inheritance*). Exceptions form exactly such a family tree:

```
Exception
└── RuntimeException
    └── IllegalArgumentException
```
"""),
("""`IllegalArgumentException` is a kind of `RuntimeException`, and `RuntimeException` is a kind of `Exception`. A `catch`""",
 """Reading it downwards: `IllegalArgumentException` is a kind of `RuntimeException`, which is a kind of `Exception`. A `catch`"""),
("""`Exception` itself is **checked**: the compiler makes every method that can throw it either catch it or *announce* it
with `throws`:""",
 """`Exception` itself is **checked**: the compiler makes every method that can throw it either catch it or *announce* it
with `throws` (write `throws Exception` after the method's brackets). The rule of thumb: a kind below
`RuntimeException` needs no `throws`; any other `Exception` does:"""),
("""`ResponseEntity.created(where).body(receipt)` | Status **201 Created**, a `Location` header with the new order's address, and the receipt as the body.""",
 """`ResponseEntity.created(where).body(receipt)` | Status **201 Created**, a `Location` header with the new order's address (`where`, built just above, is the address `/orders/` plus the new order's number), and the receipt as the body."""),
("""`super("No such dish: " + dish)` | `super(…)` calls the constructor of the kind above (here `RuntimeException`) and hands it the message, so that `getMessage()` returns it.""",
 """`super("No such dish: " + dish)` | Our class is a kind of `RuntimeException`, and `super(…)` passes the message up to `RuntimeException`'s own constructor, just as `new` passes values to a constructor. That is how `getMessage()` later returns it."""),
("""`for (FieldError error : e.getFieldErrors())` | Spring's exception holds one `FieldError` per broken rule; we turn each into one line of text.""",
 """`for (FieldError error : e.getFieldErrors())` | `e` is the exception Spring throws when `@Valid` finds broken rules (its kind is `MethodArgumentNotValidException`). It holds one `FieldError` (one broken rule on one field) per problem; we turn each into one line of text in our `broken` list."""),
("""This is Spring Boot 4, with Jackson 3: a missing `int` is refused. Spring Boot 3, with Jackson 2, silently used 0
instead.""",
 """A missing `int` is refused with 400. (Older versions, Spring Boot 3 with Jackson 2, silently used 0 instead: a
good reason to know which version you are on.)"""),
("""In the earlier reply for three broken rules (the second request of the first run in this section) the list
happened to follow the JSON.""",
 """In the reply to the order with three problems, above, the list happened to follow the JSON."""),
("""The rules worked (the run listed `lines[0].quantity`), but the library prefers `@Valid` *inside* a container's angle brackets `< >`,
as in `List<@Valid OrderLine>`. Arrays have no angle brackets, and lists arrive in chapter 5, so for now we
keep the array and the warning, and we will use the list spelling then.""",
 """The rules worked (the run listed `lines[0].quantity`); the warning is about a newer way of writing the same rule.
Ignore it for now: chapter 5 switches from arrays to lists, and the warning goes away then."""),
("""and now `Pizza` costs one skipped line instead of the whole run, and `Vada: 25` prints.""",
 """and now only the Pizza line is skipped, instead of the whole program stopping, and `Vada: 25` prints."""),
("""Does `@Min(1)` reject `null`? || No: rules other than `@NotNull`, `@NotBlank` and `@NotEmpty` accept `null`.""",
 """Does `@Min(1)` reject `null`? || No: `@Min`, `@Max` and `@Size` accept `null`; use `@NotNull` (or `@NotBlank`, `@NotEmpty`) to forbid it."""),
]
s = P.read_text(encoding="utf-8")
for old, new in EDITS:
    if s.count(old) != 1:
        raise SystemExit(f"{s.count(old)} matches for {old[:70]!r}")
    s = s.replace(old, new)
P.write_text(s, encoding="utf-8", newline="\n")
print(f"ch4.md: {len(EDITS)} edits")
