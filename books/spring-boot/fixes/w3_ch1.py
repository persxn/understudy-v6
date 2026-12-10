"""Convert section 1.1's port-count worked example and its numeric question to one W3 example spec."""
import re
from pathlib import Path

P = Path(__file__).resolve().parents[1] / "ch1.md"
s = P.read_text(encoding="utf-8")

NEW = '''::: example id=ex-ports kind=port-count title="How many ports, and the largest one"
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
:::'''

m1 = re.search(r"::: worked kind=port-count .*?\n:::\n:::\n", s, re.S)          # worked block (ends with steps ::: then :::)
m2 = re.search(r"::: q type=number kind=port-count\n.*?\n:::\n", s, re.S)
assert m1 and m2, "blocks not found"
s = s[:m2.start()] + s[m2.end():]                     # remove the old question (it comes later in the file)
s = s[:m1.start()] + NEW + "\n" + s[m1.end():]
P.write_text(s, encoding="utf-8", newline="\n")
print("converted:", m1.group(0).count("\n"), "+", m2.group(0).count("\n"), "lines replaced")
