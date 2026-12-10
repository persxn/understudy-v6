"""Declare where each language feature is taught or glossed (W14), and fix the @interface false alarm."""
import re
from pathlib import Path

BOOK = Path(__file__).resolve().parents[1]
ADD = {  # (file, section id): extra meta
    ("ch1.md", "wait"): "code_glosses=exceptions",
    ("ch2.md", "annotations"): "code=annotations,reflection",
    ("ch3.md", "interfaces"): "code=interfaces",
    ("ch3.md", "container"): "code_glosses=generics",
    ("ch4.md", "order-in"): "code=records",
    ("ch4.md", "failing"): "code=exceptions,inheritance code_glosses=threads",
}
for (name, sid), extra in ADD.items():
    p = BOOK / name
    s = p.read_text(encoding="utf-8")
    m = re.search(r"^\{id=" + re.escape(sid) + r" [^}\n]*\}$", s, re.M)
    if not m:
        raise SystemExit(f"{name}: no section {sid}")
    line = m.group(0)
    s = s.replace(line, line[:-1] + " " + extra + "}", 1)
    p.write_text(s, encoding="utf-8", newline="\n")
    print(f"{name}/{sid}: + {extra}")

t = BOOK / "book.toml"
s = t.read_text(encoding="utf-8")
old = "interfaces = '\\b(interface|implements)\\b'"
if s.count(old) != 1:
    raise SystemExit("interfaces pattern not found")
s = s.replace(old, "interfaces = '(?<!@)\\binterface\\b|\\bimplements\\b'")
t.write_text(s, encoding="utf-8", newline="\n")
print("book.toml: @interface excluded")
