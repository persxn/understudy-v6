"""Dark mode on the Catppuccin Mocha palette (https://catppuccin.com/palette, MIT). Light mode is unchanged.
Writes runtime/us-dark.css, applied both for data-theme="dark" and for the system dark preference."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
M = dict(base="#1e1e2e", mantle="#181825", crust="#11111b", surface0="#313244", surface1="#45475a", surface2="#585b70",
         overlay0="#6c7086", overlay1="#7f849c", overlay2="#9399b2", subtext0="#a6adc8", subtext1="#bac2de", text="#cdd6f4",
         rosewater="#f5e0dc", flamingo="#f2cdcd", pink="#f5c2e7", mauve="#cba6f7", red="#f38ba8", maroon="#eba0ac",
         peach="#fab387", yellow="#f9e2af", green="#a6e3a1", teal="#94e2d5", sky="#89dceb", sapphire="#74c7ec",
         blue="#89b4fa", lavender="#b4befe")

VARS = f"""
  --bg: {M['base']}; --card: {M['mantle']}; --soft: {M['surface0']}; --ink: {M['text']}; --muted: {M['subtext0']};
  --line: {M['lavender']}; --shadow: {M['crust']}; --hi: {M['surface1']}; --new: color-mix(in srgb, {M['green']} 22%, {M['mantle']});
  --ok: {M['green']}; --bad: {M['red']};
  --c-question: {M['yellow']}; --c-breath: {M['green']}; --c-build: {M['blue']}; --c-names: {M['peach']}; --c-watch: {M['mauve']};
  --c-why: {M['red']}; --c-worked: {M['teal']}; --c-fast: {M['yellow']}; --c-turn: {M['peach']}; --c-change: {M['pink']};
  --c-wrong: {M['maroon']}; --c-real: {M['green']}; --c-hood: {M['overlay2']}; --c-keep: {M['sapphire']}; --c-def: {M['yellow']};
  --term-bg: {M['crust']}; --term-ink: {M['text']}; --term-dim: {M['overlay1']};
  color-scheme: dark;"""

RULES = f"""
body {{ background: {M['base']}; }}
.top {{ background: {M['mantle']}; border-bottom-color: {M['lavender']}; }}
.logo {{ background: {M['yellow']}; color: {M['crust']}; }}
.tag, .mc-n, .btn:not(.ghost), .seg button[aria-selected="true"] {{ color: {M['crust']}; }}
.btn {{ background: {M['yellow']}; }}
.btn.ghost, .seg button, .zoomers button, .wrap-btn {{ background: {M['surface0']}; color: {M['text']}; }}
.seg button[aria-selected="true"] {{ background: {M['mauve']}; }}
a {{ color: {M['text']}; }} a.t {{ text-decoration-color: {M['sapphire']}; }}
h1, h2 {{ color: {M['text']}; }} .kicker {{ color: {M['mauve']}; }}
code {{ background: {M['surface0']}; border-color: {M['surface2']}; color: {M['rosewater']}; }}
.k-k {{ color: {M['mauve']}; }} .k-s {{ color: {M['green']}; }} .k-c {{ color: {M['overlay1']}; }} .k-n {{ color: {M['peach']}; }}
.k-a {{ color: {M['yellow']}; }} .k-t {{ color: {M['blue']}; }}
.code pre {{ background: {M['mantle']}; }} .code-title {{ background: {M['surface0']}; }}
.term figcaption {{ background: {M['surface0']}; color: {M['text']}; border-bottom-color: {M['crust']}; }}
.term .prompt {{ color: {M['green']}; }} .term .cmd {{ color: {M['yellow']}; }}
.part-question {{ background: color-mix(in srgb, {M['yellow']} 10%, {M['mantle']}); }}
.part-breath {{ background: color-mix(in srgb, {M['green']} 10%, {M['mantle']}); }}
.part-worked {{ border-left-color: {M['teal']}; }} .part-trap {{ border-left-color: {M['maroon']}; }}
.steps li::before {{ background: {M['teal']}; color: {M['crust']}; }}
.ux, .uv {{ color: {M['text']}; }}
.example .ux, .example .uv, .q.gen .ux, .q.gen .uv {{ background: color-mix(in srgb, {M['yellow']} 22%, transparent); }}
.q-fb.ok .verdict {{ color: {M['green']}; }} .q-fb.bad .verdict {{ color: {M['red']}; }}
.qnum {{ background: {M['surface0']}; color: {M['lavender']}; }}
.sheet {{ background: color-mix(in srgb, {M['crust']} 70%, transparent); }}
.progress {{ background: {M['peach']}; }}
.toc-fab {{ background: {M['yellow']}; color: {M['crust']}; }}
/* map */
.map-bar {{ background: {M['surface0']}; }}
.map-graph {{ background-color: {M['base']}; background-image: radial-gradient(color-mix(in srgb, {M['overlay0']} 55%, transparent) 1px, transparent 1.2px); }}
.map-card, .map-head {{ background: {M['mantle']}; }}
.map-edges .edge {{ stroke: {M['overlay0']}; }} .map-edges .ah {{ fill: {M['overlay1']}; }}
.map-edges .edge.need {{ stroke: {M['red']}; }} .map-edges .ah.need {{ fill: {M['red']}; }}
.map-edges .edge.unl {{ stroke: {M['blue']}; }} .map-edges .ah.unl {{ fill: {M['blue']}; }}
.map-edges .edge.rt {{ stroke: {M['peach']}; }} .map-edges .ah.rt {{ fill: {M['peach']}; }}
.map-card.is-sel, .ml-row.is-sel {{ background: {M['yellow']}; color: {M['crust']}; }} .map-card.is-sel .mc-m {{ color: {M['surface1']}; }}
.map-card.is-need, .ml-row.is-need {{ outline-color: {M['red']}; }} .map-card.is-unl, .ml-row.is-unl {{ outline-color: {M['blue']}; }}
.map-card.is-route, .ml-row.is-route {{ outline-color: {M['peach']}; }}
.map-card.st-learning, .ml-row.st-learning {{ border-left-color: {M['yellow']}; }} .map-card.st-solid, .ml-row.st-solid {{ border-left-color: {M['green']}; }}
.map-card.st-due, .ml-row.st-due {{ border-left-color: {M['peach']}; }}
.map-card.is-ready {{ box-shadow: 3px 3px 0 {M['crust']}, 0 0 0 4px color-mix(in srgb, {M['yellow']} 35%, transparent); }}
.md-k.need {{ color: {M['red']}; border-color: {M['red']}; }} .md-k.unl {{ color: {M['blue']}; border-color: {M['blue']}; }}
.mc-q i {{ border-color: {M['subtext0']}; }} .mc-q i.on {{ background: {M['green']}; border-color: {M['green']}; }}
.ml-head {{ background: {M['surface0']}; }}
/* sequence diagrams and widgets */
.seq .lane-box {{ stroke: {M['lavender']}; }} .seq .lifeline, .seq .msg line {{ stroke: {M['overlay1']}; }}
.seq .dot {{ fill: {M['peach']}; stroke: {M['crust']}; }} .seq .note rect {{ fill: {M['yellow']}; stroke: {M['crust']}; }}
.seq-cap {{ background: {M['surface0']}; }}
.bar32 span {{ border-color: {M['crust']}; }} .zN {{ background: {M['blue']}; }} .zS {{ background: {M['yellow']}; }} .zH {{ background: {M['teal']}; }}
"""


def scoped(prefix):
    out = []
    for line in RULES.strip().split("\n"):
        if line.startswith("/*") or not line.strip():
            out.append(line); continue
        sel, _, body = line.partition("{")
        parts = []
        for chunk in [c for c in sel.split("}") if c.strip()]:
            pass
        # a line may hold several rules: split on '} ' boundaries
        rules = [r.strip() for r in line.split("}") if r.strip()]
        for r in rules:
            s2, _, b2 = r.partition("{")
            sels = ", ".join(f"{prefix} {x.strip()}" for x in s2.split(","))
            out.append(f"{sels} {{{b2}}}")
    return "\n".join(out)


css = ("/* Dark mode: Catppuccin Mocha (https://catppuccin.com, MIT). Generated by books/spring-boot/fixes/catppuccin.py */\n"
       f":root[data-theme=\"dark\"] {{{VARS}\n}}\n"
       f"@media (prefers-color-scheme: dark) {{ :root:not([data-theme=\"light\"]) {{{VARS}\n}} }}\n"
       + scoped(':root[data-theme="dark"]') + "\n"
       + "@media (prefers-color-scheme: dark) {\n" + scoped(':root:not([data-theme="light"])') + "\n}\n"
       + "@media print { :root, :root[data-theme=\"dark\"] { color-scheme: light; } }\n")
(ROOT / "runtime" / "us-dark.css").write_text(css, encoding="utf-8", newline="\n")
print("us-dark.css:", len(css), "bytes")

b = ROOT / "understudy" / "build.py"
s = b.read_text(encoding="utf-8")
for old, new in [('<link rel="stylesheet" href="{rel}../assets/us-v2.css">', '<link rel="stylesheet" href="{rel}../assets/us-v2.css"><link rel="stylesheet" href="{rel}../assets/us-dark.css">'),
                 ('<link rel="stylesheet" href="assets/us-v2.css">', '<link rel="stylesheet" href="assets/us-v2.css"><link rel="stylesheet" href="assets/us-dark.css">')]:
    if "us-dark.css" not in s or s.count(old) == 1:
        if s.count(old) == 1 and new not in s:
            s = s.replace(old, new)
b.write_text(s, encoding="utf-8", newline="\n")
print("build.py: dark stylesheet linked", s.count("us-dark.css"))
