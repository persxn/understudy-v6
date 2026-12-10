"""understudy.figure - turn a short text spec into one inline SVG string.

    from understudy.figure import render, check, describe, FigureError
    svg = render(spec)       # one <svg> element, role="img", aria-label from describe()
    problems = check(svg)    # [] when the figure is fine
    alt = describe(spec)     # the plain-language reading used as the aria-label

Kinds: flow, tree, layers, sequence, memory, graph (see docs/FIGURE-SPEC.md). Python standard library only;
the same spec always gives the same bytes.

Ported from the old figure script (MIT, same owner). Dropped: every external exporter and PNG output, the
command line, and Graphviz (graph figures use the built-in layout). Changed: colours come from the page
(classes ink, stroke, paper, soft) plus a fixed palette (f1..f7) that gets hatching when printed; the viewBox
is at most 420 wide so the text stays readable on a 320 px phone.
"""
import difflib
import hashlib
import math
import re
import xml.etree.ElementTree as ET

# ---------------------------------------------------------------- limits and style

MAX_WIDTH = 420         # viewBox width limit; 15 px text then shows at 10.7+ px on a 320 px phone
PHONE_PX = 320          # narrowest content width of the site
PHONE_MIN_PX = 11       # smallest text size on that phone, in px
FONT_MIN = 13           # smallest font-size in viewBox units
MAX_BOXES = 30
MAX_LABEL_LINES = 6
MAX_CELLS = 60
T, SM, TT = 15, 14.5, 17        # body, small, title font sizes (SM is the least that passes the phone rule at 420)
LINE_H, PESS, MONO_EM, BIG = 1.3, 1.15, 0.6, 1.3
SANS = "system-ui,-apple-system,'Segoe UI',Roboto,'Helvetica Neue',Arial,sans-serif"
MONO = "ui-monospace,'SF Mono',Menlo,Consolas,'DejaVu Sans Mono',monospace"
PALETTE = ('#ffbe0b', '#74c0fc', '#63e6be', '#ffd8a8', '#b197fc', '#ff8787', '#8ce99a')
COLOR_WORDS = ('amber', 'blue', 'teal', 'peach', 'violet', 'coral', 'green')
COLOR_NAMES = dict({w: k + 1 for k, w in enumerate(COLOR_WORDS)}, yellow=1, red=6)
DARK = '#141414'        # text on a palette fill
MARGIN, BORDER, BORDER_HOT, BORDER_NOTE = 16, 2.5, 4, 1.5
LINE, LINE_HEAVY, HEAD, DOT = 2, 3.5, 10, 4.5
PAD_X, PAD_Y, BOX_MIN_W, BOX_MIN_H = 12, 12, 80, 48
NODE_GAP, RANK_GAP, TRACK_GAP = 24, 48, 12
CELL_H, CELL_MIN_W, CELL_MAX_TEXT, DOTZONE = 48, 56, 160, 28
VAR_GAP, ROW_GAP, FRAME_PAD = 24, 40, 12
DASH, LIFE_DASH = '7 5', '4 5'
WRAPS = (160, 136, 112, 96, 80)         # label wrap widths tried, widest first, until the figure fits
KINDS = ('flow', 'layers', 'tree', 'sequence', 'memory', 'graph')

# Advance widths (1/100 em) of ASCII 32..126: the widest of Inter SemiBold/Bold and Arial Bold. Times PESS this
# also covers DejaVu Sans Bold, so labels measured here fit whatever font the page falls back to.
_W = [int(v) for v in (
    '28 34 55 65 65 102 72 34 38 38 56 68 33 47 33 39 67 56 63 65 68 64 65 58 65 65 33 34 68 '
    '68 68 61 102 75 72 74 72 67 61 78 75 28 58 72 61 93 76 78 67 78 72 67 67 74 75 104 74 '
    '73 66 38 39 38 58 56 37 58 63 59 63 60 40 63 62 28 28 58 28 91 62 61 63 63 41 56 37 62 '
    '60 85 58 60 57 47 37 47 68').split()]


class FigureError(ValueError):
    """A bad spec: one sentence ending in the fix. `line` is the spec line it belongs to (or None)."""

    def __init__(self, message, line=None):
        super().__init__('line %d: %s' % (line, message) if line else message)
        self.msg, self.line = message, line


def run_w(s, px, style=''):
    """Width of one run. Styles: '' sans, 'm' monospace, 'b' big (the item-set dot), 'd' italic look-ahead."""
    px *= PESS
    if style == 'm':
        return len(s) * MONO_EM * px
    if style == 'b':
        px *= BIG
    return sum(_W[ord(c) - 32] if 32 <= ord(c) < 127 else 80 for c in s) / 100 * px


def line_w(line, px):
    return sum(run_w(t, px, m) for t, m in line)


def block(lines, px):
    """(width, height) of a block of lines of runs."""
    return max([line_w(l, px) for l in lines] or [0]), len(lines) * px * LINE_H


def words(label, all_mono=False):
    """Split a label into words [(word, style, glued to the previous word)]; None is a line break."""
    out, prev = [], ' '
    for i, seg in enumerate(label.split('`')):
        style = 'm' if all_mono or i % 2 == 1 else ''
        for j, part in enumerate(seg.split('\\n')):
            if j:
                out.append(None)
            for k, w in enumerate(part.split()):
                glue = k == 0 and j == 0 and not part[:1].isspace() and \
                    not prev[-1:].isspace() and bool(out) and out[-1] is not None
                out.append((w, style, glue))
        prev = seg or ' '
    return out


def _append(line, word):
    """Add a word to a line of runs, merging runs of the same style."""
    w, style, glue = word
    line = [list(r) for r in line]
    if line and glue:
        if line[-1][1] == style:
            line[-1][0] += w
        else:
            line.append([w, style])
    elif line and line[-1][1] == style:
        line[-1][0] += ' ' + w
    elif line and style:        # keep the space in the sans run: SVG drops it after a tspan
        line[-1][0] += ' '
        line.append([w, style])
    elif line:
        line.append([' ' + w, style])
    else:
        line.append([w, style])
    return [tuple(r) for r in line]


def wrap(label, maxw, px=T, all_mono=False):
    lines, cur = [], []
    for wd in words(label, all_mono) + [None]:
        if wd is None:
            if cur:
                lines.append(cur)
            cur = []
            continue
        trial = _append(cur, wd)
        if cur and line_w(trial, px) > maxw:
            lines.append(cur)
            cur = _append([], wd)
        else:
            cur = trial
    return lines or [[('', '')]]


def plain(label):
    """A label as plain reading text."""
    return ' '.join(label.replace('`', '').replace('\\n', ' ').split())


def item_runs(part):
    """One line of an item set: the dot drawn large, and the look-ahead after the last comma of [item, a/b] apart."""
    m = re.match(r'^(.*\[.*),(\s*[^,\]]*\]\s*)$', part)
    runs = [(m.group(1) + ',', ''), (m.group(2), 'd')] if m else [(part, '')]
    out = []
    for t, st in runs:
        for k, piece in enumerate(t.split('•')):
            if k:
                out.append(('•', 'b'))
            if piece:
                out.append((piece, st))
    return out


def up(v, g=8):
    return int(math.ceil(v / g - 1e-9) * g)


def fmt(v):
    s = '%.1f' % v
    s = s[:-2] if s.endswith('.0') else s
    return '0' if s == '-0' else s


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def luminance(hexc):
    h = hexc.lstrip('#')
    lin = [(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
           for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


# ---------------------------------------------------------------- parsing

TEMPLATES = {
    'title': 'title: text', 'kind': 'kind: flow', 'dir': 'dir: right', 'index': 'index: 0',
    'hot': 'hot: id', 'shade': 'shade: id', 'color': 'color: blue id', 'box': 'box id: label',
    'round': 'round id: label', 'diamond': 'diamond id: label?', 'store': 'store id: label',
    'note': 'note id: text', 'layer': 'layer id: label', 'in': 'in id: a = text; b = text',
    'actor': 'actor id: label', 'frame': 'frame id: label', 'vars': 'vars: x=5@1000',
    'row': 'row arr: 1 2 3', 'ptr': 'ptr p -> x', 'node': 'node id: label', 'start': 'start: id',
    'accept': 'accept: id', 'shape': 'shape: circle', 'grammar': 'grammar: E -> E + T',
    'legend': 'legend: amber = meaning', 'a': 'a -> b: label'}
SHAPES = ('box', 'round', 'diamond', 'store', 'note')
ARROW = re.compile(r'\s*(<->|\.\.>|->|=>|--)\s*')
ID_RE = re.compile(r'^[A-Za-z0-9_][\w.\-]*$')
KEYED = r'(title|kind|dir|index|hot|shade|vars|color|shape|start|accept|grammar|legend|family)'


class Fig:
    def __init__(self):
        self.title = self.kind = self.dir = None
        self.kind_line = self.dir_line = self.first = 0
        self.index = 0
        self.nodes = {}          # id -> node dict, in order of first mention
        self.edges = []          # dicts: a, b, op, label, line, n
        self.fill = {}           # id -> (palette number 1..7, line)
        self.shade = {}          # id -> line
        self.layers = []         # dicts: id, label, side, items[], line
        self.blocks = []         # memory: [frame or None, [rows]]
        self.ptrs = []
        self.owned = []          # (kind the statement belongs to, line)
        self.shape = 'circle'    # graph nodes: circle (states) or box (item sets)
        self.start, self.accept, self.grammar, self.legend = [], [], [], []
        self.turned = False


def clean(raw):
    """Drop a '# ' comment, keep '#include' and the like."""
    return re.split(r'(?:^|\s)#(?=\s|$)', raw, maxsplit=1)[0].strip()


def parse(text):
    """Parse a spec into a Fig. Raises FigureError for the first bad line."""
    fig = Fig()
    for n, raw in enumerate(text.splitlines(), 1):
        s = clean(raw)
        if s:
            fig.first = fig.first or n
            statement(fig, s, n)
    finish(fig)
    return fig


def need_id(i, n):
    if not ID_RE.match(i):
        raise FigureError("'%s' is not a usable id: use letters, digits, _ . - only" % i, n)
    return i


def node(fig, i, n, label=None, shape='box'):
    need_id(i, n)
    nd = fig.nodes.get(i)
    if nd is None:
        nd = fig.nodes[i] = {'id': i, 'label': i, 'shape': 'box', 'line': n, 'auto': True}
    if label is not None or shape != 'box':
        nd.update(label=label if label else i, shape=shape, line=n, auto=False)
    return nd


def statement(fig, s, n):
    m = re.match(KEYED + r'\s*:\s*(.*)$', s)
    if m:
        return keyed(fig, m.group(1), m.group(2).strip(), n)
    m = re.match(r'(\w+)\s+(.*)$', s)
    word = m.group(1) if m else s
    if m and word in SHAPES and not (word == 'note' and m.group(2).startswith('over ')):
        i, _, label = m.group(2).partition(':')
        node(fig, i.strip(), n, label.strip() or None, word)
        return
    if m and word == 'node':
        i, _, label = m.group(2).partition(':')
        node(fig, i.strip(), n, label.strip() or None)
        fig.owned.append(('graph', n))
        return
    if m and word in ('layer', 'in', 'actor', 'frame', 'row', 'ptr', 'note'):
        return globals()['st_' + word](fig, m.group(2).strip(), n)
    if ARROW.search(s):
        return st_edge(fig, s, n)
    near = difflib.get_close_matches(word.rstrip(':'), list(TEMPLATES), n=1, cutoff=0.5)
    hint = TEMPLATES[near[0]] if near else ('a -> b' if '>' in s else 'box id: label')
    raise FigureError("unknown statement '%s': did you mean '%s'?" % (s[:40], hint), n)


def ids_of(val):
    return [i for i in re.split(r'[\s,]+', val) if i]


def keyed(fig, key, val, n):
    if key == 'title':
        fig.title = val
    elif key == 'kind':
        if val not in KINDS:
            near = difflib.get_close_matches(val, KINDS, n=1, cutoff=0.3)
            raise FigureError("unknown kind '%s': use %s (kinds: %s)" % (
                val, near[0] if near else 'flow', ', '.join(KINDS)), n)
        fig.kind, fig.kind_line = val, n
    elif key == 'dir':
        if val not in ('down', 'right'):
            raise FigureError("dir must be down or right, not '%s': write dir: right" % val, n)
        fig.dir, fig.dir_line = val, n
    elif key == 'index':
        if val != 'off' and not val.isdigit():
            raise FigureError("index must be a number or off, not '%s': write index: 0" % val, n)
        fig.index = None if val == 'off' else int(val)
        fig.owned.append(('memory', n))
    elif key == 'hot':
        for i in ids_of(val):
            fig.fill[i] = (1, n)
    elif key == 'shade':
        for i in ids_of(val):
            fig.shade[i] = n
    elif key == 'color':
        name, _, rest = val.partition(' ')
        num = COLOR_NAMES.get(name.lower()) or (int(name[-1]) if re.fullmatch(r'f?[1-7]', name) else 0)
        if not num or not rest.strip():
            raise FigureError("write 'color: blue a b' (a colour, then boxes; colours: %s)"
                              % ', '.join(COLOR_WORDS), n)
        for i in ids_of(rest):
            fig.fill[i] = (num, n)
    elif key == 'shape':
        if val not in ('circle', 'box'):
            raise FigureError("shape must be circle or box, not '%s': write shape: circle" % val, n)
        fig.shape = val
        fig.owned.append(('graph', n))
    elif key in ('start', 'accept'):
        getattr(fig, key).extend((i, n) for i in ids_of(val))
        fig.owned.append(('graph', n))
    elif key in ('grammar', 'legend'):
        if not val:
            raise FigureError("write '%s: text'" % key, n)
        getattr(fig, key).append((val, n))
        fig.owned.append(('graph', n))
    elif key == 'family':
        raise FigureError("family maps need the book plan, which this module does not read: "
                          "draw the members as boxes in a kind: tree figure", n)
    else:
        st_vars(fig, val, n)


def st_edge(fig, s, n):
    body, _, label = s.partition(': ')
    if label == '' and body.endswith(':'):
        body = body[:-1]
    parts = [p.strip() for p in ARROW.split(' ' + body.strip() + ' ')]
    ids, ops = parts[0::2], parts[1::2]
    if len(ids) < 2 or not ids[0] or not ids[-1]:
        raise FigureError("arrow needs a box at each end: write 'a -> b: label'", n)
    for k, op in enumerate(ops):
        lab = label.strip() if k == len(ops) - 1 else ''
        fig.edges.append({'a': need_id(ids[k], n), 'b': need_id(ids[k + 1], n), 'op': op,
                          'label': lab, 'line': n})


def st_layer(fig, rest, n):
    i, _, label = rest.partition(':')
    label, _, side = label.partition('@')
    fig.layers.append({'id': need_id(i.strip(), n), 'label': label.strip() or i.strip(),
                       'side': side.strip(), 'items': [], 'line': n})
    fig.owned.append(('layers', n))


def st_in(fig, rest, n):
    i, _, items = rest.partition(':')
    lay = [l for l in fig.layers if l['id'] == i.strip()]
    if not lay:
        raise FigureError("no layer '%s' above this line: add 'layer %s: label' first"
                          % (i.strip(), i.strip()), n)
    for it in items.split(';'):
        if it.strip():
            k, eq, v = it.partition('=')
            nd = node(fig, k.strip(), n, v.strip() if eq else None)
            lay[0]['items'].append(nd['id'])
    fig.owned.append(('layers', n))


def st_actor(fig, rest, n):
    i, _, label = rest.partition(':')
    node(fig, i.strip(), n, label.strip() or None)
    fig.nodes[i.strip()]['actor'] = True
    fig.owned.append(('sequence', n))


def st_note(fig, rest, n):
    who, _, text = rest[5:].partition(':')
    ids = [need_id(w.strip(), n) for w in who.split(',') if w.strip()]
    if not ids or len(ids) > 2 or not text.strip():
        raise FigureError("write 'note over a: text' or 'note over a,b: text'", n)
    fig.edges.append({'a': ids[0], 'b': ids[-1], 'op': 'note', 'label': text.strip(), 'line': n})
    fig.owned.append(('sequence', n))


def st_frame(fig, rest, n):
    i, _, label = rest.partition(':')
    fig.blocks.append([{'id': i.strip(), 'label': label.strip() or i.strip(), 'line': n}, []])
    fig.owned.append(('memory', n))


def marks(text, n, names=None):
    """Parse 'hot=1 shade=2-3 at=1000 step=4 lo=0' into a dict of lists/values."""
    out = {'hot': [], 'shade': [], 'markers': []}
    for tok in text.split():
        k, eq, v = tok.partition('=')
        if not eq or not v:
            raise FigureError("mark '%s' needs a value: write hot=1 or at=1000" % tok, n)
        if k in ('at', 'step'):
            if not re.match(r'^(0x)?[0-9A-Fa-f]+$', v):
                raise FigureError("%s=%s is not a number: write %s=1000" % (k, v, k), n)
            out[k] = v
            continue
        for part in v.split(','):
            if names is None and re.match(r'^\d+-\d+$', part):
                lo, hi = map(int, part.split('-'))
                vals = list(range(lo, hi + 1))
            elif names is None and not part.isdigit():
                raise FigureError("%s=%s: give a cell number, like %s=2" % (k, part, k), n)
            else:
                vals = [int(part) if names is None else part]
            for v2 in vals:
                if k in ('hot', 'shade'):
                    out[k].append(v2)
                else:
                    out['markers'].append((v2, k))
    return out


def current_rows(fig):
    if not fig.blocks:
        fig.blocks.append([None, []])
    return fig.blocks[-1][1]


VAR_RE = re.compile(r'([^\s=]+)=(`[^`]*`|"[^"]*"|[^\s@]*)(?:@(\S+))?')


def st_vars(fig, val, n):
    body, _, mk = val.partition('|')
    cells = [{'name': m.group(1), 'value': m.group(2).strip('`"'), 'addr': m.group(3)}
             for m in VAR_RE.finditer(body)]
    rest = VAR_RE.sub('', body).strip()
    if rest or not cells:
        raise FigureError("cannot read '%s' in vars: write vars: x=5@1000 p=1000" % (rest or val), n)
    current_rows(fig).append({'type': 'vars', 'cells': cells, 'line': n,
                              'marks': marks(mk.replace('|', ' '), n, names=True)})
    fig.owned.append(('memory', n))


def st_row(fig, rest, n):
    name, colon, body = rest.partition(':')
    if not colon:
        raise FigureError("write 'row name: 1 2 3' (a colon after the row name)", n)
    vals, _, mk = body.partition('|')
    values = re.findall(r'`[^`]*`|"[^"]*"|\S+', vals)
    if not values:
        raise FigureError("row '%s' has no values: write row %s: 1 2 3" % (name, name), n)
    m = marks(mk.replace('|', ' '), n)
    cells = [{'name': '%s[%d]' % (name.strip(), k), 'value': v.strip('`"'), 'addr': None}
             for k, v in enumerate(values)]
    current_rows(fig).append({'type': 'row', 'name': name.strip(), 'cells': cells,
                              'marks': m, 'line': n})
    fig.owned.append(('memory', n))


def st_ptr(fig, rest, n):
    body, _, label = rest.partition(':')
    m = re.match(r'^(\S+)\s*->\s*(\S+)$', body.strip())
    if not m:
        raise FigureError("write 'ptr p -> x' (or 'ptr p -> null')", n)
    fig.ptrs.append({'a': m.group(1), 'b': m.group(2), 'label': label.strip(), 'line': n})
    fig.owned.append(('memory', n))


def finish(fig):
    """Infer the kind, check statements belong to it, create boxes named only in arrows."""
    owners = [o for o, _ in fig.owned]
    if fig.kind is None:
        for k in ('graph', 'memory', 'sequence', 'layers'):
            if k in owners:
                fig.kind = k
                break
        else:
            fig.kind = 'tree' if looks_like_tree(fig) else 'flow'
    for o, n in fig.owned:
        if o != fig.kind:
            raise FigureError('this statement belongs to kind: %s, not %s: remove it or change '
                              'the kind' % (o, fig.kind), n)
    if fig.kind == 'memory' and (fig.nodes or fig.edges):
        e = (fig.edges or [{'line': fig.kind_line}])[0]
        raise FigureError("memory figures join cells with 'ptr p -> x', not boxes and arrows: "
                          "rewrite it as ptr", e['line'])
    for e in fig.edges:
        for i in (e['a'], e['b']):
            node(fig, i, e['line'])
            if fig.kind == 'sequence':
                fig.nodes[i]['actor'] = True
    if fig.kind == 'graph':
        finish_graph(fig)
    for k, e in enumerate(fig.edges, 1):
        e['n'] = k
    for which in (fig.fill, fig.shade):
        for i, v in which.items():
            if fig.kind != 'memory' and i not in fig.nodes:
                raise FigureError("hot/shade/color names '%s', which is not a box: use one of %s"
                                  % (i, ', '.join(list(fig.nodes)[:6])), v[1] if isinstance(v, tuple) else v)


def finish_graph(fig):
    for key in ('start', 'accept'):
        for i, n in getattr(fig, key):
            if i not in fig.nodes:
                raise FigureError("%s names '%s', which is not a state: use one of %s"
                                  % (key, i, ', '.join(list(fig.nodes)[:6])), n)
    merged = {}
    for e in fig.edges:             # A -> B: a and A -> B: b become one arrow labelled 'a, b'
        old = merged.get((e['a'], e['b'], e['op']))
        if old is None:
            merged[(e['a'], e['b'], e['op'])] = dict(e)
        elif e['label']:
            old['label'] = (old['label'] + ', ' + e['label']) if old['label'] else e['label']
    fig.edges = list(merged.values())
    for nd in fig.nodes.values():
        nd['shape'] = 'circle' if fig.shape == 'circle' else 'items'
        nd['ring'] = nd['id'] in [i for i, _ in fig.accept]


def looks_like_tree(fig):
    if len(fig.edges) < 2 or any(e['op'] not in ('->', '--') for e in fig.edges):
        return False
    if any(nd['shape'] != 'box' for nd in fig.nodes.values()):
        return False
    parents = {}
    for e in fig.edges:
        if e['b'] in parents or e['a'] == e['b']:
            return False
        parents[e['b']] = e['a']
    roots = {e['a'] for e in fig.edges} - set(parents)
    return len(roots) == 1 and max(list(parents.values()).count(p) for p in parents.values()) > 1


# ---------------------------------------------------------------- scene

def bezier(p, t):
    a, b, c, d = p
    m = 1 - t
    return (m ** 3 * a[0] + 3 * m * m * t * b[0] + 3 * m * t * t * c[0] + t ** 3 * d[0],
            m ** 3 * a[1] + 3 * m * m * t * b[1] + 3 * m * t * t * c[1] + t ** 3 * d[1])


def samples(pts, curve, step=4):
    """Points every few px along a polyline or one cubic Bezier."""
    if curve:
        return [bezier(pts, k / 48) for k in range(49)]
    out = [pts[0]]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        out += [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(1, n + 1)]
    return out


def fill_cls(fig, i):
    """Box class of a name: f1..f7 (palette), mut (shaded) or box."""
    if i in fig.fill:
        return 'f%d' % fig.fill[i][0]
    return 'mut' if i in fig.shade else 'box'


def tcls(cls):
    """Text class on a box class: dark text on a palette fill, the page's ink on anything else."""
    return 'dark' if re.fullmatch(r'f[1-7]', cls) else 'ink'


class Scene:
    """Everything a figure draws, in draw order, as plain dicts; written out by svg()."""

    def __init__(self):
        self.els = []
        self.count, self.noun = 0, 'boxes'
        self.order, self.back = None, ()        # reading order for describe(): set by the layouts

    def box(self, role, i, x, y, w, h, cls='box', shape='rect'):
        e = dict(t='box', role=role, id=i, x=x, y=y, w=w, h=h, cls=cls, shape=shape)
        self.els.append(e)
        return e

    def text(self, i, cx, cy, lines, px=T, anchor='middle', cls='ink', inn=None, plate=None,
             role='label', weight=None):
        w, h = block(lines, px)
        x0 = {'middle': cx - w / 2, 'start': cx, 'end': cx - w}[anchor]
        e = dict(t='text', role=role, id=i, x=x0, y=cy - h / 2, w=w, h=h, ax=cx, cy=cy, lines=lines,
                 px=px, anchor=anchor, cls=cls, inn=inn, plate=plate, weight=weight)
        self.els.append(e)
        return e

    def edge(self, i, a, b, pts, kind='k', head='end', curve=False, dot=False):
        e = dict(t='edge', id=i, a=a, b=b, pts=pts, kind=kind, head=head, curve=curve, dot=dot)
        self.els.append(e)
        return e

    def mark(self, cls, pts, role='deco'):
        self.els.append(dict(t='mark', cls=cls, pts=pts, role=role))
        return self.els[-1]

    @staticmethod
    def bbox(e):
        if e['t'] == 'box':
            return e['x'], e['y'], e['x'] + e['w'], e['y'] + e['h']
        if e['t'] == 'text':
            p = 4 if e['plate'] else 0
            return e['x'] - p, e['y'] - p / 2, e['x'] + e['w'] + p, e['y'] + e['h'] + p / 2
        pts = samples(e['pts'], e.get('curve'))
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        return min(xs) - 6, min(ys) - 6, max(xs) + 6, max(ys) + 6

    def extent(self):
        bs = [self.bbox(e) for e in self.els]
        return (min(b[0] for b in bs), min(b[1] for b in bs),
                max(b[2] for b in bs), max(b[3] for b in bs))

    def shift(self, dx, dy):
        for e in self.els:
            if 'x' in e:
                e['x'] += dx
                e['y'] += dy
            if 'ax' in e:
                e['ax'] += dx
                e['cy'] += dy
            if 'pts' in e:
                e['pts'] = [(x + dx, y + dy) for x, y in e['pts']]

    def finish(self, title):
        """Move content inside the margin, add the title. Returns (width, height) of the viewBox."""
        m = MARGIN
        x0, y0, x1, y1 = self.extent()
        top, tl, tw, th = m, None, 0, 0
        if title:
            tl = wrap(title, MAX_WIDTH - 2 * m, TT)
            tw, th = block(tl, TT)
            top += up(th + 12)
        w = max(up(x1 - x0 + 2 * m, 4), up(tw + 2 * m, 4) if tl else 0)
        self.shift((w - (x1 - x0)) / 2 - x0 if tw + 2 * m > x1 - x0 + 2 * m else m - x0, top - y0)
        if tl:
            self.els.insert(0, dict(t='text', role='title', id='title', x=m, y=m, w=tw, h=th, ax=m,
                                    cy=m + th / 2, lines=tl, px=TT, anchor='start', cls='ink',
                                    inn=None, plate=None, weight=700))
        return w, up(self.extent()[3] + m, 4)


# ---------------------------------------------------------------- flow, tree and graph

EDGE_KIND = {'->': ('k', 'end'), '..>': ('b', 'end'), '=>': ('r', 'end'),
             '--': ('k', 'none'), '<->': ('k', 'both')}
STRETCH = ('box', 'round', 'store', 'note')     # shapes that share the rank extent of their neighbours


def node_size(fig, nd, ww):
    """(lines, font px, w, h) of a node whose label wraps at ww. Raises FigureError when it cannot fit."""
    i, shape = nd['id'], nd['shape']
    px = SM if shape == 'note' else T
    if shape == 'items':        # one item per line: lines never wrap
        lines = [item_runs(p) for p in nd['label'].split('\\n')]
        ww = max(ww, 260)
    else:
        lines = wrap(nd['label'], min(ww, 128) if shape == 'diamond' else ww, px)
    tw, th = block(lines, px)
    limit = min(ww, 128) if shape == 'diamond' else ww
    if tw > limit + 0.5:
        raise FigureError("label of '%s' is %d px too wide for its box: shorten it or break it "
                          "with \\n" % (i, math.ceil(tw - limit)), nd['line'])
    if len(lines) > MAX_LABEL_LINES:
        raise FigureError("label of '%s' wraps to %d lines, more than %d: shorten it or split the "
                          "box in two" % (i, len(lines), MAX_LABEL_LINES), nd['line'])
    if shape == 'diamond':
        w = up((tw + 2 * th) / 0.88 + 8, 16)
        return lines, px, w, up(max(w / 2, th + 40), 16)
    if shape == 'circle':
        d = up(max(48, math.hypot(tw, th) + 14), 8)
        return lines, px, d, d
    h = up(max(BOX_MIN_H, th + 2 * PAD_Y + (8 if shape == 'store' else 0)), 16)
    extra = h + 8 if shape == 'round' else 2 * PAD_X
    return lines, px, up(max(BOX_MIN_W, tw + extra), 8), h


class Graph:
    """Ranked layout in (u, v): u runs across ranks, v along them. dir: right swaps axes."""

    def __init__(self, fig, wraps, lw=120):
        self.fig, self.wraps, self.lw = fig, wraps, lw
        self.down = fig.dir != 'right'
        self.ids = list(fig.nodes)
        self.loops = [e for e in fig.edges if e['a'] == e['b']] if fig.kind == 'graph' else []
        self.edges = [e for e in fig.edges if e not in self.loops]
        self.size_nodes()
        self.loopw = {e['a']: 28 + (self.lab_ext(e)[0] + 6 if e['label'] else 0) for e in self.loops}
        self.rank_nodes()

    def size_nodes(self):
        self.lines, self.wh = {}, {}
        for i in self.ids:
            lines, px, w, h = node_size(self.fig, self.fig.nodes[i], self.wraps[i])
            self.lines[i], self.wh[i] = (lines, px), [w, h]

    def ext(self, i):
        """(cross extent, rank extent)."""
        w, h = self.wh[i]
        return (w, h) if self.down else (h, w)

    def lp(self, i):
        return self.loopw.get(i, 0)

    def rank_nodes(self):
        ids, edges = self.ids, self.edges
        outs = {i: [] for i in ids}
        ins = {i: [] for i in ids}
        for k, e in enumerate(edges):
            if e['a'] == e['b']:
                raise FigureError("'%s' points to itself: add a second box" % e['a'], e['line'])
            outs[e['a']].append(k)
            ins[e['b']].append(k)
        if self.fig.kind == 'tree':
            for i in ids:
                if len(ins[i]) > 1:
                    raise FigureError("'%s' has two parents, which a tree cannot draw: use kind: flow"
                                      % i, edges[ins[i][1]]['line'])
        back, state = set(), {}

        def dfs(u):
            state[u] = 1
            for k in outs[u]:
                v = edges[k]['b']
                if state.get(v) == 1:
                    back.add(k)
                elif v not in state:
                    dfs(v)
            state[u] = 2
        for i in [i for i in ids if not ins[i]] + ids:
            if i not in state:
                dfs(i)
        if self.fig.kind == 'tree' and back:
            raise FigureError('a tree cannot loop back: use kind: flow', edges[min(back)]['line'])
        rank = {i: 0 for i in ids}
        for _ in ids:
            for k, e in enumerate(edges):
                if k not in back:
                    rank[e['b']] = max(rank[e['b']], rank[e['a']] + 1)
        self.back, self.rank, self.outs, self.ins = back, rank, outs, ins
        self.R = max(rank.values()) + 1
        self.byr = [[i for i in ids if rank[i] == r] for r in range(self.R)]
        if self.fig.kind != 'tree':
            self.order()

    def order(self):
        """Barycentre sweeps: sort each rank by the mean place of its neighbours."""
        fwd = [e for k, e in enumerate(self.edges) if k not in self.back]
        for sweep in range(4):
            rs = range(1, self.R) if sweep % 2 == 0 else range(self.R - 2, -1, -1)
            for r in rs:
                ref = self.byr[r - 1] if sweep % 2 == 0 else self.byr[r + 1]
                pos = {i: p for p, i in enumerate(ref)}
                cur = self.byr[r]

                def key(i):
                    nb = [pos[e['a']] for e in fwd if e['b'] == i and e['a'] in pos] + \
                         [pos[e['b']] for e in fwd if e['a'] == i and e['b'] in pos]
                    return (sum(nb) / len(nb) if nb else cur.index(i), self.ids.index(i))
                self.byr[r] = sorted(cur, key=key)

    def place_cross(self):
        gap = NODE_GAP
        self.u = {}
        if self.fig.kind == 'tree':
            kids = {i: [self.edges[k]['b'] for k in self.outs[i]] for i in self.ids}
            width = {}

            def span(i):
                for c in kids[i]:
                    span(c)
                s = sum(width[c] for c in kids[i]) + gap * (len(kids[i]) - 1)
                width[i] = max(self.ext(i)[0], s)

            def put(i, left):
                ks = kids[i]
                s = sum(width[c] for c in ks) + gap * (len(ks) - 1)
                x = left + (width[i] - s) / 2
                for c in ks:
                    put(c, x)
                    x += width[c] + gap
                self.u[i] = (self.u[ks[0]] + self.u[ks[-1]]) / 2 if ks else left + width[i] / 2
            left = 0
            for root in self.byr[0]:
                span(root)
                put(root, left)
                left += width[root] + gap
            for i in self.ids:
                self.u[i] -= left / 2
            return
        # Each box goes under the mean of its parents; overlaps are resolved by averaging a
        # push-right and a push-left pass (both keep the order and the gaps, so the mean does).
        fwd = [e for k, e in enumerate(self.edges) if k not in self.back]
        for r, row in enumerate(self.byr):
            total = sum(self.ext(i)[0] + 2 * self.lp(i) for i in row) + gap * (len(row) - 1)
            x, want = -total / 2, []
            for i in row:
                par = [self.u[e['a']] for e in fwd if e['b'] == i]
                want.append(sum(par) / len(par) if par and r else x + self.lp(i) + self.ext(i)[0] / 2)
                x += self.ext(i)[0] + 2 * self.lp(i) + gap
            sep = [(self.ext(a)[0] + self.ext(b)[0]) / 2 + self.lp(a) + self.lp(b) + gap
                   for a, b in zip(row, row[1:])]
            lft, rgt = want[:], want[:]
            for k in range(1, len(row)):
                lft[k] = max(lft[k], lft[k - 1] + sep[k - 1])
            for k in range(len(row) - 2, -1, -1):
                rgt[k] = min(rgt[k], rgt[k + 1] - sep[k])
            for k, i in enumerate(row):
                self.u[i] = round((lft[k] + rgt[k]) / 2 / 8) * 8
            for k in range(1, len(row)):
                self.u[row[k]] = max(self.u[row[k]], self.u[row[k - 1]] + up(sep[k - 1]))

    def label_lines(self, e):
        return wrap(e['label'], self.lw, SM) if e['label'] else None

    def lab_ext(self, e):
        """(cross extent, rank extent) of an edge label with its plate."""
        if not e['label']:
            return 0, 0
        w, h = block(self.label_lines(e), SM)
        w, h = w + 8, h + 4
        return (w, h) if self.down else (h, w)

    def plan(self):
        """Decide each edge's path in abstract terms and the tracks each gap needs."""
        half = {i: (self.ext(i)[0] / 2, self.ext(i)[1] / 2) for i in self.ids}
        self.half = half
        segs = {r: [] for r in range(-1, self.R)}   # gap r lies below rank r
        self.paths = []
        self.ports()
        nback = {}
        for k, e in enumerate(self.edges):
            a, b = e['a'], e['b']
            ra, rb = self.rank[a], self.rank[b]
            ua, ub = self.u[a] + self.po[k][0], self.u[b] + self.po[k][1]
            # a fan-out shares one track (a bus) from its source; a lone edge shares the
            # track of its target, so edges merging into one box meet on one line
            fan = sum(1 for kk, f in enumerate(self.edges) if kk not in self.back and
                      f['a'] == a and f['op'] == e['op']) > 1
            k1 = ('s', a, e['op']) if fan else ('t', b, e['op'])
            if k not in self.back and rb == ra + 1:
                if ua != ub:
                    segs[ra].append([k1, min(ua, ub), max(ua, ub)])
                self.paths.append(('fwd', k, (None, k1, None)))
                continue
            if k not in self.back:
                uc = self.column(ra, rb, ua, ub)
                k1 = ('s', a, e['op']) if fan else ('l', k)
                k2 = ('t', b, e['op'])
                if uc != ua:
                    segs[ra].append([k1, min(ua, uc), max(ua, uc)])
                if uc != ub:
                    segs[rb - 1].append([k2, min(uc, ub), max(uc, ub)])
                self.paths.append(('fwd', k, (uc, k1, k2)))
                continue
            span = [i for i in self.ids if rb <= self.rank[i] <= ra]
            side = 1 if self.u[a] == max(self.u[i] for i in self.byr[ra]) and \
                self.u[b] == max(self.u[i] for i in self.byr[rb]) else \
                -1 if self.u[a] == min(self.u[i] for i in self.byr[ra]) and \
                self.u[b] == min(self.u[i] for i in self.byr[rb]) else 0
            reach = max(self.u[i] + half[i][0] + self.lp(i) for i in span) if side >= 0 else \
                min(self.u[i] - half[i][0] - self.lp(i) for i in span)
            lane = 1 if side >= 0 else -1
            out = reach + lane * (24 + nback.get(lane, 0) + self.lab_ext(e)[0] / 2)
            nback[lane] = nback.get(lane, 0) + max(16, self.lab_ext(e)[0] + 8)     # the next lane clears this label
            if side == 0:
                segs[ra].append([('b', k), min(ua, out), max(ua, out)])
                segs[rb - 1].append([('B', k), min(ub, out), max(ub, out)])
            self.paths.append(('back', k, (side, up(out) if side >= 0 else -up(-out))))
        return segs

    def ports(self):
        """Edges of different kinds leaving (or entering) one side get ports 16 px apart."""
        self.po = {k: [0, 0] for k in range(len(self.edges))}
        for i in self.ids:
            for end, other in ((0, 'b'), (1, 'a')):
                ks = [k for k, e in enumerate(self.edges) if k not in self.back and e['ab'[end]] == i]
                ops = sorted({self.edges[k]['op'] for k in ks}, key=lambda op: (min(
                    self.u[self.edges[k][other]] for k in ks if self.edges[k]['op'] == op), op))
                for k in ks:
                    if len(ops) > 1:
                        self.po[k][end] = (ops.index(self.edges[k]['op']) - (len(ops) - 1) / 2) * 16

    def column(self, ra, rb, ua, ub):
        """A cross position free of boxes in the ranks a long edge passes."""
        blocked = []
        for r in range(ra + 1, rb):
            for i in self.byr[r]:
                blocked.append((self.u[i] - self.half[i][0] - 16, self.u[i] + self.half[i][0] + 16))
        cands = [ua, ub] + [up(lo) - 8 for lo, _ in blocked] + [up(hi) + 8 for _, hi in blocked]
        free = [c for c in cands if not any(lo < c < hi for lo, hi in blocked)]
        return min(free, key=lambda c: (abs(ua - c) + abs(c - ub), c))

    def tracks(self, segs):
        """Give overlapping runs in one gap different tracks."""
        self.track = {}
        n = {}
        for r, lst in segs.items():
            merged = {}
            for key, lo, hi in lst:
                if key in merged:
                    merged[key] = [min(merged[key][0], lo), max(merged[key][1], hi)]
                else:
                    merged[key] = [lo, hi]
            used = []
            for key, (lo, hi) in sorted(merged.items(), key=lambda kv: (kv[1], str(kv[0]))):
                t = 0
                while any(t == tt and lo < h2 + 16 and l2 - 16 < hi for tt, l2, h2 in used):
                    t += 1
                used.append((t, lo, hi))
                self.track[(r, key)] = t
            n[r] = 1 + max([t for t, _, _ in used] or [-1])
        return n

    def place_ranks(self, ntr):
        tg = TRACK_GAP
        thick = [max(self.ext(i)[1] for i in row) for row in self.byr]
        labz = {r: 0 for r in range(-1, self.R)}
        for k, e in enumerate(self.edges):
            if k not in self.back:
                labz[self.rank[e['b']] - 1] = max(labz[self.rank[e['b']] - 1], self.lab_ext(e)[1])
        self.gap, self.vtop, self.labz = {}, [], labz
        v = 0
        for r in range(self.R):
            self.vtop.append(v)
            g = 20 + tg * max(0, ntr[r] - 1) + (labz[r] + 16 if labz[r] else 0) + 20
            self.gap[r] = up(max(RANK_GAP, g))
            v += thick[r] + self.gap[r]
        self.thick = thick
        self.v = {i: self.vtop[self.rank[i]] + thick[self.rank[i]] / 2 for i in self.ids}
        for i in self.ids:      # boxes in a rank share the rank extent, diamonds and circles keep their own
            if self.fig.nodes[i]['shape'] in STRETCH:
                same = [self.ext(j)[1] for j in self.byr[self.rank[i]]
                        if self.fig.nodes[j]['shape'] in STRETCH]
                self.wh[i][1 if self.down else 0] = max(same)
        self.half = {i: (self.ext(i)[0] / 2, self.ext(i)[1] / 2) for i in self.ids}

    def gap_v(self, r, t, ntr):
        """v of track t in the gap below rank r (r = -1: above rank 0, r = R-1: below all)."""
        tg = TRACK_GAP
        if r < 0:
            return -24 - tg * t
        start = self.vtop[r] + self.thick[r]
        if r == self.R - 1:
            return start + 24 + tg * t
        if not self.labz[r]:
            return start + self.gap[r] / 2 + tg * (t - (ntr[r] - 1) / 2)
        return start + 20 + tg * t

    def label_v(self, r, ntr):
        lo = self.gap_v(r, max(0, ntr[r] - 1), ntr) + 8 if ntr[r] else self.vtop[r] + \
            self.thick[r] + 12
        return (lo + self.vtop[r + 1] - 12) / 2

    def P(self, u, v):
        return (u, v) if self.down else (v, u)

    def hv_at(self, i, off):
        """Half rank extent of node i where an arrow meets it `off` px beside its middle."""
        hu, hv = self.half[i]
        shape = self.fig.nodes[i]['shape']
        if shape == 'circle':
            return math.sqrt(max(hu * hu - off * off, 0))
        if shape == 'diamond':
            return hv * max(0.0, 1 - abs(off) / hu)
        return hv

    def layout(self):
        self.place_cross()
        self.half = {i: (self.ext(i)[0] / 2, self.ext(i)[1] / 2) for i in self.ids}
        segs = self.plan()
        ntr = self.tracks(segs)
        self.place_ranks(ntr)
        sc = Scene()
        sc.count, sc.order = len(self.ids), [i for row in self.byr for i in row]
        sc.back = {(self.edges[k]['a'], self.edges[k]['b'], self.edges[k]['op']) for k in self.back}
        for i in self.ids:
            self.draw_node(sc, i)
        for kind, k, extra in self.paths:
            self.draw_edge(sc, kind, k, extra, ntr)
        for e in self.loops:
            self.draw_loop(sc, e)
        for i, _ in self.fig.start:
            self.draw_start(sc, i)
        return sc

    def draw_node(self, sc, i):
        nd = self.fig.nodes[i]
        (cu, cv), u, v = self.half[i], self.u[i], self.v[i]
        x, y = self.P(u - cu, v - cv)
        w, h = self.P(2 * cu, 2 * cv)
        cls = nd['shape'] == 'note' and 'note' or fill_cls(self.fig, i)
        shape = {'round': 'pill', 'items': 'rect'}.get(nd['shape'], nd['shape'])
        if nd.get('ring'):
            shape = 'ring'
        sc.box('node', i, x, y, w, h, cls, shape)
        lines, px = self.lines[i]
        cx, cy = self.P(u, v)
        if nd['shape'] == 'items':
            sc.text(i, x + PAD_X, cy, lines, px, anchor='start', cls=tcls(cls), inn=i)
        else:
            sc.text(i, cx, cy + (4 if nd['shape'] == 'store' else 0), lines, px, cls=tcls(cls), inn=i)

    def draw_start(self, sc, i):
        """The arrow that comes from nowhere: from above a first-rank state, else from the side."""
        u, v = self.u[i], self.v[i]
        hu, hv = self.half[i]
        if self.rank[i] == 0:
            sc.mark('arrow', [self.P(u, v - hv - 30), self.P(u, v - hv)])
        else:
            sc.mark('arrow', [self.P(u - hu - 30, v), self.P(u - hu, v)])

    def draw_edge(self, sc, kind, k, extra, ntr):
        e = self.edges[k]
        a, b = e['a'], e['b']
        ra, rb = self.rank[a], self.rank[b]
        ua, ub, va, vb = self.u[a], self.u[b], self.v[a], self.v[b]
        po = self.po[k] if kind == 'fwd' else (0, 0)
        ua, ub = ua + po[0], ub + po[1]
        ha, hb = self.half[a], self.half[b]
        start = (ua, va + self.hv_at(a, po[0]))
        if kind == 'fwd':
            uc, k1, k2 = extra
            end = (ub, vb - self.hv_at(b, po[1]))
            t1 = self.gap_v(ra, self.track.get((ra, k1), 0), ntr)
            if uc is None:
                pts = [start, (ua, t1), (ub, t1), end]
            else:
                t2 = self.gap_v(rb - 1, self.track.get((rb - 1, k2), 0), ntr)
                pts = [start, (ua, t1), (uc, t1), (uc, t2), (ub, t2), end]
            lab = (self.label_u(k), self.label_v(rb - 1, ntr))
        else:
            side, out = extra
            if side:
                start = (ua + side * ha[0], va)
                end = (ub + side * hb[0], vb)
                pts = [start, (out, va), (out, vb), end]
            else:
                t1 = self.gap_v(ra, self.track[(ra, ('b', k))], ntr)
                t2 = self.gap_v(rb - 1, self.track[(rb - 1, ('B', k))], ntr)
                end = (ub, vb - hb[1])
                pts = [start, (ua, t1), (out, t1), (out, t2), (ub, t2), end]
            stubs = [self.v[x] for kk, ee in enumerate(self.edges) if kk in self.back and kk != k
                     for x in (ee['a'], ee['b'])]
            half_h = self.lab_ext(e)[1] / 2 + 6     # keep the label off the stubs of the other loops-back
            cands = [va + (vb - va) * f for f in (0.5, 0.35, 0.65, 0.2, 0.8)]
            lab = (out, next((y for y in cands if all(abs(y - t) > half_h for t in stubs)), cands[0]))
        pts = simplify([self.P(*p) for p in pts])
        ek, head = EDGE_KIND[e['op']]
        eid = 'e%d' % e['n']
        sc.edge(eid, a, b, pts, ek, head)
        if e['label']:
            sc.text(eid, *self.P(*lab), self.label_lines(e), SM, plate='plate')

    def label_u(self, k):
        """Where a forward edge's label sits across the rank. Edges into one box that all carry labels put them
        side by side, each beside the line on the side it comes from, so the labels never share a spot."""
        b = self.edges[k]['b']
        ub = self.u[b] + self.po[k][1]
        group = [kk for kk, f in enumerate(self.edges) if kk not in self.back and f['b'] == b and f['label']]
        if len(group) < 2:
            return ub
        ux = lambda kk: self.u[self.edges[kk]['a']] + self.po[kk][0]
        width = lambda kk: self.lab_ext(self.edges[kk])[0]
        mid = [width(kk) / 2 + 4 for kk in group if ux(kk) == ub]
        off = {-1: max(mid or [0]), 1: max(mid or [0])}
        for kk in sorted(group, key=lambda kk: abs(ux(kk) - ub)):
            side = (ux(kk) > ub) - (ux(kk) < ub)
            if side == 0:
                if kk == k:
                    return ub
                continue
            c = ub + side * (off[side] + width(kk) / 2 + 6)
            off[side] += width(kk) + 8
            if kk == k:
                return c
        return ub

    def draw_loop(self, sc, e):
        """A self-loop on the +u side of a graph node, with its label beyond the apex."""
        i = e['a']
        u, v = self.u[i], self.v[i]
        hu, hv = self.half[i]
        # on the side where no back edge arrives
        right = any(self.paths[k][0] == 'back' and self.paths[k][2][0] > 0 and i in (self.edges[self.paths[k][1]]['a'],
                    self.edges[self.paths[k][1]]['b']) for k in range(len(self.paths)))
        sg = -1 if right else 1
        if self.fig.nodes[i]['shape'] == 'circle':
            c, s = hu * math.cos(math.radians(38)), hu * math.sin(math.radians(38))
            pts = [(u + sg * c, v - s), (u + sg * (hu + 30), v - hu), (u + sg * (hu + 30), v + hu), (u + sg * c, v + s)]
        else:
            pts = [(u + sg * hu, v - 10), (u + sg * (hu + 36), v - 26), (u + sg * (hu + 36), v + 26),
                   (u + sg * hu, v + 10)]
        ek, head = EDGE_KIND[e['op']]
        eid = 'e%d' % e['n']
        sc.edge(eid, i, i, [self.P(*p) for p in pts], ek, head, True)
        if e['label']:
            apex = bezier(pts, 0.5)[0]
            sc.text(eid, *self.P(apex + sg * (6 + self.lab_ext(e)[0] / 2), v), self.label_lines(e), SM,
                    plate='plate')


def simplify(pts):
    """Drop repeated and collinear points of an orthogonal path."""
    out = []
    for p in pts:
        p = (round(p[0], 2), round(p[1], 2))
        if out and abs(p[0] - out[-1][0]) < 0.01 and abs(p[1] - out[-1][1]) < 0.01:
            continue
        if len(out) >= 2:
            (x0, y0), (x1, y1) = out[-2], out[-1]
            if (abs(x0 - x1) < 0.01 and abs(x1 - p[0]) < 0.01) or \
               (abs(y0 - y1) < 0.01 and abs(y1 - p[1]) < 0.01):
                out[-1] = p
                continue
        out.append(p)
    return out


def fit_node(fig, nd, avail):
    """Size a node to fit `avail` px of width, wrapping its label as narrow as it takes."""
    ww = min(avail - 2 * PAD_X, 288)
    while ww >= 48:
        lines, px, w, h = node_size(fig, nd, ww)
        if w <= avail:
            return lines, px, w, h
        ww -= 16
    raise FigureError("'%s' is nested too deep to fit %d px: flatten the tree or shorten the label"
                      % (nd['id'], MAX_WIDTH), nd['line'])


def layout_outline(fig):
    """A tree or flow too wide to draw by ranks, drawn top to bottom as an indented outline: each box
    under its parent, a vertical line down the parent's left side with an arrow into every child.
    Returns (scene, w, h), or None when the figure has a box with two parents or a loop."""
    ids = list(fig.nodes)
    kids = {i: [e for e in fig.edges if e['a'] == i] for i in ids}
    parents = {i: [e for e in fig.edges if e['b'] == i] for i in ids}
    if any(len(p) > 1 for p in parents.values()) or any(e['a'] == e['b'] for e in fig.edges):
        return None
    order = []

    def walk(i):
        order.append(i)
        for e in kids[i]:
            walk(e['b'])
    for r in [i for i in ids if not parents[i]]:
        walk(r)
    if len(order) != len(ids):
        return None
    sc = Scene()
    sc.count, sc.order = len(ids), order
    inner, st, geo = MAX_WIDTH - 2 * MARGIN, {'y': 0}, {}

    def place(i, x, via):
        nd = fig.nodes[i]
        lines, px, w, h = fit_node(fig, nd, inner - x)
        lab = block(wrap(via['label'], 120, SM), SM)[1] + 4 if via and via['label'] else 0
        gap = 0 if i == order[0] else 28 + lab
        y = st['y'] + gap
        st['y'] = y + h
        cls = nd['shape'] == 'note' and 'note' or fill_cls(fig, i)
        shape = {'round': 'pill'}.get(nd['shape'], nd['shape'])
        sc.box('node', i, x, y, w, h, cls, shape)
        sc.text(i, x + w / 2, y + h / 2 + (4 if nd['shape'] == 'store' else 0), lines, px,
                cls=tcls(cls), inn=i)
        spine = x + w / 2 if nd['shape'] in ('diamond', 'circle') else x + (h / 2 + 4 if nd['shape'] == 'round' else 12)
        geo[i] = (x, y, w, h, spine)
        for e in kids[i]:
            place(e['b'], spine + 20, e)
    for r in [i for i in ids if not parents[i]]:
        place(r, 0, None)
    for i in order:
        x, y, w, h, spine = geo[i]
        for e in kids[i]:
            cx, cy, cw, ch, _ = geo[e['b']]
            ek, head = EDGE_KIND[e['op']]
            sc.edge('e%d' % e['n'], e['a'], e['b'], [(spine, y + h), (spine, cy + ch / 2), (cx, cy + ch / 2)], ek, head)
            if e['label']:
                lines = wrap(e['label'], 120, SM)
                lw, lh = block(lines, SM)
                sc.text('e%d' % e['n'], spine + 8 + lw / 2, cy - 4 - lh / 2, lines, SM, plate='plate')
    w, h = sc.finish(fig.title)
    return (sc, w, h) if w <= MAX_WIDTH else None


def too_wide(fig, w):
    where = fig.dir_line or fig.kind_line or fig.first or 1
    fixes = {'flow': 'put fewer boxes side by side, shorten the labels, or split it in two',
             'tree': 'shorten the labels or split it in two',
             'graph': 'use fewer states per rank, shorten the labels or split it in two',
             'memory': 'split it into more rows or shorten the values',
             'layers': 'shorten the labels',
             'sequence': 'use fewer actors, shorten the names and messages, or split it in two'}
    return FigureError('figure is %d wide, more than %d, so its text would be too small on a phone: %s'
                       % (w, MAX_WIDTH, fixes.get(fig.kind, 'split it in two')), where)


def shrink_one(fig, g, wraps, frozen):
    """Narrow the widest box of the widest rank by one step. False when nothing can shrink any more."""
    rows = sorted(g.byr, key=lambda row: -sum(g.ext(i)[0] + g.lp(i) for i in row))
    for row in rows:
        for i in sorted(row, key=lambda i: -g.ext(i)[0]):
            if i in frozen:
                continue
            if wraps[i] <= 48:
                frozen.add(i)
                continue
            try:
                node_size(fig, fig.nodes[i], wraps[i] - 16)
            except FigureError:
                frozen.add(i)
                continue
            wraps[i] -= 16
            return True
    return False


def add_notes(fig, sc):
    """Graph figures: the grammar lines, then the legend (a swatch and its meaning), under the drawing."""
    if not (fig.grammar or fig.legend):
        return
    x0, y0, x1, y1 = sc.extent()
    wide = min(MAX_WIDTH - 2 * MARGIN, max(x1 - x0, 260))
    y = y1 + 16
    for g, _ in fig.grammar:
        lines = wrap(g, wide, SM)
        w, h = block(lines, SM)
        sc.text('grammar', x0, y + h / 2, lines, SM, anchor='start')
        y += h + 8
    for g, n in fig.legend:
        key, eq, meaning = g.partition('=')
        k, cls = key.strip().lower(), None
        if eq:
            cls = 'mut' if k in ('shade', 'shaded', 'grey', 'gray') else \
                'f%d' % COLOR_NAMES[k] if k in COLOR_NAMES else 'f1' if k == 'hot' else None
        lines = wrap(meaning.strip() if cls else g, wide - 28, SM)
        w, h = block(lines, SM)
        if cls:
            sc.box('swatch', 'legend', x0, y + max(0, h / 2 - 9), 18, 18, cls)
        sc.text('legend', x0 + (28 if cls else 0), y + h / 2, lines, SM, anchor='start')
        y += max(h, 18) + 8


def layout_graph(fig):
    """Flow, tree and graph. Too wide for a phone: narrow the labels of the crowded ranks, then draw a row
    top to bottom, then (for a tree) as an indented outline."""
    if len(fig.nodes) > MAX_BOXES:
        nd = list(fig.nodes.values())[MAX_BOXES]
        raise FigureError('%d boxes, more than %d: split the figure in two' % (len(fig.nodes), MAX_BOXES),
                          nd['line'])
    if not fig.nodes:
        raise FigureError("nothing to draw: add boxes and arrows, like 'a -> b'", fig.first or 1)
    wraps, lw, frozen, best = {i: WRAPS[0] for i in fig.nodes}, 120, set(), None
    while True:
        g = Graph(fig, wraps, lw)
        sc = g.layout()
        add_notes(fig, sc)
        w, h = sc.finish(fig.title)
        if best is None or w < best[1]:
            best = (sc, w, h)
        if w <= MAX_WIDTH:
            return sc, w, h
        if fig.dir == 'right' and not fig.turned:       # a row too wide for the phone is drawn top to bottom
            fig.turned, fig.dir = True, 'down'
            return layout_graph(fig)
        if not shrink_one(fig, g, wraps, frozen):
            if lw <= 56:
                break
            lw -= 32
    if fig.kind in ('flow', 'tree'):
        res = layout_outline(fig)
        if res:
            return res
    raise too_wide(fig, best[1])


# ---------------------------------------------------------------- memory

def addr_at(base, step, k):
    if base.lower().startswith('0x'):
        return '0x%X' % (int(base, 16) + k * int(step or '4', 0))
    return str(int(base) + k * int(step or '4'))


def cell_slot(c):
    """(cell width, slot width) of a variable cell: the slot also holds its name and address."""
    cw = up(max(CELL_MIN_W, c['vw'] + 24 + (DOTZONE if c.get('ptr') else 0)), 8)
    slot = max(cw, run_w(c['name'], T, 'm'), run_w('at ' + c['addr'], SM, 'm') if c['addr'] else 0)
    return cw, up(slot, 8)


class Memory:
    """Rows of cells (named variables or arrays), optional frames, pointer arrows."""

    def __init__(self, fig):
        self.fig = fig
        self.sc = Scene()
        self.sc.noun = 'cells'
        self.cells = {}         # ref -> cell dict (with geometry once placed)
        self.labels = []        # text boxes that pointer arrows must avoid

    def prepare(self):
        fig = self.fig
        n = 0
        for frame, rows in fig.blocks:
            for row in rows:
                mk = row['marks']
                for k, c in enumerate(row['cells']):
                    n += 1
                    key = c['name'] if row['type'] == 'vars' else k
                    c['cls'] = fill_cls(fig, c['name'])
                    if c['cls'] == 'box':
                        c['cls'] = 'f1' if key in mk['hot'] else 'mut' if key in mk['shade'] else 'box'
                    c['row'], c['k'] = row, k
                    if row['type'] == 'row' and 'at' in mk:
                        c['addr'] = addr_at(mk['at'], mk.get('step'), k)
                    if c['name'] in self.cells:
                        raise FigureError("cell '%s' is named twice: rename one" % c['name'], row['line'])
                    self.cells[c['name']] = c
                    vw = run_w(c['value'], T, 'm')
                    if vw > CELL_MAX_TEXT:
                        raise FigureError("value '%s' is %d px too wide for its cell: shorten it to %d "
                                          "characters or fewer" % (c['value'], vw - CELL_MAX_TEXT,
                                                                   int(CELL_MAX_TEXT / run_w('0', T, 'm'))),
                                          row['line'])
                    c['vw'] = vw
                for key in mk['hot'] + mk['shade'] + [i for i, _ in mk['markers']]:
                    if (row['type'] == 'vars' and key not in [c['name'] for c in row['cells']]) \
                            or (row['type'] == 'row' and not 0 <= key < len(row['cells'])):
                        raise FigureError("mark names cell %s, which this row does not have: use one "
                                          "of %s" % (key, self.choices(row)), row['line'])
        if n > MAX_CELLS:
            raise FigureError('%d cells, more than %d: split the figure in two' % (n, MAX_CELLS),
                              fig.blocks[-1][1][-1]['line'] if fig.blocks[-1][1] else None)
        if not n:
            raise FigureError("no cells to draw: add 'vars: x=5' or 'row a: 1 2 3'", fig.first or 1)
        for i, v in list(fig.fill.items()) + list(fig.shade.items()):
            if i not in self.cells:
                raise FigureError("hot/shade/color names '%s', which is not a cell: use one of %s"
                                  % (i, ', '.join(list(self.cells)[:6])), v[1] if isinstance(v, tuple) else v)
        for p in fig.ptrs:
            p['src'] = self.ref(p['a'], p['line'])
            p['dst'] = None if p['b'].lower() in ('null', 'nullptr') else self.ref(p['b'], p['line'])
            if p['src'].get('ptr'):
                raise FigureError("'%s' already has a pointer arrow: draw one arrow per cell" % p['a'],
                                  p['line'])
            p['src']['ptr'] = p
            if p['dst'] is p['src']:
                raise FigureError("'%s' points to itself: point it at another cell" % p['a'], p['line'])

    def choices(self, row):
        names = [c['name'] for c in row['cells']]
        return ', '.join(names) if row['type'] == 'vars' else '0 to %d' % (len(names) - 1)

    def ref(self, r, line):
        if r in self.cells:
            return self.cells[r]
        if r + '[0]' in self.cells:
            return self.cells[r + '[0]']
        near = difflib.get_close_matches(r, list(self.cells), n=3, cutoff=0.3)
        raise FigureError("'%s' is not a cell: use one of %s" % (r, ', '.join(near or list(self.cells)[:4])),
                          line)

    def split_rows(self, limit):
        """A vars row wider than the phone allows continues on the next line, in the same frame."""
        for _, rows in self.fig.blocks:
            out = []
            for row in rows:
                if row['type'] != 'vars':
                    out.append(row)
                    continue
                part, x = [], 0
                gap = 2 * VAR_GAP + 16 if any(c.get('ptr') and c['ptr']['dst'] and c['ptr']['dst']['row'] is row
                                              for c in row['cells']) else VAR_GAP
                for c in row['cells']:
                    s = cell_slot(c)[1]
                    if part and x + gap + s > limit:
                        out.append(self.chunk(row, part))
                        part, x = [], 0
                    x += (gap if part else 0) + s
                    part.append(c)
                out.append(self.chunk(row, part))
            rows[:] = out

    @staticmethod
    def chunk(row, cells):
        new = dict(row, cells=cells)
        for c in cells:
            c['row'] = new
        return new

    def measure_row(self, row):
        arr = row['type'] == 'row'
        cells = row['cells']
        if arr:
            src = any(c.get('ptr') for c in cells)
            cw = up(max(CELL_MIN_W, max(c['vw'] for c in cells) + 24 + (DOTZONE if src else 0)), 8)
            for c in cells:
                if c['addr'] and run_w(c['addr'], SM, 'm') > cw - 4:
                    raise FigureError("address %s is too wide for its cell: use shorter addresses, "
                                      "like at=100" % c['addr'], row['line'])
            row['lead'] = x = up(run_w(row['name'], T, 'm') + 16)
            for c in cells:
                c['w'], c['dx'] = cw, x
                x += cw
            row['w'] = x
        else:
            x = 0
            row['lead'] = 0
            # room for an arrow between cells of one row that point at each other
            inner = any(c.get('ptr') and c['ptr']['dst'] and c['ptr']['dst']['row'] is row for c in cells)
            gap = 2 * VAR_GAP + 16 if inner else VAR_GAP
            for c in cells:
                cw, slot = cell_slot(c)
                c['w'], c['dx'] = cw, x + (slot - cw) / 2
                x += slot + gap
            row['w'] = x - gap
        top = 24 if (not arr or self.fig.index is not None) else 0
        bottom = (20 if any(c['addr'] for c in cells) else 0) + (28 if row['marks']['markers'] else 0)
        row['top'], row['h'] = top, top + CELL_H + bottom

    def layout(self):
        fig, sc = self.fig, self.sc
        self.prepare()
        pad = FRAME_PAD
        limit = MAX_WIDTH - 2 * MARGIN - (2 * pad if any(f for f, _ in fig.blocks) else 0)
        self.split_rows(limit)
        rows = [r for _, rs in fig.blocks for r in rs]
        for r in rows:
            self.measure_row(r)
            if r['w'] > limit:
                raise FigureError('row is %d px wide, more than %d: split it into two rows or shorten '
                                  'its values' % (r['w'], limit), r['line'])
        inner = max(r['w'] for r in rows)
        heads = {}      # frame labels wrap at 280; narrower over cells that arrows arrive at from above
        hit = {id(p['dst']) for p in fig.ptrs if p['dst']}
        for f, rs in fig.blocks:
            if f:
                arrives = any(id(c) in hit for r in rs for c in r['cells'])
                heads[f['id']] = wrap(f['label'], 150 if arrives else min(280, limit - 16), SM)
                inner = max(inner, block(heads[f['id']], SM)[0] + 8)
        fw = up(inner + 2 * pad, 4)
        y = 0
        for f, rs in fig.blocks:
            y0 = y
            y += up(block(heads[f['id']], SM)[1] + 12) if f else 0
            for r in rs:
                self.place_row(r, y)
                y += r['h'] + ROW_GAP
            y -= ROW_GAP
            if f:
                y += pad
                sc.box('band', f['id'], -fw / 2, y0, fw, y - y0, 'band')
                sc.els.insert(0, sc.els.pop())
                hh = block(heads[f['id']], SM)[1]
                self.labels.append(sc.text(f['id'] + ':label', -fw / 2 + 12, y0 + 8 + hh / 2,
                                           heads[f['id']], SM, anchor='start'))
            y += 40 if any(p['label'] for p in fig.ptrs) else 24
        sc.count = len(self.cells)
        self.align(rows)
        self.route()
        return sc

    def align(self, rows):
        """Slide a row whose cells only point elsewhere so its dots sit near their targets."""
        lo = min(min(c['x'] for c in r['cells']) for r in rows)
        hi = max(max(c['x'] + c['w'] for c in r['cells']) for r in rows)
        targets = {id(p['dst']['row']) for p in self.fig.ptrs if p['dst']}
        for r in rows:
            ps = [c['ptr'] for c in r['cells'] if c.get('ptr') and c['ptr']['dst'] and
                  c['ptr']['dst']['row'] is not r]
            if id(r) in targets or not ps or r['type'] != 'vars':
                continue
            want = sum(p['dst']['x'] + p['dst']['w'] * 0.75 - (p['src']['x'] + p['src']['w'] -
                       DOTZONE / 2) for p in ps) / len(ps)
            x0 = min(c['x'] for c in r['cells'])
            x1 = max(c['x'] + c['w'] for c in r['cells'])
            dx = round(max(lo - x0, min(hi - x1, want)) / 8) * 8
            ids = {c['name'] for c in r['cells']}
            for e in self.sc.els:
                if e['t'] != 'mark' and e['id'].split(':')[0] in ids:
                    e['x'] += dx
                    if 'ax' in e:
                        e['ax'] += dx
            for e in r.get('deco', []):
                e['pts'] = [(x + dx, y) for x, y in e['pts']]
            for c in r['cells']:
                c['x'] += dx

    def place_row(self, row, y):
        sc = self.sc
        arr = row['type'] == 'row'
        x0 = up(-row['w'] / 2, 8)
        cy = y + row['top']
        h = CELL_H
        for c in row['cells']:
            c['x'], c['y'], c['h'] = x0 + c['dx'], cy, h
            sc.box('cell', c['name'], c['x'], cy, c['w'], h, c['cls'], 'rect')
            room = c['w'] - (DOTZONE if c.get('ptr') else 0)
            self.labels.append(sc.text(c['name'], c['x'] + room / 2, cy + h / 2, [[(c['value'], 'm')]],
                                       T, cls=tcls(c['cls']), inn=c['name']))
            mid = c['x'] + c['w'] / 2
            if not arr:
                self.labels.append(sc.text(c['name'] + ':name', mid, cy - 12, [[(c['name'], 'm')]], T))
            elif self.fig.index is not None:
                self.labels.append(sc.text(c['name'] + ':index', mid, cy - 12,
                                           [[(str(c['k'] + self.fig.index), 'm')]], SM))
            below = cy + h + 10
            if c['addr']:       # under the value, so the column below a pointer's dot is free
                txt = c['addr'] if arr else 'at ' + c['addr']
                self.labels.append(sc.text(c['name'] + ':addr', mid if arr else c['x'] + room / 2, below,
                                           [[(txt, 'm')]], SM))
                below += 20
            names = [nm for k, nm in row['marks']['markers'] if k == (c['k'] if arr else c['name'])]
            if names:
                sc.mark('tick', [(mid, below - 4), (mid - 6, below + 5), (mid + 6, below + 5)])
                self.labels.append(sc.text(c['name'] + ':mark', mid, below + 15,
                                           [[(', '.join(names), '')]], SM))
            if c.get('ptr') and c['ptr']['dst'] is None:
                row.setdefault('deco', []).append(sc.mark('deco', [
                    (c['x'] + c['w'] - 25, cy + h - 12), (c['x'] + c['w'] - 9, cy + 12)]))
        if arr:
            self.labels.append(sc.text(row['name'] + ':row', x0 + row['lead'] - 12, cy + h / 2,
                                       [[(row['name'], 'm')]], T, anchor='end'))

    # -- pointer arrows
    def route(self):
        sc = self.sc
        rects = {c['name']: (c['x'], c['y'], c['x'] + c['w'], c['y'] + c['h']) for c in self.cells.values()}
        labs = [(t['x'] - 2, t['y'] - 1, t['x'] + t['w'] + 2, t['y'] + t['h'] + 1) for t in self.labels]
        bx = sc.extent()
        ptrs = [p for p in self.fig.ptrs if p['dst']]
        route = {}

        def best(p, others):
            s = p['src']
            dot = (s['x'] + s['w'] - DOTZONE / 2, s['y'] + s['h'] / 2)
            done = [samples(route[id(q)], True) for q in others if id(q) in route]
            key = lambda pts: self.score(pts, s['name'], p['dst']['name'], rects, labs, done, bx)
            pick = min(self.candidates(dot, p['dst']), key=key)
            return pick, key(pick)
        # greedy in order, then up to two repair rounds: an arrow left in a collision is re-picked
        # with every other arrow in place
        for k, p in enumerate(ptrs):
            route[id(p)] = best(p, ptrs[:k])[0]
        for _ in range(2):
            moved = False
            for p in ptrs:
                others = [q for q in ptrs if q is not p]
                done = [samples(route[id(q)], True) for q in others]
                now = self.score(route[id(p)], p['src']['name'], p['dst']['name'], rects, labs, done, bx)
                if now >= 1000:
                    pick, cost = best(p, others)
                    if cost < now:
                        route[id(p)], moved = pick, True
            if not moved:
                break
        for n, p in enumerate(self.fig.ptrs, 1):
            if p['dst']:
                sc.edge('p%d' % n, p['src']['name'], p['dst']['name'], route[id(p)], 'p', 'end', True, True)
                if p['label']:
                    others = [pt for q in ptrs if q is not p for pt in samples(route[id(q)], True)]
                    self.ptr_label(p, route[id(p)], rects, labs, 'p%d' % n, others)

    @staticmethod
    def candidates(dot, t):
        x, y, w, h = t['x'], t['y'], t['w'], t['h']
        # the middle of a side first; a quarter point on top or bottom when a name or an
        # address sits in the middle
        ends = [((x + w * f, y), (0, -1)) for f in (0.5, 0.25, 0.75)] + \
            [((x + w * f, y + h), (0, 1)) for f in (0.5, 0.25, 0.75)] + \
            [((x, y + h * f), (-1, 0)) for f in (0.5, 0.3, 0.7)] + \
            [((x + w, y + h * f), (1, 0)) for f in (0.5, 0.3, 0.7)]
        out = []
        for d in ((1, 0), (0, -1), (0, 1), (0.6, 0.8), (0.6, -0.8), (-0.6, 0.8), (-0.6, -0.8)):
            for end, nrm in ends:
                L = math.hypot(end[0] - dot[0], end[1] - dot[1])
                for f1 in (0.3, 0.5, 0.8):
                    for f2 in (0.3, 0.5, 0.8):
                        k1, k2 = min(max(24, f1 * L), 200), min(max(24, f2 * L), 200)
                        c1 = (dot[0] + d[0] * k1, dot[1] + d[1] * k1)
                        c2 = (end[0] + nrm[0] * k2, end[1] + nrm[1] * k2)
                        out.append([dot, c1, c2, end])
                        if f1 == f2 == 0.5:     # bowed variants, for a gentle curve
                            for b in (-0.18, 0.18):
                                bx, by = -(end[1] - dot[1]) * b, (end[0] - dot[0]) * b
                                out.append([dot, (c1[0] + bx, c1[1] + by), (c2[0] + bx, c2[1] + by), end])
        return out

    @staticmethod
    def score(pts, src, dst, rects, labs, done, bx):
        pts_s = samples(pts, True)
        inside = lambda p, r, m=3: r[0] - m < p[0] < r[2] + m and r[1] - m < p[1] < r[3] + m
        length = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts_s, pts_s[1:]))
        cost = length
        r = rects[dst]
        end = pts[-1]
        cost += 0 if abs(end[0] - (r[0] + r[2]) / 2) < 1 or abs(end[1] - (r[1] + r[3]) / 2) < 1 else 24
        for name, r in rects.items():
            if name == src:
                hit = [inside(p, r, -1) for p in pts_s]
                left = hit.index(False) if False in hit else len(hit)
                cost += 1000 if any(hit[left:]) else 0
                step = max(1, length / 48)
                cost += 25 * max(0, left - 32 / step)   # leave the source cell promptly
                away = [not inside(p, r, 12) for p in pts_s]
                gone = away.index(True) if True in away else len(away)
                cost += 150 if any(inside(p, r, 6) for p in pts_s[gone:]) else 0
            elif name == dst:
                cost += 1000 if any(inside(p, r, -2) for p in pts_s[:-2]) else 0
            elif any(inside(p, r) for p in pts_s):
                cost += 1000
            elif any(inside(p, r, 8) for p in pts_s):
                cost += 150         # too close: keep clear of other cells
        for r in labs:
            cost += 1000 if any(inside(p, r, 2) for p in pts_s[1:]) else \
                150 if any(inside(p, r, 6) for p in pts_s[3:-3]) else 0
        for other in done:
            if any(min(abs(p[0] - q[0]) + abs(p[1] - q[1]) for q in other) < 8 for p in pts_s[4:-4:2]):
                cost += 150
            if abs(other[-1][0] - end[0]) + abs(other[-1][1] - end[1]) < 16:
                cost += 1000        # two arrowheads on one spot
        over = max(0, bx[0] - min(p[0] for p in pts_s), max(p[0] for p in pts_s) - bx[2]) + \
            max(0, bx[1] - min(p[1] for p in pts_s), max(p[1] for p in pts_s) - bx[3])
        chord = math.hypot(end[0] - pts[0][0], end[1] - pts[0][1]) or 1
        bow = max(abs((end[0] - pts[0][0]) * (p[1] - pts[0][1]) - (end[1] - pts[0][1]) *
                      (p[0] - pts[0][0])) / chord for p in pts_s)
        cost += 60 if bow < 8 else 0        # the pointer arrow is gently curved
        turn = 0
        for a, b, c in zip(pts_s, pts_s[1:], pts_s[2:]):
            a1 = math.atan2(b[1] - a[1], b[0] - a[0])
            a2 = math.atan2(c[1] - b[1], c[0] - b[0])
            turn += abs((a2 - a1 + math.pi) % (2 * math.pi) - math.pi)
        # prefer one smooth arc that leaves the dot forwards; an arch over a sag
        back = 12 if (pts[1][0] - pts[0][0]) < -1 else 0
        sag = 6 if abs(end[1] - pts[0][1]) < 24 and max(p[1] for p in pts_s) > pts[0][1] + 6 else 0
        return cost + 3 * over + max(0, math.degrees(turn) - 120) + 0.3 * math.degrees(turn) + back + sag

    def ptr_label(self, p, pts, rects, labs, eid, others=()):
        lines = wrap(p['label'], 120, SM)
        w, h = block(lines, SM)
        bands = [(e['x'], e['y'], e['x'] + e['w'], e['y'] + e['h']) for e in self.sc.els
                 if e['t'] == 'box' and e['role'] == 'band']
        for t in sorted((k / 50 for k in range(10, 41)), key=lambda t: (abs(t - 0.5), t)):
            cx, cy = bezier(pts, t)
            r = (cx - w / 2 - 6, cy - h / 2 - 4, cx + w / 2 + 6, cy + h / 2 + 4)
            clear = lambda q: q[2] < r[0] or q[0] > r[2] or q[3] < r[1] or q[1] > r[3]
            within = lambda q: q[0] < r[0] and r[2] < q[2] and q[1] < r[1] and r[3] < q[3]
            if all(clear(q) for q in list(rects.values()) + labs) and all(clear(b) or within(b) for b in bands) \
                    and not any(r[0] < x < r[2] and r[1] < y < r[3] for x, y in others):
                break
        else:
            cx, cy = bezier(pts, 0.5)
        band = any(e['t'] == 'box' and e['role'] == 'band' and e['x'] < cx < e['x'] + e['w']
                   and e['y'] < cy < e['y'] + e['h'] for e in self.sc.els)
        t = self.sc.text(eid, cx, cy, lines, SM, plate='plateb' if band else 'plate')
        labs.append((t['x'] - 4, t['y'] - 2, t['x'] + t['w'] + 4, t['y'] + t['h'] + 2))


# ---------------------------------------------------------------- layers

def check_lines(lines, name, line):
    if len(lines) > MAX_LABEL_LINES:
        raise FigureError("label of '%s' wraps to %d lines, more than %d: shorten it"
                          % (name, len(lines), MAX_LABEL_LINES), line)


def item_box(label, wrapw, line=None, min_w=BOX_MIN_W, grid=8):
    """(lines, width, height) of an item or actor box."""
    lines = wrap(label, wrapw)
    tw, th = block(lines, T)
    if tw > wrapw + 0.5:
        raise FigureError("label '%s' is %d px too wide for its box: shorten it or break it with \\n"
                          % (plain(label)[:24], math.ceil(tw - wrapw)), line)
    check_lines(lines, plain(label)[:24], line)
    return lines, up(max(min_w, tw + 2 * PAD_X), grid), up(max(BOX_MIN_H, th + 2 * PAD_Y), 16)


def free_spot(sc, eid, pts, lines):
    """Centre for the label of arrow `eid`: on its longest runs first, at the first place that touches no box,
    no other text and no other arrow."""
    w, h = block(lines, SM)
    r = lambda c: (c[0] - w / 2 - 6, c[1] - h / 2 - 4, c[0] + w / 2 + 6, c[1] + h / 2 + 4)
    solid = [Scene.bbox(e) for e in sc.els if (e['t'] == 'box' and e['role'] != 'band') or e['t'] == 'text']
    lines_ = [p for e in sc.els if e['t'] == 'edge' and e['id'] != eid for p in samples(e['pts'], e['curve'])]
    segs = sorted(zip(pts, pts[1:]), key=lambda s: -(abs(s[1][0] - s[0][0]) + abs(s[1][1] - s[0][1])))
    first = None
    for a, b in segs:
        for f in (0.5, 0.3, 0.7, 0.15, 0.85):
            c = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
            first = first or c
            q = r(c)
            if not any(overlap(q, s, 0) for s in solid) and not any(inside(p, q) for p in lines_):
                return c
    return first


def layout_layers(fig):
    """Bands stack top to bottom. Items sit side by side when they fit the phone width, else one under
    the other; an arrow that cannot leave straight up or down runs in a channel at the band's right."""
    if not fig.layers:
        raise FigureError("no layers to draw: add 'layer id: label'", fig.first or 1)
    items = [i for l in fig.layers for i in l['items']]
    if len(items) > MAX_BOXES:
        raise FigureError('%d boxes, more than %d: split the figure in two' % (len(items), MAX_BOXES),
                          fig.layers[-1]['line'])
    loose = [i for i in fig.nodes if i not in items]
    if loose:
        e = [e for e in fig.edges if loose[0] in (e['a'], e['b'])][0]
        raise FigureError("'%s' is not an item of any layer: add it with 'in layer: %s = text'"
                          % (loose[0], loose[0]), e['line'])
    layer_of = {i: k for k, l in enumerate(fig.layers) for i in l['items']}
    for e in fig.edges:
        if abs(layer_of[e['a']] - layer_of[e['b']]) != 1:
            raise FigureError('arrows in layers join items in neighbouring layers only: move %s or %s'
                              % (e['a'], e['b']), e['line'])
    pad, sc = FRAME_PAD, Scene()
    avail = MAX_WIDTH - 2 * MARGIN

    def arrange(chan):
        iw = avail - 2 * pad - chan
        box = {i: item_box(fig.nodes[i]['label'], min(160, iw - 2 * PAD_X), fig.nodes[i]['line'])
               for i in items}
        mode = {l['id']: 'row' if sum(box[i][1] for i in l['items']) + NODE_GAP * (len(l['items']) - 1) <= iw
                else 'col' for l in fig.layers}
        return box, mode

    chan = 0
    box, mode = arrange(0)
    if fig.edges and 'col' in mode.values():
        chan = 12 + 10 * len(fig.edges)
        box, mode = arrange(chan)
    heads = {l['id']: wrap(l['label'], avail - 2 * pad) for l in fig.layers}
    sides = {l['id']: wrap(l['side'], avail - 2 * pad, SM) for l in fig.layers if l['side']}

    def need(l):
        ws = [box[i][1] for i in l['items']]
        body = sum(ws) + NODE_GAP * (len(ws) - 1) if mode[l['id']] == 'row' else max(ws or [0])
        return max(body + chan, block(heads[l['id']], T)[0], block(sides.get(l['id'], []), SM)[0])
    bw = up(max(need(l) for l in fig.layers) + 2 * pad, 4)
    iw = bw - 2 * pad - chan
    cross = {}      # gap -> the arrows that cross it; each runs on its own track
    for j, e in enumerate(fig.edges):
        cross.setdefault(min(layer_of[e['a']], layer_of[e['b']]), []).append(j)
    gaps = [28 + 16 * len(cross[k]) + (24 if any(fig.edges[j]['label'] for j in cross[k]) else 0)
            if k in cross else 16 for k in range(len(fig.layers))]
    pos, y, bottoms = {}, 0, []
    for k, l in enumerate(fig.layers):
        hw, hh = block(heads[l['id']], T)
        sw, shh = block(sides.get(l['id'], []), SM)
        inline = bool(sw) and hw + sw + 16 <= bw - 2 * pad
        head_h = hh + (shh if sw and not inline else 0)
        its = l['items']
        if mode[l['id']] == 'row':
            body_h = max([box[i][2] for i in its] or [0])
        else:
            body_h = sum(box[i][2] for i in its) + 12 * (len(its) - 1)
        bh = up(pad + head_h + (8 + body_h if its else 0) + pad, 4)
        sc.box('band', l['id'], 0, y, bw, bh, 'band')
        sc.text(l['id'], pad, y + pad + hh / 2, heads[l['id']], T, anchor='start', inn=l['id'])
        if sw:
            if inline:
                sc.text(l['id'] + ':side', bw - pad, y + pad + hh / 2, sides[l['id']], SM, anchor='end',
                        inn=l['id'])
            else:
                sc.text(l['id'] + ':side', pad, y + pad + hh + shh / 2, sides[l['id']], SM, anchor='start',
                        inn=l['id'])
        top = y + pad + head_h + 8
        if mode[l['id']] == 'row':
            x = pad + (iw - (sum(box[i][1] for i in its) + NODE_GAP * (len(its) - 1))) / 2
            for i in its:
                lines, w, h = box[i]
                pos[i] = (x, top + (body_h - h) / 2, w, h, k, 0, 1)
                x += w + NODE_GAP
        else:
            for r, i in enumerate(its):
                lines, w, h = box[i]
                pos[i] = (pad + (iw - w) / 2, top, w, h, k, r, len(its))
                top += h + 12
        for i in its:
            x, yy, w, h = pos[i][:4]
            cls = fill_cls(fig, i)
            sc.box('node', i, x, yy, w, h, cls)
            sc.text(i, x + w / 2, yy + h / 2, box[i][0], T, cls=tcls(cls), inn=i)
        bottoms.append(y + bh)
        y += bh + gaps[k]
    for j, e in enumerate(fig.edges):
        a, b = pos[e['a']], pos[e['b']]
        down = b[4] > a[4]
        k = min(a[4], b[4])
        ymid = bottoms[k] + gaps[k] / 2 + (cross[k].index(j) - (len(cross[k]) - 1) / 2) * 14
        xc = bw - 8 - 10 * j
        # leaving: straight out of the facing edge when this is the last (first) row of its band, else sideways
        pa = ('v', (a[0] + a[2] / 2, a[1] + a[3] if down else a[1])) if (a[5] == a[6] - 1 if down else a[5] == 0) \
            else ('s', (a[0] + a[2], a[1] + a[3] / 2))
        pb = ('v', (b[0] + b[2] / 2, b[1] if down else b[1] + b[3])) if (b[5] == 0 if down else b[5] == b[6] - 1) \
            else ('s', (b[0] + b[2], b[1] + b[3] / 2))
        p0, p1 = pa[1], pb[1]
        if pa[0] == 'v' and pb[0] == 'v':
            pts = [p0, (p0[0], ymid), (p1[0], ymid), p1]
        elif pa[0] == 's' and pb[0] == 'v':
            pts = [p0, (xc, p0[1]), (xc, ymid), (p1[0], ymid), p1]
        elif pa[0] == 'v':
            pts = [p0, (p0[0], ymid), (xc, ymid), (xc, p1[1]), p1]
        else:
            pts = [p0, (xc, p0[1]), (xc, p1[1]), p1]
        pts = simplify(pts)
        ek, hd = EDGE_KIND[e['op']]
        sc.edge('e%d' % e['n'], e['a'], e['b'], pts, ek, hd)
    for e in fig.edges:     # labels last, so each can look for a spot clear of every arrow and label
        if e['label']:
            eid = 'e%d' % e['n']
            lines = wrap(e['label'], 120, SM)
            pts = [x for x in sc.els if x['t'] == 'edge' and x['id'] == eid][0]['pts']
            sc.text(eid, *free_spot(sc, eid, pts, lines), lines, SM, plate='plate')
    sc.count = len(items)
    return sc


# ---------------------------------------------------------------- sequence

SEQ_WRAPS = ((200, 152), (150, 128), (120, 104), (100, 88), (84, 72), (64, 70))   # (message, actor) wrap widths


def layout_sequence(fig, k=0):
    mw, aw = SEQ_WRAPS[k]
    actors = list(fig.nodes)
    notes = [e for e in fig.edges if e['op'] == 'note']
    if not actors:
        raise FigureError("nothing to draw: add 'actor id: label' and messages like 'a -> b: call'",
                          fig.first or 1)
    if len(actors) + len(notes) > MAX_BOXES:
        raise FigureError('%d actors and notes, more than %d: split the figure in two'
                          % (len(actors) + len(notes), MAX_BOXES), fig.edges[-1]['line'])
    sc = Scene()
    box = {i: item_box(fig.nodes[i]['label'], aw, fig.nodes[i]['line'], 64, 4) for i in actors}
    ah = max(b[2] for b in box.values())
    idx = {i: k for k, i in enumerate(actors)}
    gaps = [(box[a][1] + box[b][1]) / 2 + 8 for a, b in zip(actors, actors[1:])]
    labels = {}
    for n, e in enumerate(fig.edges):
        ia, ib = sorted((idx[e['a']], idx[e['b']]))
        labels[n] = wrap(e['label'], mw, SM) if e['label'] else []
        lw = block(labels[n], SM)[0]
        if e['op'] == 'note':
            need = lw + 24
            if ia == ib:
                if ia > 0:
                    gaps[ia - 1] = max(gaps[ia - 1], need / 2 + box[actors[ia - 1]][1] / 2 + 8)
                if ia < len(actors) - 1:
                    gaps[ia] = max(gaps[ia], need / 2 + box[actors[ia + 1]][1] / 2 + 8)
                continue
        else:
            need = max(lw + 16, 48)
            if ia == ib:        # message to itself: the loop and its label go on the right
                if ia < len(actors) - 1:
                    gaps[ia] = max(gaps[ia], lw + 50)
                continue
        if sum(gaps[ia:ib]) < need:
            extra = (need - sum(gaps[ia:ib])) / (ib - ia)
            for g in range(ia, ib):
                gaps[g] += extra
    cx = [0]
    for g in gaps:
        cx.append(cx[-1] + up(g, 4))
    for i in actors:
        lines, w, _ = box[i]
        cls = fill_cls(fig, i)
        sc.box('node', i, cx[idx[i]] - w / 2, 0, w, ah, cls)
        sc.text(i, cx[idx[i]], ah / 2, lines, T, cls=tcls(cls), inn=i)
    y = ah + 24
    for n, e in enumerate(fig.edges):
        a, b = cx[idx[e['a']]], cx[idx[e['b']]]
        lab = labels[n]
        lh = block(lab, SM)[1] if lab else 0
        if e['op'] == 'note':
            nw = up(max(block(lab, SM)[0] + 24, abs(b - a) + 48), 8)
            nh = up(lh + 16, 8)
            sc.box('node', 'note%d' % (n + 1), (a + b) / 2 - nw / 2, y, nw, nh, 'note')
            sc.text('note%d' % (n + 1), (a + b) / 2, y + nh / 2, lab, SM, inn='note%d' % (n + 1))
            y += nh + 20
            continue
        ek, hd = EDGE_KIND[e['op']]
        eid = 'e%d' % e['n']
        if a == b:
            sc.edge(eid, e['a'], e['b'], [(a, y), (a + 32, y), (a + 32, y + 20), (a, y + 20)], ek, hd)
            if lab:
                sc.text(eid, a + 40, y + 10, lab, SM, anchor='start', plate='plate')
            y += 20 + max(24, lh - 4) + 12
            continue
        y_line = y + lh + 6
        sc.edge(eid, e['a'], e['b'], [(a, y_line), (b, y_line)], ek, hd)
        if lab:
            sc.text(eid, (a + b) / 2, y + lh / 2, lab, SM, plate='plate')
        y = y_line + 24
    for i in actors:
        sc.mark('life', [(cx[idx[i]], ah + 2), (cx[idx[i]], y)], role='life')
    sc.count = len(actors) + len(notes)
    return sc


def fit_scene(fig, build, tries):
    """Build with each setting until the figure fits the phone width. Returns the narrowest (scene, w, h)."""
    best = None
    for t in tries:
        try:
            sc = build(t)
            w, h = sc.finish(fig.title)
        except FigureError:
            if best is None:
                raise
            break
        if best is None or w < best[1]:
            best = (sc, w, h)
        if w <= MAX_WIDTH:
            break
    return best


# ---------------------------------------------------------------- plain-language reading (the alt text)

def sentences(parts):
    out = []
    for p in parts:
        p = p.strip()
        if p:
            out.append(p if p[-1] in '.?!' else p + '.')
    return ' '.join(out)


def listing(items):
    items = [i for i in items if i]
    if len(items) < 3:
        return ' and '.join(items)
    return ', '.join(items[:-1]) + ' and ' + items[-1]


def marks_text(fig, ids):
    out, groups = [], {}
    for i in ids:
        if i in fig.fill:
            groups.setdefault(fig.fill[i][0], []).append(plain(fig.nodes[i]['label']))
    for num, names in sorted(groups.items()):
        out.append('%s %s %s' % (listing(names), 'is' if len(names) == 1 else 'are',
                                 'highlighted' if num == 1 else 'highlighted in ' + COLOR_WORDS[num - 1]))
    shade = [plain(fig.nodes[i]['label']) for i in ids if i in fig.shade]
    if shade:
        out.append('%s %s greyed out' % (listing(shade), 'is' if len(shade) == 1 else 'are'))
    return out


def edge_words(fig, e, back=False):
    a, b = plain(fig.nodes[e['a']]['label']), plain(fig.nodes[e['b']]['label'])
    how = {'..>': ' by a dashed arrow', '=>': ' by the heavy arrow'}.get(e['op'], '')
    lab = plain(e['label'])
    if e['a'] == e['b']:
        return '%s loops back to itself%s' % (a, ' on %s' % lab if lab else '')
    if e['op'] == '--':
        return '%s is joined to %s%s' % (a, b, ' (%s)' % lab if lab else '')
    if e['op'] == '<->':
        return '%s and %s lead to each other%s' % (a, b, ' (%s)' % lab if lab else '')
    if fig.nodes[e['a']]['shape'] == 'diamond' and lab:
        return '%s %s: %s%s' % (a, lab, 'back to ' if back else '', b)
    return '%s leads %sto %s%s%s' % (a, 'back ' if back else '', b, how, ' (%s)' % lab if lab else '')


def ptr_words(c, short=False):
    p = c['ptr']
    who = '' if short else c['name'] + ' '
    lab = ' (%s)' % plain(p['label']) if p['label'] else ''
    if p['dst'] is None:
        return '%sis null%s' % (who, lab)
    return '%spoints to %s%s' % (who, p['dst']['name'], lab)


def describe_memory(fig):
    parts = ['Memory']
    for f, rows in fig.blocks:
        if f:
            names = [c['name'] if r['type'] == 'vars' else r['name'] for r in rows
                     for c in (r['cells'] if r['type'] == 'vars' else r['cells'][:1])]
            parts.append('%s. It holds %s' % (plain(f['label']), listing(names)))
        for r in rows:
            cells = r['cells']
            if r['type'] == 'row':
                at = ' at addresses %s to %s' % (cells[0]['addr'], cells[-1]['addr']) if cells[0]['addr'] else ''
                parts.append('%s holds %s%s' % (r['name'], listing([c['value'] for c in cells]), at))
                parts += [ptr_words(c) for c in cells if c.get('ptr')]
            else:
                for c in cells:
                    at = ' at address %s' % c['addr'] if c['addr'] else ''
                    tail = ' and ' + ptr_words(c, short=True) if c.get('ptr') else ''
                    parts.append('%s holds %s%s%s' % (c['name'], c['value'] or 'nothing', at, tail))
            for c in cells:
                if c['cls'] != 'box':
                    num = int(c['cls'][1]) if c['cls'][0] == 'f' else 0
                    parts.append('%s is %s' % (c['name'], 'greyed out' if not num else 'highlighted' if num == 1
                                               else 'highlighted in ' + COLOR_WORDS[num - 1]))
            for k, nm in r['marks']['markers']:
                hit = [c for c in cells if c['name'] == k] if r['type'] == 'vars' else cells[k:k + 1]
                if hit:
                    parts.append('%s marks %s' % (nm, hit[0]['name']))
    return sentences(parts)


def reading(fig, sc):
    k = fig.kind
    way = 'left to right' if fig.dir == 'right' else 'top to bottom'
    if k in ('flow', 'tree', 'graph'):
        order = sc.order or list(fig.nodes)
        head = {'flow': 'Flow chart', 'tree': 'Tree', 'graph': 'State diagram' if fig.shape == 'circle'
                else 'Item-set diagram'}[k]
        parts = ['%s, %s' % (head, way)]
        if k == 'graph':
            names = lambda ids: [plain(fig.nodes[i]['label']) for i, _ in ids]
            if fig.start:
                parts.append('It starts at ' + listing(names(fig.start)))
            if fig.accept:
                parts.append('%s %s accepting' % (listing(names(fig.accept)), 'is' if len(fig.accept) == 1 else 'are'))
        for i in order:
            parts += [edge_words(fig, e, (e['a'], e['b'], e['op']) in sc.back) for e in fig.edges if e['a'] == i]
        parts += ['%s stands alone' % plain(fig.nodes[i]['label']) for i in order
                  if not any(i in (e['a'], e['b']) for e in fig.edges)]
        if k == 'graph':
            parts += ['Grammar: ' + plain(g) for g, _ in fig.grammar] + ['Key: ' + plain(g) for g, _ in fig.legend]
        return sentences(parts + marks_text(fig, order))
    if k == 'layers':
        parts = ['Layers, top to bottom']
        for l in fig.layers:
            side = ' (%s)' % plain(l['side']) if l['side'] else ''
            items = [plain(fig.nodes[i]['label']) for i in l['items']]
            parts.append('%s%s%s' % (plain(l['label']), side, ' holds ' + listing(items) if items else ''))
        parts += [edge_words(fig, e) for e in fig.edges]
        return sentences(parts + marks_text(fig, list(fig.nodes)))
    if k == 'sequence':
        actors = list(fig.nodes)
        parts = ['Sequence between %s, in time order' % listing([plain(fig.nodes[i]['label']) for i in actors])]
        for e in fig.edges:
            a, b, lab = plain(fig.nodes[e['a']]['label']), plain(fig.nodes[e['b']]['label']), plain(e['label'])
            if e['op'] == 'note':
                parts.append('Note over %s: %s' % (a if e['a'] == e['b'] else a + ' and ' + b, lab))
            elif e['a'] == e['b']:
                parts.append('%s does %s itself' % (a, lab or 'something'))
            elif e['op'] == '..>':
                parts.append('%s replies to %s%s' % (a, b, ': ' + lab if lab else ''))
            else:
                parts.append('%s sends %s to %s' % (a, lab or 'a message', b))
        return sentences(parts + marks_text(fig, actors))
    return describe_memory(fig)


# ---------------------------------------------------------------- SVG writer

LAYER = {'band': 0, 'life': 1, 'node': 2, 'cell': 2, 'deco': 3, 'edge': 4, 'label': 5, 'title': 5}
# print patterns, one per palette fill: (tile w, tile h, rotation, marks); drawn with the page's own classes
PATTERNS = {
    1: (8, 8, 45, '<path class="stroke" fill="none" stroke-width="1.2" d="M4 0V8"/>'),          # hatching /
    2: (8, 8, 0, '<circle class="ink" cx="4" cy="4" r="1.4"/>'),                                  # dots
    3: (8, 8, 45, '<path class="stroke" fill="none" stroke-width="1" d="M4 0V8M0 4H8"/>'),        # cross-hatching
    4: (6, 6, 0, '<path class="stroke" fill="none" stroke-width="1.2" d="M0 3H6"/>'),             # horizontal lines
    5: (6, 6, 0, '<path class="stroke" fill="none" stroke-width="1.2" d="M3 0V6"/>'),             # vertical lines
    6: (8, 8, -45, '<path class="stroke" fill="none" stroke-width="1.2" d="M4 0V8"/>'),          # hatching \
    7: (10, 10, 0, '<rect class="ink" x="1" y="1" width="3" height="3"/>'
                   '<rect class="ink" x="6" y="6" width="3" height="3"/>')}                       # small squares


def style_defs(fid, used):
    """The print block: fills f1..f7 become patterns under @media print. Selectors are scoped to this figure."""
    if not used:
        return []
    rules = ''.join('#%s .f%d{fill:url(#%s-p%d)}' % (fid, n, fid, n) for n in used)
    rules += '#%s .tp{display:inline}' % fid       # in print the text on a pattern gets a paper plate
    pats = ''.join('<pattern id="%s-p%d" width="%d" height="%d" patternUnits="userSpaceOnUse"%s>'
                   '<rect class="paper" width="%d" height="%d"/>%s</pattern>'
                   % (fid, n, PATTERNS[n][0], PATTERNS[n][1],
                      ' patternTransform="rotate(%d)"' % PATTERNS[n][2] if PATTERNS[n][2] else '',
                      PATTERNS[n][0], PATTERNS[n][1], PATTERNS[n][3]) for n in used)
    return ['<style>@media print{%s}</style>' % rules, '<defs>%s</defs>' % pats]


def text_svg(e):
    px = e['px']
    lh = px * LINE_H
    out = []
    if e['plate']:
        out.append('<rect class="%s" data-role="plate" data-for="%s" x="%s" y="%s" width="%s" height="%s"/>'
                   % ('soft' if e['plate'] == 'plateb' else 'paper', esc(e['id']), fmt(e['x'] - 4),
                      fmt(e['y'] - 2), fmt(e['w'] + 8), fmt(e['h'] + 4)))
    if e['cls'] != 'ink':   # hidden on screen; the print rule shows it so hatching does not run through the text
        out.append('<rect class="paper tp" display="none" x="%s" y="%s" width="%s" height="%s" rx="3"/>'
                   % (fmt(e['x'] - 3), fmt(e['y'] - 1), fmt(e['w'] + 6), fmt(e['h'] + 2)))
    attrs = 'class="ink"' if e['cls'] == 'ink' else 'fill="%s"' % DARK
    attrs += ' data-role="%s" data-id="%s"' % (e['role'], esc(e['id']))
    if e['inn']:
        attrs += ' data-in="%s"' % esc(e['inn'])
    if e['anchor'] != 'start':
        attrs += ' text-anchor="%s"' % e['anchor']
    attrs += ' font-size="%s"' % fmt(px)
    if e['weight']:
        attrs += ' font-weight="%d"' % e['weight']
    spans = []
    for k, line in enumerate(e['lines']):
        y = e['y'] + lh * (k + 0.5) + 0.35 * px
        runs = ''
        for t, st in line:
            if st == 'm':
                runs += '<tspan font-family="%s">%s</tspan>' % (MONO, esc(t))
            elif st == 'b':
                runs += '<tspan font-size="%s">%s</tspan>' % (fmt(px * BIG), esc(t))
            elif st == 'd':
                runs += '<tspan font-style="italic">%s</tspan>' % esc(t)
            else:
                runs += esc(t)
        spans.append('<tspan x="%s" y="%s">%s</tspan>' % (fmt(e['ax']), fmt(y), runs))
    out.append('<text %s>%s</text>' % (attrs, ''.join(spans)))
    return out


def head(tip, frm, kind):
    """Arrowhead at tip pointing away from frm. Returns (svg, new end of the shaft)."""
    dx, dy = tip[0] - frm[0], tip[1] - frm[1]
    d = math.hypot(dx, dy) or 1
    ux, uy = dx / d, dy / d
    L = HEAD + (4 if kind == 'r' else 0)
    if kind == 'p':     # open V for pointers
        a = math.radians(30)
        arms = [(tip[0] - L * (ux * math.cos(s * a) - uy * math.sin(s * a)),
                 tip[1] - L * (uy * math.cos(s * a) + ux * math.sin(s * a))) for s in (1, -1)]
        d = 'M{0} {1}L{2} {3}M{0} {1}L{4} {5}'.format(fmt(tip[0]), fmt(tip[1]), fmt(arms[0][0]),
                                                      fmt(arms[0][1]), fmt(arms[1][0]), fmt(arms[1][1]))
        return ('<path class="stroke" fill="none" stroke-width="2.5" stroke-linecap="round" '
                'stroke-linejoin="round" data-role="head" d="%s"/>' % d), tip
    W = L * 0.5
    bx, by = tip[0] - ux * L, tip[1] - uy * L
    pts = [tip, (bx - uy * W, by + ux * W), (bx + uy * W, by - ux * W)]
    return ('<path class="ink" data-role="head" d="M%sZ"/>' % 'L'.join('%s %s' % (fmt(x), fmt(y)) for x, y in pts),
            (tip[0] - ux * (L - 1), tip[1] - uy * (L - 1)))


def edge_svg(e):
    pts = list(e['pts'])
    out = []
    for idx in {'end': [-1], 'both': [-1, 0], 'none': []}[e['head']]:
        h, shaft = head(pts[idx], pts[-2] if idx == -1 else pts[1], e['kind'])
        out.append(h.replace('data-role="head"', 'data-role="head" data-for="%s"' % esc(e['id'])))
        if not e['curve']:
            pts[idx] = shaft
    if e['curve']:
        d = 'M%s %sC%s' % (fmt(pts[0][0]), fmt(pts[0][1]), ' '.join('%s %s' % (fmt(x), fmt(y)) for x, y in pts[1:]))
    else:
        d = 'M' + 'L'.join('%s %s' % (fmt(x), fmt(y)) for x, y in pts)
    style = {'k': 'stroke-width="%s"' % LINE, 'r': 'stroke-width="%s"' % LINE_HEAVY,
             'b': 'stroke-width="%s" stroke-dasharray="%s"' % (LINE, DASH),
             'p': 'stroke-width="%s" stroke-dasharray="%s" stroke-linecap="round"' % (LINE, DASH)}[e['kind']]
    out.insert(0, '<path class="stroke" fill="none" %s stroke-linejoin="round" data-role="edge" data-id="%s" '
                  'data-ek="%s" data-from="%s" data-to="%s" d="%s"/>' % (style, esc(e['id']), e['kind'],
                                                                         esc(e['a']), esc(e['b']), d))
    if e['dot']:
        out.insert(1, '<circle class="ink" data-role="deco" cx="%s" cy="%s" r="%s"/>'
                   % (fmt(e['pts'][0][0]), fmt(e['pts'][0][1]), fmt(DOT)))
    return out


def box_svg(e):
    x, y, w, h, cls = e['x'], e['y'], e['w'], e['h'], e['cls']
    if cls == 'box':
        look = 'class="paper stroke" stroke-width="%s"' % BORDER
    elif cls == 'note':
        look = 'class="paper stroke" stroke-width="%s"' % BORDER_NOTE
    elif cls == 'band':
        look = 'class="soft stroke" stroke-width="%s"' % BORDER_NOTE
    elif cls == 'mut':
        look = 'class="soft stroke" stroke-width="%s" stroke-dasharray="6 4"' % BORDER
    else:
        look = 'class="%s stroke" fill="%s" stroke-width="%s"' % (cls, PALETTE[int(cls[1]) - 1], BORDER_HOT)
    extra = 'data-role="%s" data-id="%s"' % (e['role'], esc(e['id']))
    shape = e['shape']
    if shape in ('circle', 'ring'):
        out = ['<circle %s %s data-shape="circle" cx="%s" cy="%s" r="%s"/>' % (
            look, extra, fmt(x + w / 2), fmt(y + h / 2), fmt(w / 2))]
        if shape == 'ring':
            out.append('<circle class="stroke" fill="none" stroke-width="%s" data-role="deco" cx="%s" cy="%s" '
                       'r="%s"/>' % (BORDER_NOTE, fmt(x + w / 2), fmt(y + h / 2), fmt(w / 2 - 6)))
        return out
    if shape == 'diamond':
        pts = [(x + w / 2, y), (x + w, y + h / 2), (x + w / 2, y + h), (x, y + h / 2)]
        return ['<polygon %s %s data-shape="diamond" points="%s"/>' % (
            look, extra, ' '.join('%s,%s' % (fmt(px), fmt(py)) for px, py in pts))]
    rx = ' rx="%s" data-shape="pill"' % fmt(h / 2) if shape == 'pill' else ''
    out = ['<rect %s %s x="%s" y="%s" width="%s" height="%s"%s/>' % (look, extra, fmt(x), fmt(y), fmt(w), fmt(h), rx)]
    if shape == 'store':    # a data store has a second line near the top
        out.append('<path class="stroke" fill="none" stroke-width="%s" data-role="deco" d="M%s %sH%s"/>'
                   % (LINE, fmt(x), fmt(y + 8), fmt(x + w)))
    return out


def mark_svg(m):
    path = 'M' + 'L'.join('%s %s' % (fmt(x), fmt(y)) for x, y in m['pts'])
    if m['cls'] == 'tick':
        return ['<path class="ink" data-role="deco" d="%sZ"/>' % path]
    if m['cls'] == 'life':
        return ['<path class="stroke" fill="none" stroke-width="1.5" stroke-dasharray="%s" data-role="life" '
                'd="%s"/>' % (LIFE_DASH, path)]
    out = ['<path class="stroke" fill="none" stroke-width="%s" data-role="deco" d="%s"/>' % (LINE, path)]
    if m['cls'] == 'arrow':
        out.append(head(m['pts'][-1], m['pts'][0], 'k')[0].replace('data-role="head"', 'data-role="deco"'))
    return out


def svg_text(sc, w, h, kind, alt, fid):
    used = sorted({int(e['cls'][1]) for e in sc.els if e['t'] == 'box' and re.fullmatch(r'f[1-7]', e['cls'])})
    out = ['<svg xmlns="http://www.w3.org/2000/svg" id="%s" viewBox="0 0 %d %d" role="img" aria-label="%s" '
           'font-family="%s" font-weight="600" data-kind="%s" data-count="%d">'
           % (fid, w, h, esc(alt), esc(SANS), kind, sc.count)]
    out += style_defs(fid, used)
    order = sorted(range(len(sc.els)), key=lambda k: (LAYER.get(
        sc.els[k].get('role') if sc.els[k]['t'] != 'edge' else 'edge', 3), k))
    for k in order:
        e = sc.els[k]
        out += {'box': box_svg, 'text': text_svg, 'edge': edge_svg, 'mark': mark_svg}[e['t']](e)
    out.append('</svg>')
    return '\n'.join(out)


# ---------------------------------------------------------------- checks

NS = '{http://www.w3.org/2000/svg}'
HARD = {'#000', '#000000', '#fff', '#ffffff', 'black', 'white'}


def path_points(d):
    """Points of an M/L/H/V/C path, and whether it is a curve."""
    toks = re.findall(r'[MLHVCZ]|-?[\d.]+', d)
    pts, cmd, nums = [], None, []
    for t in toks + ['Z']:
        if t.isalpha():
            if cmd == 'H':
                pts += [(n, pts[-1][1]) for n in nums]
            elif cmd == 'V':
                pts += [(pts[-1][0], n) for n in nums]
            elif cmd:
                pts += list(zip(nums[0::2], nums[1::2]))
            cmd, nums = t, []
        else:
            nums.append(float(t))
    return pts, 'C' in d


def seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / ((dx * dx + dy * dy) or 1)))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def on_edge(p, b):
    x0, y0, x1, y1 = b['r']
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if b['shape'] == 'circle':
        return abs(math.hypot(p[0] - cx, p[1] - cy) - (x1 - x0) / 2) <= 3
    pts = [(cx, y0), (x1, cy), (cx, y1), (x0, cy)] if b['shape'] == 'diamond' else \
        [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return min(seg_dist(p, a, c) for a, c in zip(pts, pts[1:] + pts[:1])) <= 3


def inside_box(p, b, m=0):
    """Is p inside the box (shape-aware), `m` px in from its outline (negative: outside it)?"""
    x0, y0, x1, y1 = b['r']
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if b['shape'] == 'circle':
        return math.hypot(p[0] - cx, p[1] - cy) < (x1 - x0) / 2 - m
    if b['shape'] == 'diamond':
        hw, hh = (x1 - x0) / 2 - m, (y1 - y0) / 2 - m
        return hw > 0 and hh > 0 and abs(p[0] - cx) / hw + abs(p[1] - cy) / hh < 1
    return x0 + m < p[0] < x1 - m and y0 + m < p[1] < y1 - m


def inside(p, r, m=0):
    return r[0] + m < p[0] < r[2] - m and r[1] + m < p[1] < r[3] - m


def overlap(a, b, tol=1):
    return min(a[2], b[2]) - max(a[0], b[0]) > tol and min(a[3], b[3]) - max(a[1], b[1]) > tol


def bbox_pts(pts):
    return (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))


def style_of(el):
    if 'monospace' in (el.get('font-family') or ''):
        return 'm'
    if el.get('font-size'):
        return 'b'
    return 'd' if el.get('font-style') == 'italic' else ''


def text_box(el):
    """Measured box of a <text>: lines are tspans with x and y; nested tspans are runs of another style."""
    px = float(el.get('font-size') or T)
    lines, ys, words_ = [], [], []
    for ln in el:
        runs = [(ln.text or '', '')]
        for r in ln:
            runs += [(r.text or '', style_of(r)), (r.tail or '', '')]
        lines.append([r for r in runs if r[0]])
        ys.append(float(ln.get('y')))
        words_.append(''.join(r[0] for r in runs))
    if not lines:
        return {'r': (0, 0, 0, 0), 'w': 0, 'h': 0, 'text': '', 'in': el.get('data-in'), 'id': el.get('data-id'),
                'el': el}
    w, h = block(lines, px)
    x = float(el[0].get('x'))
    x0 = {'middle': x - w / 2, 'end': x - w}.get(el.get('text-anchor'), x)
    top = ys[0] - 0.35 * px - px * LINE_H / 2
    return {'r': (x0, top, x0 + w, top + h), 'w': w, 'h': h, 'text': ' '.join(words_)[:30],
            'in': el.get('data-in'), 'id': el.get('data-id'), 'el': el, 'lines': len(lines)}


def check(svg):
    """Problems with a finished figure, one sentence each ending in the fix. An empty list means it is fine."""
    try:
        root = ET.fromstring(svg)
    except ET.ParseError as e:
        return ['not well-formed XML (%s): re-render it from its spec' % e]
    if root.tag != NS + 'svg':
        return ['not an <svg> element: render it with figure.render()']
    probs = []
    try:
        W, H = [float(v) for v in root.get('viewBox', '').split()[2:4]]
    except ValueError:
        return ['no viewBox: re-render it from its spec']
    if root.get('role') != 'img':
        probs.append('missing role="img": re-render it')
    if not (root.get('aria-label') or '').strip():
        probs.append('no aria-label (alt text): re-render it so describe() fills it in')
    probs += check_phone(root, W)
    probs += check_colours(root)
    boxes, labels, edges, heads = {}, [], [], {}
    for el in root.iter():
        role, tag = el.get('data-role'), el.tag.replace(NS, '')
        if role in ('node', 'cell', 'band'):
            if tag == 'rect':
                x, y = float(el.get('x')), float(el.get('y'))
                r = (x, y, x + float(el.get('width')), y + float(el.get('height')))
            elif tag == 'circle':
                cx, cy, rr = float(el.get('cx')), float(el.get('cy')), float(el.get('r'))
                r = (cx - rr, cy - rr, cx + rr, cy + rr)
            else:
                pts = [tuple(map(float, q.split(','))) for q in el.get('points').split()]
                r = bbox_pts(pts)
            cls = [c for c in (el.get('class') or '').split() if re.fullmatch(r'f[1-7]', c)]
            boxes[el.get('data-id')] = {'role': role, 'r': r, 'shape': el.get('data-shape', 'rect'),
                                        'fill': cls[0] if cls else None, 'el': el}
        elif role in ('label', 'title'):
            labels.append(text_box(el))
        elif role == 'edge':
            pts, curve = path_points(el.get('d'))
            edges.append({'id': el.get('data-id'), 'a': el.get('data-from'), 'b': el.get('data-to'),
                          'ptr': el.get('data-ek') == 'p', 'pts': pts, 'curve': curve})
        elif role == 'head':
            heads.setdefault(el.get('data-for'), []).append(path_points(el.get('d'))[0][0])
    kind = root.get('data-kind')
    nodes = [b for b in boxes.values() if b['role'] == 'node']
    cells = [b for b in boxes.values() if b['role'] == 'cell']
    if len(nodes) > MAX_BOXES:
        probs.append('%d boxes, more than %d: split the figure in two' % (len(nodes), MAX_BOXES))
    if len(cells) > MAX_CELLS:
        probs.append('%d cells, more than %d: split the figure in two' % (len(cells), MAX_CELLS))
    for lab in labels:
        if lab.get('lines', 0) > MAX_LABEL_LINES and lab['in']:
            probs.append("label '%s' has %d lines, more than %d: shorten it" % (lab['text'], lab['lines'],
                                                                              MAX_LABEL_LINES))
    probs += check_contrast(labels, boxes)
    # text inside its box, with room to spare
    for lab in labels:
        b = boxes.get(lab['in'])
        if lab['in'] and b is None:
            probs.append("label '%s' sits in unknown box '%s'" % (lab['text'], lab['in']))
        elif b:
            x0, y0, x1, y1 = b['r']
            w, h = x1 - x0, y1 - y0
            if b['shape'] == 'diamond':
                bad = lab['w'] / w + lab['h'] / h > 1
            elif b['shape'] == 'circle':
                bad = math.hypot(lab['w'] / 2, lab['h'] / 2) > w / 2 - 3
            elif b['shape'] == 'pill':
                bad = lab['w'] > w - h + 4 or lab['h'] > h - 6
            else:
                bad = not (x0 + 4 <= lab['r'][0] and lab['r'][2] <= x1 - 4 and
                           y0 + 3 <= lab['r'][1] and lab['r'][3] <= y1 - 3)
            if bad:
                probs.append("text '%s' crosses the border of its box '%s': shorten it or widen the box"
                             % (lab['text'], lab['in']))
    ids = sorted(boxes)
    for k, i in enumerate(ids):
        for j in ids[k + 1:]:
            if boxes[i]['role'] == boxes[j]['role'] != 'band' and overlap(boxes[i]['r'], boxes[j]['r']):
                probs.append("boxes '%s' and '%s' overlap: re-render, or report a layout bug" % (i, j))
    for k, a in enumerate(labels):
        for b in labels[k + 1:]:
            if overlap(a['r'], b['r']):
                probs.append("labels '%s' and '%s' overlap: shorten one" % (a['text'], b['text']))
        for i, b in boxes.items():
            if b['role'] != 'band' and i != a['in'] and overlap(a['r'], b['r']):
                probs.append("text '%s' runs over box '%s' it is not in: shorten the label" % (a['text'], i))
    for e in edges:
        probs += check_edge(e, boxes, labels, heads, kind)
    for name, r in [(i, b['r']) for i, b in boxes.items()] + [(l['text'], l['r']) for l in labels] + \
            [(e['id'], bbox_pts(samples(e['pts'], e['curve']))) for e in edges]:
        if r[0] < 8 or r[1] < 8 or r[2] > W - 8 or r[3] > H - 8:
            probs.append("'%s' is within 8 px of the figure edge: re-render it" % name)
    return list(dict.fromkeys(probs))


def check_phone(root, W):
    """The phone rule: viewBox at most 420 wide, and no text that shows under 11 px on a 320 px phone."""
    probs = []
    texts = list(root.iter(NS + 'text'))
    if texts and W > MAX_WIDTH:
        probs.append('viewBox is %d wide, more than %d, so the text is too small on a phone: lay it out top '
                     'to bottom or split it' % (W, MAX_WIDTH))
    for t in texts:
        if not t.get('font-size'):
            probs.append("text '%s' has no font-size" % ''.join(t.itertext())[:20])
    sizes = set()
    for el in root.iter():
        if el.get('font-size'):
            try:
                sizes.add(float(el.get('font-size')))
            except ValueError:
                probs.append("font-size '%s' is not a number" % el.get('font-size'))
    for s in sorted(sizes):
        if s < FONT_MIN:
            probs.append('font-size %s is under %d viewBox units: raise it' % (fmt(s), FONT_MIN))
        elif W and s * PHONE_PX / W < PHONE_MIN_PX:
            probs.append('font-size %s shows at %.1f px on a %d px phone, under %d: make the viewBox narrower '
                         '(lay it out top to bottom) or raise the size' % (fmt(s), s * PHONE_PX / W, PHONE_PX,
                                                                          PHONE_MIN_PX))
    return probs


def check_colours(root):
    """No hard-coded ink or paper; palette fills carry their class and a print pattern."""
    probs = []
    decls = []
    for el in root.iter():
        tag = el.tag.replace(NS, '')
        for attr in ('fill', 'stroke', 'color', 'stop-color'):
            if el.get(attr):
                decls.append((attr, el.get(attr), el))
        for attr, val in re.findall(r'(fill|stroke|color)\s*:\s*([^;}"]+)', (el.get('style') or '') +
                                    (''.join(el.itertext()) if tag == 'style' else '')):
            decls.append((attr, val, el))
    for attr, val, el in decls:
        v = val.strip().lower()
        if v in HARD:
            probs.append("%s=%s is hard-coded: use class ink, stroke, paper or soft so light and dark mode work"
                         % (attr, val.strip()))
        elif v.startswith('#') and v not in PALETTE and v != DARK:
            probs.append("colour %s is not in the palette: use one of %s" % (v, ' '.join(PALETTE)))
    fid = root.get('id') or ''
    pattern_ids = {p.get('id') for p in root.iter(NS + 'pattern')}
    style = ''.join(''.join(s.itertext()) for s in root.iter(NS + 'style'))
    for el in root.iter():
        for c in (el.get('class') or '').split():
            if re.fullmatch(r'f[1-7]', c) and el.get('data-role'):
                n = int(c[1])
                if el.get('fill') != PALETTE[n - 1]:
                    probs.append('class %s needs fill="%s" on box %s' % (c, PALETTE[n - 1], el.get('data-id')))
                if '%s-p%d' % (fid, n) not in pattern_ids or 'url(#%s-p%d)' % (fid, n) not in style:
                    probs.append('class %s has no print pattern: add the @media print rule and its <pattern>' % c)
    return list(dict.fromkeys(probs))


def check_contrast(labels, boxes):
    """Text on a palette fill is dark (#141414, 4.5:1 or better); any other text takes the page's ink."""
    probs = []
    for lab in labels:
        el = lab['el']
        b = boxes.get(lab['in'])
        fill = b['fill'] if b else None
        if fill:
            col = PALETTE[int(fill[1]) - 1]
            if el.get('fill') != DARK or 'ink' in (el.get('class') or '').split():
                probs.append("text '%s' sits on a %s fill and must be %s, not the page's ink"
                             % (lab['text'], col, DARK))
            elif contrast(DARK, col) < 4.5:
                probs.append("text '%s' is %.1f:1 on %s, under 4.5:1" % (lab['text'], contrast(DARK, col), col))
        elif 'ink' not in (el.get('class') or '').split():
            probs.append("text '%s' has no class ink: it would not follow light and dark mode" % lab['text'])
    return probs


def check_edge(e, boxes, labels, heads, kind):
    for end in ('a', 'b'):
        if e[end] not in boxes:
            return ["arrow %s names unknown box '%s': declare it" % (e['id'], e[end])]
    probs = []
    pts = samples(e['pts'], e['curve'])
    start = e['pts'][0]
    tips = heads.get(e['id'], [])
    if len(tips) > 1:       # a two-headed arrow: its heads are drawn last end first
        tip, start = tips[0], tips[1]
    else:
        tip = next((t for t in tips if math.hypot(t[0] - start[0], t[1] - start[1]) > 1), e['pts'][-1])
    ptr = e['ptr']
    if kind == 'sequence':
        for end, p in (('a', start), ('b', tip)):
            r = boxes[e[end]]['r']
            if abs(p[0] - (r[0] + r[2]) / 2) > 1 and e['a'] != e['b']:
                probs.append('arrow %s does not end on the line of %s' % (e['id'], e[end]))
        ends = []
    else:
        if not (ptr and inside_box(start, boxes[e['a']])) and not on_edge(start, boxes[e['a']]):
            probs.append("arrow %s does not start on the edge of '%s'" % (e['id'], e['a']))
        if not on_edge(tip, boxes[e['b']]):
            probs.append("arrow %s does not end on the edge of '%s'" % (e['id'], e['b']))
        ends = [e['a'], e['b']]
    body = [p for p in pts if math.hypot(p[0] - start[0], p[1] - start[1]) > 6 and
            math.hypot(p[0] - tip[0], p[1] - tip[1]) > 6]
    for i, b in boxes.items():
        if b['role'] == 'band':
            continue
        if i in ends:
            if not (ptr and i == e['a']) and any(inside_box(p, b, 2) for p in body):
                probs.append("arrow %s runs through its own box '%s': re-render" % (e['id'], i))
        elif any(inside_box(p, b) for p in body):
            probs.append("arrow %s crosses box '%s': reorder the boxes or add dir: right" % (e['id'], i))
    for lab in labels:
        if lab['id'] != e['id'] and any(inside(p, lab['r'], 1) for p in body):
            probs.append("arrow %s runs through label '%s': shorten the label" % (e['id'], lab['text']))
    return probs


# ---------------------------------------------------------------- public API

def build(spec, fig_id=None):
    """(svg, alt text) for a spec."""
    if not isinstance(spec, str):
        raise FigureError('a figure spec is text')
    fig = parse(spec)
    if fig.kind in ('flow', 'tree', 'graph'):
        sc, w, h = layout_graph(fig)
    else:
        if fig.kind == 'sequence':
            sc, w, h = fit_scene(fig, lambda k: layout_sequence(fig, k), range(len(SEQ_WRAPS)))
        else:
            sc = Memory(fig).layout() if fig.kind == 'memory' else layout_layers(fig)
            w, h = sc.finish(fig.title)
        if w > MAX_WIDTH:
            raise too_wide(fig, w)
    alt = sentences([plain(fig.title) if fig.title else '', reading(fig, sc)])
    fid = re.sub(r'[^\w-]', '-', fig_id) if fig_id else 'fig-' + hashlib.sha1(spec.encode('utf-8')).hexdigest()[:8]
    if not re.match(r'[A-Za-z]', fid):
        fid = 'f-' + fid
    return svg_text(sc, w, h, fig.kind, alt, fid), alt


def render(spec, fig_id=None):
    """One <svg> element (a string) for a spec. `fig_id` names the figure so two on a page never share
    ids; by default it comes from a hash of the spec, so the same spec gives the same bytes."""
    return build(spec, fig_id)[0]


def describe(spec):
    """The plain-language reading of a spec (its title, then what it shows): the figure's aria-label."""
    return build(spec)[1]
