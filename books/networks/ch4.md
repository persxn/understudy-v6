+++
num = 4
title = "Addresses and subnets"
promise = "After this chapter you can read any IPv4 address as one bar of 32 bits split into N | S | H, work out masks, subnets, host counts and address ranges by hand, and share a big block among buildings of different sizes, knowing why every rule is what it is."
time = "3 hours"
+++

::: open
**The story.** The school has one block of addresses for its whole network, and three new buildings: a lab block
with about 8000 devices (sensors included), a library and an office with about 4000 each, and a staff block with
about 2000. Every device needs its own address, each building needs its own range so that traffic can be kept
apart, and nothing may overlap. This chapter is how you cut the block.

**The one picture of this chapter: the bar.** An address is one bar of 32 bits. A line drawn across it splits it
into the part that names the **network** (N), the part you borrow to number **subnets** (S), and the part left to
number **hosts** (H). Every question in this chapter is a question about where the lines are on the bar.

::: svg caption="The bar. 32 bits, read left to right. N bits are given to you, S bits are borrowed from the host side, H bits are what is left. N + S + H = 32."
<svg viewBox="0 0 360 150" role="img" aria-label="A bar of 32 cells: 24 cells N, 3 cells S, 5 cells H">
<g>
<rect x="8" y="28" width="252" height="40" fill="#74c0fc" stroke="#141414" stroke-width="2.5"/>
<rect x="260" y="28" width="31.5" height="40" fill="#ffbe0b" stroke="#141414" stroke-width="2.5"/>
<rect x="291.5" y="28" width="52.5" height="40" fill="#63e6be" stroke="#141414" stroke-width="2.5"/>
<g stroke="#141414" stroke-width="0.8" opacity="0.55">
<path d="M18.5 28v40M29 28v40M39.5 28v40M50 28v40M60.5 28v40M71 28v40M81.5 28v40M92 28v40M102.5 28v40M113 28v40M123.5 28v40M134 28v40M144.5 28v40M155 28v40M165.5 28v40M176 28v40M186.5 28v40M197 28v40M207.5 28v40M218 28v40M228.5 28v40M239 28v40M249.5 28v40M270.5 28v40M281 28v40M302 28v40M312.5 28v40M323 28v40M333.5 28v40"/>
</g>
<path d="M92 24v48M176 24v48M260 24v48" stroke="#141414" stroke-width="2.5"/>
<text x="134" y="54" text-anchor="middle" font-weight="800" font-size="18" style="fill:#141414">N = 24</text>
<text x="275.7" y="54" text-anchor="middle" font-weight="800" font-size="14" style="fill:#141414">S</text>
<text x="317.7" y="54" text-anchor="middle" font-weight="800" font-size="14" style="fill:#141414">H</text>
<text x="50" y="18" text-anchor="middle" font-size="12" class="ink">octet 1</text>
<text x="134" y="18" text-anchor="middle" font-size="12" class="ink">octet 2</text>
<text x="218" y="18" text-anchor="middle" font-size="12" class="ink">octet 3</text>
<text x="302" y="18" text-anchor="middle" font-size="12" class="ink">octet 4</text>
<text x="8" y="92" font-size="13" class="ink">given: names the network</text>
<text x="344" y="92" text-anchor="end" font-size="13" class="ink">borrowed · left for hosts</text>
<text x="176" y="124" text-anchor="middle" font-size="14" font-weight="800" class="ink">N + S + H = 32</text>
<text x="176" y="143" text-anchor="middle" font-size="12" class="ink">subnets = 2^S · addresses per subnet = 2^H · hosts = 2^H − 2</text>
</g>
</svg>
:::

Nothing in this chapter needs memorising. Each rule can be read off the bar.

::: readiness
Can you work out 2⁵ and 2¹³ by doubling? || 2, 4, 8, 16, 32 for 2⁵; keep doubling to 8192 for 2¹³. If doubling is slow for you, practise it first: every answer here is a power of two. ||
Can you write 37 as 8 binary digits? || `00100101`: 32 + 4 + 1. || bar32
Do you know what /27 means and what the mask 255.255.255.224 says? || 27 network bits; the mask is 27 ones then 5 zeros, written as four numbers. || nsh
Can you split 192.168.10.0/24 into 8 subnets and give each one's range? || Borrow 3 bits: /27 blocks of 32 addresses: .0–.31, .32–.63, … || subnets
Can you give 198.16.0.0 to four buildings needing 8000, 4000, 4000 and 2000 addresses? || Biggest first: /19, /20, /20, /21 at 198.16.0.0, .32.0, .48.0, .64.0. || vlsm
:::
:::

## 4.1 An address is a bar of 32 bits
{id=bar32 teaches=ip-address,octet,dotted-decimal needs=binary,power-of-two time=30}

::: already
Can you turn any number from 0 to 255 into 8 binary digits and back? Then [skip to 4.2](#nsh).
:::

::: question
The library's printer has the address `192.168.10.37`. Four numbers with dots. Why four? Why is none of them ever
bigger than 255? And what is the printer's address *really*, to the network?
:::

::: breath
An IPv4 address is one number made of **32 bits** (32 zeros and ones). To make it readable, we cut it into four
pieces of 8 bits and write each piece in ordinary decimal, with dots between: that is why there are four parts and
why each is at most 255.
:::

::: build
Start from one piece. Eight bits have place values, just like the digits of a decimal number, except each place is
worth **double** the one to its right instead of ten times:

| place | 128 | 64 | 32 | 16 | 8 | 4 | 2 | 1 |
|---|---|---|---|---|---|---|---|---|
| bit of 37 | 0 | 0 | 1 | 0 | 0 | 1 | 0 | 1 |

37 = 32 + 4 + 1, so the bits under 32, 4 and 1 are 1 and the rest are 0: `00100101`. Do the same for each of the
four numbers, put the four 8-bit pieces side by side, and you have the bar: 32 bits, one after another. The dots
are only for people; the network sees one row of 32 bits.

::: example id=ex-binary kind=to-binary title="An octet in binary"
var: n = 37 | 0..255
ask: Write {n} as 8 binary digits.
step: Place values, left to right: 128, 64, 32, 16, 8, 4, 2, 1. | Each place is double the one to its right.
step: 128: {= floor(n/128) % 2 =}. What is left: {= n % 128 =}. | A place gets a 1 if its value fits into what is left; then subtract it.
step: 64: {= floor(n/64) % 2 =}. Left: {= n % 64 =}. | Same test with the next place.
step: 32: {= floor(n/32) % 2 =}. Left: {= n % 32 =}. | …
step: 16: {= floor(n/16) % 2 =}. Left: {= n % 16 =}. | …
step: 8: {= floor(n/8) % 2 =}. Left: {= n % 8 =}. | …
step: 4: {= floor(n/4) % 2 =}. Left: {= n % 4 =}. | …
step: 2: {= floor(n/2) % 2 =}. Left: {= n % 2 =}. | …
step: 1: {= n % 2 =}. Left: 0. | Whatever is left (0 or 1) is the last bit.
final: {n} = {= floor(n/128) % 2 =}{= floor(n/64) % 2 =}{= floor(n/32) % 2 =}{= floor(n/16) % 2 =}{= floor(n/8) % 2 =}{= floor(n/4) % 2 =}{= floor(n/2) % 2 =}{= n % 2 =} in binary.
practice: Write **{n}** as 8 binary digits (type all 8, leading zeros included).
try: n = 1..254
start: n = 200
answer: (floor(n/128)%2)*10^7 + (floor(n/64)%2)*10^6 + (floor(n/32)%2)*10^5 + (floor(n/16)%2)*10^4 + (floor(n/8)%2)*1000 + (floor(n/4)%2)*100 + (floor(n/2)%2)*10 + n%2
mistake: n => That is {n} in decimal again. Write it with only 0s and 1s, using the place values 128 … 1.
hint: Start with 128: does it fit into {n}? If yes, write 1 and subtract 128.
hint: Go down the places 64, 32, 16, 8, 4, 2, 1, each time asking "does it fit into what is left?".
:::
:::

::: names
::: define ip-address
term: IP address
plain: The number that identifies a device's connection on a network, so that data can be delivered to it. In IPv4 it is 32 bits long.
textbook: An IPv4 address is a 32-bit identifier assigned to a network interface, conventionally written in dotted-decimal notation, of which a leading part identifies the network and the remainder the host.
letters: **I**nternet **P**rotocol. IPv4 is version 4 (32-bit); IPv6 is version 6 (128-bit).
confused: A **port** picks the program on a device; the IP address picks the device's connection. A device with Wi-Fi and a cable has two IP addresses.
:::

::: define octet
term: Octet
plain: A group of 8 bits; each of the four numbers in an IPv4 address is one octet, so it is between 0 and 255.
textbook: An octet is a unit of eight bits; an IPv4 address consists of four octets.
read: From Latin *octo*, eight. Networking says "octet" rather than "byte" because some old machines had bytes that were not 8 bits.
confused: The value of an octet (0–255) is not the number of bits (always 8).
:::

::: define dotted-decimal
term: Dotted decimal
plain: Writing a 32-bit address as four octets in decimal, separated by dots: `192.168.10.37`.
textbook: Dotted-decimal notation represents a 32-bit IPv4 address as four decimal octet values separated by periods.
confused: The dots are for people only. Nothing on the wire marks where an octet ends.
:::
:::

::: watch
::: frames
**37 → 8 bits.** Place values 128 64 32 16 8 4 2 1. 128 does not fit into 37: 0. 64: 0. 32 fits: **1**, 5 left.
16: 0. 8: 0. 4 fits: **1**, 1 left. 2: 0. 1 fits: **1**. → `00100101`.
---
**The four octets.** 192 → `11000000`, 168 → `10101000`, 10 → `00001010`, 37 → `00100101`.
---
**The bar.** `11000000 10101000 00001010 00100101`: written without gaps, 32 bits in one row. That row, not the
dotted text, is the printer's address on the network.
:::
:::

::: why
**Why can an octet not go above 255?** Eight bits all 1 is 128 + 64 + … + 1 = 2⁸ − 1 = {= 2**8 - 1 =}. There is
no ninth bit to carry into: an octet has exactly {= 2**8 =} values, 0 to 255.

**Why 32 bits?** When IPv4 was designed (RFC 791, 1981), 32 bits gave 2³² = {= 2**32 =} addresses, which looked
like plenty for a research network. It was not enough for a world of phones: IPv6 (128 bits) and NAT (chapter 11)
are the two answers.

**Why write it in decimal at all?** Because people cannot read or say 32 binary digits reliably. Four small
decimal numbers are easy to say, type and compare, and each still lines up with exactly 8 bits of the bar, which
is what makes the arithmetic in the rest of this chapter possible.
:::

::: turn
::: q from=ex-binary
:::

::: q type=number kind=to-binary
q: The 8 bits `10101000` are one octet. What is it in decimal?
answer: 168
mistake: 21 => You read the bits from the right. The leftmost bit is worth 128.
hint: Write the place values 128 64 32 16 8 4 2 1 above the bits.
hint: Add the place values that have a 1 under them: 128 + 32 + 8.
solution: 128 + 32 + 8 = **168**.
:::

::: q type=choice
q: Which of these can be an IPv4 address?
choice: 10.0.256.1
choice: 172.16.5.254
choice: 192.168.1
choice: 300.1.1.1
answer: 2
hint: How many octets must there be, and what is the largest value of one?
hint: Four octets, each from 0 to 255.
solution: Only **172.16.5.254** has four octets, each 0–255. 256 and 300 do not fit in 8 bits; 192.168.1 has only three octets.
:::
:::

::: wrong
::: trap
**Reading bits from the wrong end.** The leftmost bit is worth 128, the rightmost 1. `00000001` is 1, not 128.
:::

::: trap
**Dropping leading zeros.** `100101` and `00100101` are the same number, but on the bar every octet is exactly
8 bits wide: the zeros keep the other bits in their places.
:::
:::

::: real
On your own computer, `ipconfig` (Windows) or `ip addr` (Linux) shows your address. Write it as 32 bits. (Not shown
here: it would publish the author's address.)
:::

::: keep
- An IPv4 **IP address** is 32 bits, written in **dotted decimal** as four **octets** of 8 bits.
- An octet is 0 to 255 because 8 bits give 2⁸ = 256 values.
- To convert, use place values 128 64 32 16 8 4 2 1: a 1 where the value fits into what is left.

::: cards
Why is an octet at most 255? || 8 bits give 2⁸ = 256 values: 0 to 255.
How many bits is an IPv4 address? || 32: four octets of 8.
Place values of an octet, left to right? || 128 64 32 16 8 4 2 1.
37 in binary? || 00100101 (32 + 4 + 1).
:::
:::

## 4.2 The bar, split: N | S | H
{id=nsh teaches=prefix-length,subnet-mask,host-bits needs=ip-address,octet time=35}

::: already
Can you turn /19 into a mask and say how many addresses a /19 block holds? Then [skip to 4.3](#subnets).
:::

::: question
The school's internet provider gave it the block `192.168.10.0/24`. What does the `/24` mean, which addresses
belong to the block, and how does a router know whether `192.168.10.37` is inside it?
:::

::: breath
`/24` says: the first 24 bits of the bar are fixed and name the network; the remaining 8 bits are free, and every
pattern of them is one address in the block. The same split is also written as a **mask**: 24 ones followed by 8
zeros.
:::

::: build
Draw a line on the bar after bit 24. Left of the line (**N**): the same for every address in the block. Right of
it: free. Free bits can take every pattern, so a block with H free bits holds 2^H addresses. For `/24`, H = 32 − 24
= 8, so {= 2**8 =} addresses: `192.168.10.0` to `192.168.10.255`.

A router does not read `/24`. It reads a **mask**: a second bar with a 1 under every network bit and a 0 under every
free bit. Keep the address's bits where the mask has 1s and zero the rest: what survives is the network's name.
`192.168.10.37` with mask `255.255.255.0` keeps `192.168.10` and zeroes the 37: network `192.168.10.0`. Same as the
block: inside.

::: example id=ex-mask kind=mask title="From /p to the mask"
var: p = 19 | 8..30
ask: Write the mask for /{p} in dotted decimal, and say how many addresses a /{p} block holds.
step: The mask is {p} ones followed by {= 32 - p =} zeros. | /p means "the first p bits name the network".
step: Octet 1 holds bits 1–8: it has {= min(8, max(0, p)) =} ones → {= 256 - 2^(8 - min(8, max(0, p))) =}. | 8 ones is 255; k ones (from the left) is 256 − 2^(8 − k).
step: Octet 2 (bits 9–16): {= min(8, max(0, p - 8)) =} ones → {= 256 - 2^(8 - min(8, max(0, p - 8))) =}. | Count how many of the p ones land in this octet.
step: Octet 3 (bits 17–24): {= min(8, max(0, p - 16)) =} ones → {= 256 - 2^(8 - min(8, max(0, p - 16))) =}. | …
step: Octet 4 (bits 25–32): {= min(8, max(0, p - 24)) =} ones → {= 256 - 2^(8 - min(8, max(0, p - 24))) =}. | 0 ones gives 256 − 256 = 0.
step: Host bits H = 32 − {p} = {= 32 - p =}, so the block holds 2^{= 32 - p =} = {= 2^(32 - p) =} addresses. | Every pattern of the free bits is one address.
final: mask {= 256 - 2^(8 - min(8, max(0, p))) =}.{= 256 - 2^(8 - min(8, max(0, p - 8))) =}.{= 256 - 2^(8 - min(8, max(0, p - 16))) =}.{= 256 - 2^(8 - min(8, max(0, p - 24))) =}; {= 2^(32 - p) =} addresses.
practice: In the mask for **/{p}**, what is the **third** octet?
try: p = 17..23
start: p = 20
answer: 256 - 2^(8 - (p - 16))
mistake: 2^(8 - (p - 16)) => That is the number of values the free bits in this octet can take. The mask octet is 256 minus that.
mistake: p - 16 => That is how many ones are in the third octet, not the octet's value.
hint: How many of the {p} ones land in bits 17–24?
hint: {= p - 16 =} ones from the left of an octet is 256 − 2^(8 − {= p - 16 =}).
:::

The lines can fall inside an octet: that is where people go wrong, and where the bar helps most. For /19, the
third octet has 3 ones and 5 zeros (`11100000` = 224): the network part ends three bits into it.
:::

::: names
::: define prefix-length
term: Prefix length
plain: The number after the slash, `/24`: how many bits from the left of the bar name the network.
textbook: The prefix length is the number of leading bits of an IP address that form the network prefix, written after a slash in CIDR notation.
letters: The slash notation is called **CIDR**: Classless Inter-Domain Routing (1993), which replaced fixed "classes" of networks with any prefix length.
confused: /24 is not "24 addresses"; it is 24 *network* bits, leaving 8 host bits and 256 addresses.
:::

::: define subnet-mask
term: Subnet mask
plain: A second 32-bit bar with 1s under the network bits and 0s under the host bits, written in dotted decimal, such as `255.255.255.0`.
textbook: A subnet mask is a 32-bit value whose set bits mark the network-prefix positions of an IP address; a bitwise AND of an address and its mask yields the network address.
confused: A mask always has all its 1s on the left. `255.0.255.0` is not a valid mask.
:::

::: define host-bits
term: Host bits
plain: The bits to the right of the network part (and of any subnet bits): they number the devices inside one network.
textbook: The host bits are the low-order bits of an IP address that are not part of the network or subnet prefix; their values identify individual hosts within the subnet.
confused: H is a count of bits, not of hosts. H host bits give 2^H addresses.
:::
:::

::: watch
Change the prefix and watch the bar, the mask and the block change together (the numbers are computed exactly as
the worked example computes them):

::: widget bar
{"address": "192.168.10.37", "prefix": 24, "borrow": 0}
:::
:::

::: why
**Why a mask and not just the number 24?** Because a router must decide *for every packet*, millions of times a
second, whether an address is in a network. Keeping the bits where the mask has 1s (a bitwise AND) is one of the
fastest things a chip can do; it needs no counting. The /24 form is for people; the mask is for machines. They say
the same thing.

**Why must a mask's 1s be all on the left?** So that a network is one unbroken range of addresses. With 1s mixed
in, the addresses of one network would be scattered, and the "biggest block first" planning of 4.4 would be
impossible.

**Why 256 − 2^(8 − k)?** k ones from the left of an octet are 128 + 64 + … (k values). That sum is "all 8 ones"
(255) minus the ones that are *not* there, which are the low (8 − k) bits: 2^(8 − k) − 1. So 255 − (2^(8 − k) − 1)
= 256 − 2^(8 − k). Rebuild it whenever you forget it.
:::

::: turn
::: q from=ex-mask
:::

::: q type=number kind=mask
q: How many addresses does a **/26** block hold?
answer: 64
mistake: 26 => That is the number of network bits. Count the host bits: 32 − 26.
mistake: 62 => That is the number of usable hosts (4.3). The question asks for all addresses in the block.
hint: H = 32 − 26.
hint: Addresses = 2^H.
solution: H = 32 − 26 = 6, and 2⁶ = **64** addresses.
:::

::: q type=choice
q: Which of these is a valid subnet mask?
choice: 255.255.240.0
choice: 255.255.0.255
choice: 255.250.0.0
answer: 1
hint: Write each octet in binary: are all the 1s on the left?
hint: 240 is 11110000; 250 is 11111010.
solution: **255.255.240.0** is 20 ones then 12 zeros. 255.255.0.255 has 1s after 0s; 250 is `11111010`, not all ones on the left.
:::
:::

::: wrong
::: trap
**"/24 means 24 hosts".** It means 24 network bits: 2⁸ = 256 addresses.
:::

::: trap
**Forgetting the line can fall inside an octet.** /19, /20, /27 split an octet. Work in bits there, not in
whole octets.
:::
:::

::: keep
- **/p** (the **prefix length**) = the first p bits name the network; **H = 32 − p host bits**; the block has 2^H addresses.
- The **subnet mask** is p ones then H zeros; an octet with k ones is 256 − 2^(8 − k).
- Address AND mask = the network's name.

::: cards
What does /24 mean? || The first 24 bits name the network; 8 host bits remain; 256 addresses.
Mask for /19? || 255.255.224.0 (third octet has 3 ones: 256 − 2⁵ = 224).
Mask octet with k leading ones? || 256 − 2^(8 − k).
How does a router test "is this address in that network"? || Address AND mask; compare with the network address.
:::
:::

## 4.3 Borrowing bits: subnets
{id=subnets teaches=subnet,network-address,broadcast-address needs=prefix-length,host-bits,subnet-mask time=40}

::: already
Can you split a /24 into eight subnets and give each one's network, broadcast and host range? Then
[skip to 4.4](#vlsm).
:::

::: question
The school wants each of 8 labs in its own network, from the one block `192.168.10.0/24`, so that one lab's
traffic stays in that lab. How many devices can each lab have, and which addresses does each lab get?
:::

::: breath
Borrow bits from the host side: 3 borrowed bits (S = 3) number 2³ = 8 subnets, and the 5 bits left (H = 5) give each
subnet 2⁵ = 32 addresses, of which 30 can be devices. Each subnet starts where the previous one ends.
:::

::: build
On the bar: N = 24 is given. Draw a second line 3 bits further right. The 3 bits between the lines (**S**) say
*which lab*; the 5 bits after (**H**) say *which device in the lab*. The 8 patterns of S (000 to 111) are 8 labs,
each a block of 2⁵ = 32 addresses: the first lab is `.0`–`.31`, the next `.32`–`.63`, and so on.

Here is the real list, made by Python's `ipaddress` module (a checker independent of this book's arithmetic):

::: run ch4-subnets
:::

Why does each lab have **30** devices, not 32? Two addresses in every subnet are taken:

- all H bits **0** (`.0`, `.32`, …) is the **network address**: the name of the subnet itself, used in routing tables;
- all H bits **1** (`.31`, `.63`, …) is the **broadcast address**: "everyone in this subnet".

::: example id=ex-subnet kind=subnet title="Split a /24 by borrowing bits"
var: s = 3 | 1..6
var: k = 5 | 1..64
ask: 192.168.10.0/24 is split by borrowing {s} bits. How many subnets, how many hosts in each, and what is subnet number {k}'s range (counting from 1)?
step: N + S + H = 32, with N = 24 and S = {s}, so H = 32 − 24 − {s} = {= 8 - s =}. | Everything left after the network and subnet bits numbers hosts.
step: Subnets: 2^{s} = {= 2^s =}. | Each pattern of the S bits is one subnet.
step: Addresses per subnet (the block size): 2^{= 8 - s =} = {= 2^(8 - s) =}; hosts: {= 2^(8 - s) =} − 2 = {= 2^(8 - s) - 2 =}. | Two addresses are reserved: network (all host bits 0) and broadcast (all 1).
step: Subnet number {k} starts at ({k} − 1) × {= 2^(8 - s) =} = {= (k - 1) * 2^(8 - s) =}. | Subnets are blocks laid end to end from .0.
step: It ends one before the next starts: {= (k - 1) * 2^(8 - s) =} + {= 2^(8 - s) =} − 1 = {= k * 2^(8 - s) - 1 =}. | The last address is the broadcast.
final: {= 2^s =} subnets of {= 2^(8 - s) - 2 =} hosts; subnet {k} is 192.168.10.{= (k - 1) * 2^(8 - s) =}/{= 24 + s =}, hosts .{= (k - 1) * 2^(8 - s) + 1 =} to .{= k * 2^(8 - s) - 2 =}, broadcast .{= k * 2^(8 - s) - 1 =}. (Only meaningful while {k} ≤ {= 2^s =}.)
practice: The block 192.168.10.0/24 is split by borrowing **{s} bits**. How many **hosts** can each subnet have?
try: s = 1..6, k = 1..2
start: s = 2, k = 2
answer: 2^(8 - s) - 2
mistake: 2^(8 - s) => That counts every address. Two in each subnet are reserved (network and broadcast).
mistake: 2^s => That is the number of subnets, made by the {s} borrowed bits. Hosts come from the bits that are left.
mistake: 2^s - 2 => You used the borrowed bits. Hosts are numbered by the {= 8 - s =} bits left after borrowing.
hint: N + S + H = 32. With N = 24 and S = {s}, what is H?
hint: Hosts per subnet = 2^H − 2.
:::
:::

::: names
::: define subnet
term: Subnet
plain: A smaller network carved out of a bigger block by borrowing some of its host bits; every device in it shares the same network and subnet bits.
textbook: A subnet (subnetwork) is a logically distinct portion of an IP network, defined by extending the network prefix with bits borrowed from the host portion.
confused: "Subnet" (the network) and "subnet mask" (the bar that marks its prefix) are different things.
:::

::: define network-address
term: Network address
plain: The first address of a subnet, with all host bits 0. It names the subnet and is not given to a device.
textbook: The network address is the address in which all host bits are zero; it identifies the subnet itself and is used in routing tables.
confused: It is a real address of the block, so it counts in 2^H, but it is not usable by a host.
:::

::: define broadcast-address
term: Broadcast address
plain: The last address of a subnet, with all host bits 1. A packet sent to it goes to every device in the subnet.
textbook: The directed broadcast address of a subnet is the address in which all host bits are one; packets addressed to it are delivered to all hosts on that subnet.
confused: Not the same as 255.255.255.255, the "limited broadcast" that never leaves the local network.
:::
:::

::: watch
In the bar widget, set the prefix to 24 and borrow 3: the yellow S zone appears, and the ranges match the real list
above.

::: widget bar
{"address": "192.168.10.37", "prefix": 24, "borrow": 3}
:::
:::

::: why
**Why −2, not −1 or −3?** Exactly two patterns of the host bits are special: all 0 and all 1. All 0 had to name the
network, so that "192.168.10.32" in a routing table means the whole lab. All 1 had to mean "everyone", so that one
packet can reach a whole lab. No other pattern is special, so every subnet loses exactly 2. (A /31, with only 2
addresses, is the one exception: since 2007 it may be used for a link between two routers, with no network or
broadcast address, by RFC 3021.)

**Why borrow from the host side, not the network side?** The N bits are not yours: they were given to the school
and the rest of the internet routes to it by them. Only the host side is yours to cut up.

**Why does subnet k start at (k − 1) × block?** The subnet bits sit just left of the host bits, so adding 1 to the
subnet number adds one whole block of host addresses. Block-size steps are the only places subnets can start.
:::

::: turn
::: q from=ex-subnet
:::

::: q type=number kind=subnet
q: 192.168.10.0/24 is split into /27 subnets. What is the **broadcast address's last octet** of the subnet that contains 192.168.10.77?
answer: 95
mistake: 96 => 96 is where the next subnet starts. The broadcast is one before it.
mistake: 77 => That is the device's own address. Find the block it falls in.
hint: /27 blocks are 32 addresses: .0, .32, .64, .96, …
hint: 77 lies in the block that starts at 64. Where does that block end?
solution: /27 → blocks of 32. 77 is in the block 64–95, so the broadcast is **192.168.10.95**.
:::

::: q type=explain
q: Why does every subnet lose exactly two addresses for hosts?
keys: network address (all host bits 0) => (network|first).{0,40}(address|name|zero|0)|all (host )?bits (are )?0|all zero | broadcast address (all host bits 1) => broadcast|(all|every)(one)?.{0,15}(device|host)|all (host )?bits (are )?1|all ones | exactly two patterns => (two|2).{0,30}(special|reserved|pattern|address)|only (these )?two
hint: Which two patterns of the host bits are special?
hint: One names the subnet; one means "everyone in it".
solution: Of all the patterns of the host bits, exactly two are reserved: all 0s is the network address, which names the subnet, and all 1s is the broadcast address, which reaches every device in it. Every other pattern can be a host, so hosts = 2^H − 2.
:::
:::

::: change
**Borrow one more bit.** From S = 3 to S = 4: subnets double (8 → 16), and each subnet's addresses halve
(32 → 16), so hosts drop from 30 to 14. Every borrowed bit is a trade: twice the subnets, half the hosts. Try it
in the widget, or slide S here and watch the hosts fall:

::: explore id=trade title="Each borrowed bit: twice the subnets, half the hosts"
in: S = 3 [0..6 step 1] "borrowed bits S"
let: H = 8 - S
out: subnets = 2^S "subnets"; hosts = 2^H - 2 "hosts per subnet"
plot: line seq(0,6,1) 2^(8-seq(0,6,1))-2 label="hosts per subnet"
plot: vline S label="S = {S}"
axis: xlabel="borrowed bits S" ylabel="hosts per subnet" zero=yes
check: hosts
:::
:::

::: wrong
::: trap
**Giving a device the network or broadcast address.** It may seem to work for a while, then fails in ways that
are hard to trace (broadcasts reaching it, routes pointing at it). Hosts are .1 to .(block − 2) of each block.
:::

::: trap
**2^S − 2 for subnets.** Very old textbooks subtracted 2 from the number of subnets too ("subnet zero"). Modern
networks (and exams that follow current practice) use all 2^S subnets. Check which rule your exam expects.
:::
:::

::: real
Python's `ipaddress` module (used above) is the quickest way to check your own subnetting: change `prefixlen_diff`
in `subnets.py` and compare with your hand answers. On a real router the same split is typed as interface
addresses with masks (chapter 5).
:::

::: hood Where the reserved addresses came from
Early IP networks used the all-zeros host part to mean "this network" and the all-ones host part as broadcast;
some old equipment even used all-zeros as broadcast. Keeping both reserved avoided ambiguity between vendors.
Modern practice keeps them for compatibility, with the /31 exception for point-to-point links (RFC 3021) and /32
for "exactly this one address" in routing tables.
:::

::: keep
- Borrow **S** bits from the host side: 2^S **subnets**, each of 2^H addresses and 2^H − 2 hosts.
- Subnet k starts at (k − 1) × 2^H. All host bits 0 = **network address**; all 1 = **broadcast address**.
- Every borrowed bit: twice the subnets, half the addresses each.

::: cards
Hosts in a subnet with H host bits? || 2^H − 2 (network and broadcast are reserved).
192.168.10.0/24 with 3 borrowed bits gives? || 8 subnets of /27, 32 addresses, 30 hosts each.
Network address of a subnet? || The first address: all host bits 0. It names the subnet.
Broadcast address? || The last address: all host bits 1. It reaches every host in the subnet.
Which subnet holds 192.168.10.77 in /27s? || 192.168.10.64/27 (64–95).
:::
:::

## 4.4 Blocks of different sizes
{id=vlsm teaches=vlsm,block-size,alignment needs=subnet,network-address,broadcast-address time=45}

::: already
Can you share 198.16.0.0 among buildings needing 8000, 4000, 4000 and 2000 addresses, and say why the biggest goes
first? Then [skip to the lab](#lab).
:::

::: question
The school's buildings are not the same size: the lab block (D) needs **8000** addresses, the library (A) and the
office (C) **4000** each, the staff block (B) **2000**. Equal subnets would waste huge numbers of addresses or
not fit. Share the block starting at `198.16.0.0` among them, with no overlap and nothing wasted between.
:::

::: breath
Give each building the smallest block of 2^H addresses that holds its devices plus 2, and place the **biggest
first**: a block must start at a multiple of its own size, and big blocks placed first leave gaps that small blocks
fill exactly.
:::

::: build
This is the reference example of the whole subject, done by the bar, one building at a time. 8000 needs 13 host
bits, because 2¹³ = {= 2**13 =} is the first power of two that holds 8000 + 2. The last octet holds 8 of those
bits; the other 5 spill into the third octet, and 5 bits make 2⁵ = 32 values there. So D is `198.16.0.0` to
`198.16.31.255`. A needs 12 bits: 4 spill, 16 values: `198.16.32.0` to `198.16.47.255`. The "+15" a student writes
for the third octet is just 4 bits all set to 1: 2⁴ − 1. It fails if a block does not start at a multiple of its
size, which is why we go biggest first.

The real check:

::: run ch4-vlsm
:::

::: example id=ex-vlsm kind=vlsm title="One building's block"
var: h = 8000 | 300..16000
var: t = 0 | 0..224
ask: A building needs {h} addresses. Its block is to start at 198.16.{t}.0. Find the host bits, the prefix, the block's range, and check that it may start there.
step: Find the smallest H with 2^H ≥ {h} + 2: H = {= ceil(log2(h + 2)) =}, since 2^{= ceil(log2(h + 2)) =} = {= 2^ceil(log2(h + 2)) =}. | Hosts plus the 2 reserved addresses must fit.
step: Prefix = 32 − H = /{= 32 - ceil(log2(h + 2)) =}. | N + H = 32 (no separate S here: each building's block is its own network).
step: The last octet holds 8 host bits; the other {= ceil(log2(h + 2)) - 8 =} spill into the third octet: 2^{= ceil(log2(h + 2)) - 8 =} = {= 2^(ceil(log2(h + 2)) - 8) =} values there. | Each octet holds 8 bits of the bar.
step: Alignment: a block of {= 2^(ceil(log2(h + 2)) - 8) =} third-octet values must start at a multiple of {= 2^(ceil(log2(h + 2)) - 8) =}. {t} ÷ {= 2^(ceil(log2(h + 2)) - 8) =} leaves {= t % 2^(ceil(log2(h + 2)) - 8) =} (0 means it may start here). | All host bits must be 0 at the start (that is the network address).
step: Range: 198.16.{t}.0 to 198.16.{= t + 2^(ceil(log2(h + 2)) - 8) - 1 =}.255. | The third octet runs through {= 2^(ceil(log2(h + 2)) - 8) =} values: the "+{= 2^(ceil(log2(h + 2)) - 8) - 1 =}" is {= ceil(log2(h + 2)) - 8 =} bits all set to 1.
final: H = {= ceil(log2(h + 2)) =}, /{= 32 - ceil(log2(h + 2)) =}, 198.16.{t}.0 – 198.16.{= t + 2^(ceil(log2(h + 2)) - 8) - 1 =}.255 (valid only if the remainder above is 0).
practice: A building needs **{h}** addresses for its devices. How many **host bits** must its block have?
try: h = 300..16000
start: h = 2000
answer: ceil(log2(h + 2))
mistake: ceil(log2(h)) => You forgot the 2 reserved addresses: the block must hold {h} + 2.
mistake: floor(log2(h + 2)) => 2 to that power is smaller than {h} + 2: round up, not down.
hint: Find the first power of two that is at least {h} + 2.
hint: Double from 2⁸ = 256 until you reach {= h + 2 =} or more, counting the exponent.
:::

**Why biggest first, in one picture of the third octet:** D takes 0–31, A 32–47, C 48–63, B 64–71. Each start is a
multiple of its block (0 of 32, 32 of 16, 48 of 16, 64 of 8). Now try smallest first: B takes 0–7; D would start at
8, but 8 is not a multiple of 32. The real checker refuses it:

::: run ch4-misaligned
:::

"Host bits set": the start address does not have all host bits 0, so it cannot be a network address.
:::

::: names
::: define vlsm
term: VLSM
plain: Using different prefix lengths (different block sizes) inside one address block, each sized to what it holds.
textbook: Variable Length Subnet Masking (VLSM) is the allocation of subnets with different prefix lengths within a single address block, so that each subnet's size matches its host requirement.
letters: **V**ariable **L**ength **S**ubnet **M**asking.
confused: Plain subnetting (4.3) makes all subnets the same size; VLSM does not.
:::

::: define block-size
term: Block size
plain: How many addresses one subnet spans: 2^H. In the octet where the line falls, it is how far the next subnet's number jumps.
textbook: The block size of a subnet is the number of addresses it contains, 2^(32 − prefix length).
confused: Block size counts every address; usable hosts are block size − 2.
:::

::: define alignment
term: Alignment
plain: A block may only start at an address that is a multiple of its own size, so that all its host bits are 0 there.
textbook: A subnet is aligned when its network address is an integer multiple of its block size, equivalently when all host bits of its first address are zero.
confused: An unaligned range of the right length is not a subnet at all: no single prefix and mask can describe it.
:::
:::

::: watch
::: frames
**Third octet, 0 to 71, before anyone is placed.** D (32 values) must start at a multiple of 32; A, C (16) at a
multiple of 16; B (8) at a multiple of 8.
---
**D first:** 0–31. The next free value is 32.
---
**A:** 32 is a multiple of 16: 32–47. Next free: 48.
---
**C:** 48 is a multiple of 16: 48–63. Next free: 64.
---
**B:** 64 is a multiple of 8: 64–71. No gaps anywhere: every start was a multiple of its size, because each block
before it was at least as big.
---
**Smallest first, for comparison:** B 0–7. D must start at a multiple of 32: the next is 32, so 8–31 is wasted
(24 values × 256 addresses). Biggest first never wastes, because a big block's end is always a multiple of every
smaller block size.
:::
:::

::: why
**Why must a block start at a multiple of its size?** Because its first address is its network address, whose host
bits are all 0. A block of 2^H addresses has H host bits, and an address with its low H bits all 0 is exactly a
multiple of 2^H. So "aligned" and "network address" are the same condition, seen in decimal and in bits.

**Why does biggest first never leave a gap?** Every block size is a power of two. After placing blocks in order of
size, the next free address is a sum of bigger-or-equal powers of two, which is always a multiple of the next,
smaller size. Smallest first breaks that: 8 is not a multiple of 32.

**Why +2 before rounding up?** The block must hold the devices *and* its network and broadcast addresses: a
building of exactly 8190 devices fits 13 bits (8192), but 8191 needs 14.
:::

::: fast
**Spill bits.** For a block of H host bits with H > 8, the third octet steps by 2^(H − 8), and the range there is
start to start + 2^(H − 8) − 1 (the "+15" for H = 12 is 4 bits all 1: 2⁴ − 1). **Why it works:** the last octet
always runs 0–255, so only the spilled bits move the third octet. **When it fails:** if the start is not a multiple
of 2^(H − 8), the range is not a valid block; check alignment first, and place biggest first so it always holds.
Check against the main method on the same numbers: D, H = 13, spill 5, +31 → 0–31. Same answer.
:::

::: turn
::: q from=ex-vlsm
:::

::: q type=number kind=vlsm
q: After D (198.16.0.0/19) and A (198.16.32.0/20) are placed, the office C needs 4000 addresses. What is the **third octet of the last address** of C's block?
answer: 63
mistake: 48 => That is where C starts. Where does a block of 16 third-octet values starting at 48 end?
mistake: 64 => 64 is where the next block starts. C ends one before.
hint: C needs 12 host bits, like A: 4 spill into the third octet, 16 values.
hint: C starts right after A, at 48; add 16 − 1.
solution: 4000 + 2 needs 12 bits (4096); 4 spill → 16 values. C starts at 48, so it ends at 48 + 15 = **63** (198.16.63.255).
:::

::: q type=choice kind=vlsm
q: A plan places B (a /21, 8 third-octet values) at 198.16.0.0 and then wants D (a /19, 32 values) to start at 198.16.8.0. What is wrong?
choice: Nothing: the ranges do not overlap
choice: 198.16.8.0 is not a multiple of D's block size, so D cannot start there
choice: D is too small for 8000 addresses
answer: 2
hint: What must be true of a block's start?
hint: Is 8 a multiple of 32?
solution: A /19 block's third octet must start at a multiple of 32; **8 is not**, so 198.16.8.0 has host bits set and is not a network address. Place D first.
:::
:::

::: change
**Swap the order.** In the frames above, the smallest-first plan wasted 24 × 256 = {= 24 * 256 =} addresses before D
could start. Same buildings, same block, different order: that is the whole argument for biggest first.
:::

::: wrong
::: trap
**Forgetting +2.** 2000 devices needs 11 bits (2048 ≥ 2002), fine; but 2047 devices needs 12, not 11.
:::

::: trap
**Starting a block anywhere that "looks free".** A free range is only usable if its start is aligned. The checker's
"has host bits set" is this mistake.
:::
:::

::: real
Change the numbers in `vlsm.py` to your own school's buildings and let Python check your plan. Network
administrators do exactly this with an IP address management (IPAM) tool; the arithmetic underneath is this
section.
:::

::: hood Aggregation: why aligned blocks matter outside your school
Because D, A, C and B together fill 198.16.0.0 to 198.16.71.255 without gaps, the outside world could reach all of
them through routes like 198.16.0.0/18 plus 198.16.64.0/21 instead of four separate routes. Aligned, power-of-two
blocks can be **summarised** into fewer routes: the reason the internet's routing tables stay manageable, and the
reason CIDR (1993) mattered.
:::

::: keep
- Size each block as the smallest 2^H ≥ devices + 2; prefix = 32 − H (**VLSM**: different sizes in one block).
- **Block size** 2^H; a block must start at a multiple of it (**alignment**: host bits all 0).
- Place the biggest blocks first: then every start is aligned and nothing is wasted.

::: cards
Host bits for 8000 devices? || 13 (2¹³ = 8192 ≥ 8002); prefix /19.
Why biggest first in VLSM? || Each block must start at a multiple of its size; big blocks first keep every next start aligned, with no gaps.
What does "has host bits set" mean? || The start address is not aligned to the block size, so it is not a network address.
Where does the "+15" in the third octet come from? || 4 spilled host bits all 1: 2⁴ − 1.
198.16.0.0 for D 8000, A 4000, C 4000, B 2000? || D .0.0/19, A .32.0/20, C .48.0/20, B .64.0/21.
:::
:::

## Lab: plan it, then prove it
{id=lab kind=end}

::: lab Your school's plan, checked by a program
**Goal.** Make an addressing plan by hand, then have a program check it.

**Safety.** Nothing here touches a real network: it is arithmetic and a Python script.

1. **Plan by hand.** Your block is 10.20.0.0/16. Buildings need 12000, 3000, 3000, 900 and 200 addresses. Write
   each building's H, prefix and range, biggest first.
2. **Break it.** Put the 900 block first and try to place the 12000 block right after it. Predict the checker's
   message.
3. **Prove it.** Edit `need` and `start` in `vlsm.py` and run it; compare line by line with your plan.
4. **Script that confirms:** your plan is correct when `vlsm.py` prints the same ranges as you wrote, and
   `misaligned.py` (with your bad start) prints "has host bits set".
:::

## The whole picture
{id=whole kind=end}

::: whole
Every device on the school network needs an address, and the addresses of one building must form one range that
routers can recognise. An **IP address** in IPv4 is a single 32-bit number, written for people in **dotted
decimal** as four **octets**, each of eight bits and therefore between 0 and 255.

The 32 bits are read as one bar. A **prefix length** such as /24 states how many leading bits name the network;
the same boundary is expressed for routers as a **subnet mask**, a 32-bit value with ones under the network bits,
and an address combined with its mask by a bitwise AND gives its network. The remaining **host bits**, H of them,
number the devices, so a block holds 2^H addresses.

A block can be divided further by borrowing S bits from the host side. Each pattern of the borrowed bits identifies
a **subnet**, giving 2^S subnets, and each subnet spans 2^H addresses. In every subnet the address whose host bits
are all zero is the **network address**, which names the subnet, and the one whose host bits are all one is the
**broadcast address**, which reaches every host, so a subnet holds 2^H − 2 hosts.

Buildings of different sizes need **VLSM**, variable-length subnet masking, in which each subnet's **block size**
is the smallest power of two that holds its hosts plus the two reserved addresses. A block must satisfy
**alignment**: it may start only at a multiple of its own size, the decimal form of the rule that a network
address has all host bits zero. Allocating the largest blocks first keeps every start aligned and leaves no gaps.

The result is the school's plan from one block: 198.16.0.0/19 for the lab block, /20 blocks for the library and
the office, and a /21 for the staff, each read straight off the bar as N | S | H.
:::

## Reference
{id=reference kind=end}

::: reference Chapter 4, for looking up
| Quantity | Formula | Example |
|---|---|---|
| Host bits | H = 32 − prefix (− S when subnetting a given block) | /27 → H = 5 |
| Addresses in a block | 2^H | /27 → 32 |
| Usable hosts | 2^H − 2 | /27 → 30 |
| Subnets from S borrowed bits | 2^S | S = 3 → 8 |
| Mask octet with k leading ones | 256 − 2^(8 − k) | k = 3 → 224 |
| Host bits needed for n devices | smallest H with 2^H ≥ n + 2 | 8000 → 13 |
| Third-octet step when H > 8 | 2^(H − 8) | H = 12 → 16 |

**Masks:** /8 255.0.0.0 · /16 255.255.0.0 · /19 255.255.224.0 · /20 255.255.240.0 · /21 255.255.248.0 ·
/24 255.255.255.0 · /26 255.255.255.192 · /27 255.255.255.224 · /30 255.255.255.252.

**Checker:** Python `ipaddress`: `ip_network("a.b.c.d/p")`, `.subnets(prefixlen_diff=s)`, `.hosts()`,
`.broadcast_address`; "has host bits set" = unaligned start.
:::

## Practice paper
{id=paper kind=end}

::: paper Chapter 4 · 25 marks · 40 minutes
**Q1. (4 marks)** Write 172.16.200.9 as 32 bits, and state its octets' place values.

::: fold Model answer and marking
`10101100.00010000.11001000.00001001` (3: one mark per two correct octets, rounded down; 172 = 128+32+8+4,
16, 200 = 128+64+8, 9 = 8+1). Place values 128 64 32 16 8 4 2 1 (1).
:::

**Q2. (6 marks)** Split 192.168.50.0/24 into subnets of at least 25 hosts each, as many as possible. Give the
prefix, the number of subnets, and the third subnet's network, first host, last host and broadcast.

::: fold Model answer and marking
25 + 2 = 27 ≤ 32 → H = 5, S = 3 (1); /27, 8 subnets of 30 hosts (2). Third subnet: network .64, first .65, last
.94, broadcast .95 (3: one each for network, host range, broadcast).
:::

**Q3. (8 marks)** Share 10.0.0.0 among W 1000, X 500, Y 250 and Z 60 hosts using VLSM. Give each block, and
explain why the order you used matters.

::: fold Model answer and marking
W: 1002 → H = 10, /22, 10.0.0.0–10.0.3.255 (2). X: 502 → H = 9, /23, 10.0.4.0–10.0.5.255 (1.5). Y: 252 → H = 8, /24,
10.0.6.0–10.0.6.255 (1.5). Z: 62 → H = 6, /26, 10.0.7.0–10.0.7.63 (1). Biggest first keeps every start a multiple
of the block size (aligned, host bits 0), with no gaps (2).
:::

**Q4. (4 marks)** Explain why a subnet with H host bits has 2^H − 2 usable host addresses.

::: fold Model answer and marking
2^H patterns of the host bits (1); all-zeros is the network address, naming the subnet (1); all-ones is the
broadcast address (1); the rest are hosts: 2^H − 2 (1).
:::

**Q5. (3 marks)** Is 255.255.255.0 a valid mask for 192.168.10.37? What is the network address, and why?

::: fold Model answer and marking
Yes (24 ones then 8 zeros) (1). Network 192.168.10.0 (1): AND with the mask keeps the first 24 bits and zeros the
host bits (1).
:::
:::

## Cheat sheet
{id=cheat kind=end}

::: cheat Chapter 4 on one page
**The bar:** 32 bits = N | S | H, N + S + H = 32. Octet = 8 bits, 0–255, places 128 64 32 16 8 4 2 1.

**Counts:** addresses 2^H · hosts 2^H − 2 · subnets 2^S · host bits for n devices: smallest H with 2^H ≥ n + 2.

**Masks:** p ones then zeros; octet with k ones = 256 − 2^(8 − k). Address AND mask = network.

**Ranges:** subnet k (from 1) starts at (k − 1) × 2^H; network = all host bits 0; broadcast = all 1; hosts between.

**VLSM:** size each block, **biggest first**; a block starts at a multiple of its size (else "host bits set").
H > 8 → third octet steps 2^(H − 8); range start…start + 2^(H − 8) − 1.

**Reference plan:** 198.16.0.0 → D 8000 /19 (.0–.31) · A 4000 /20 (.32–.47) · C 4000 /20 (.48–.63) · B 2000 /21 (.64–.71).
:::
