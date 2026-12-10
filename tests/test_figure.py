"""Tests for understudy.figure: every example renders and passes its own checks; every must-fail example is
refused. Run: python -m pytest -q tests"""
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from understudy import figure
from understudy.figure import FigureError, check, describe, render

HERE = Path(__file__).parent / 'figures'
GOOD = sorted(HERE.glob('*.fig'))
BAD = sorted((HERE / 'must-fail').glob('*.fig'))
NS = '{http://www.w3.org/2000/svg}'
PALETTE = ['#ffbe0b', '#74c0fc', '#63e6be', '#ffd8a8', '#b197fc', '#ff8787', '#8ce99a']
TEXT_ON_FILL = '#141414'


def spec_of(path):
    return path.read_text(encoding='utf-8')


def viewbox(root):
    return [float(v) for v in root.get('viewBox').split()]


@pytest.mark.parametrize('path', GOOD, ids=lambda p: p.name)
def test_good_example(path):
    svg = render(spec_of(path))
    assert svg.startswith('<svg ') and svg.endswith('</svg>')
    assert check(svg) == []
    root = ET.fromstring(svg)                       # valid XML

    # accessible: role img and an aria-label that is the reading of the spec
    assert root.get('role') == 'img'
    assert root.get('aria-label', '').strip() and root.get('aria-label') == describe(spec_of(path))

    # theme: no hard-coded ink or paper, only the palette and the dark text colour as literals
    assert not re.search(r'(?:fill|stroke)\s*[=:]\s*"?\s*(?:#000(?:000)?|#fff(?:fff)?|black|white)\b', svg, re.I)
    assert set(c.lower() for c in re.findall(r'#[0-9a-fA-F]{3,8}\b', svg)) <= set(PALETTE) | {TEXT_ON_FILL}
    for t in root.iter(NS + 'text'):
        assert 'ink' in t.get('class', '').split() or t.get('fill') == TEXT_ON_FILL

    # phone rule: viewBox at most 420 wide; every font at least 13 units and 11 px on a 320 px screen
    width = viewbox(root)[2]
    assert width <= 420
    sizes = [float(e.get('font-size')) for e in root.iter() if e.get('font-size')]
    assert sizes and all(t.get('font-size') for t in root.iter(NS + 'text'))
    assert all(s >= 13 and s * 320 / width >= 11 for s in sizes)

    # every box limit holds
    assert len([e for e in root.iter() if e.get('data-role') == 'node']) <= 30
    assert all(len(t) <= 6 for t in root.iter(NS + 'text') if t.get('data-in'))


@pytest.mark.parametrize('path', BAD, ids=lambda p: p.name)
def test_must_fail_example(path):
    try:
        svg = render(spec_of(path))
    except FigureError as e:
        assert e.line, 'the error names no line: %s' % e
        assert str(e).startswith('line %d: ' % e.line) and e.msg
    else:
        assert check(svg), 'rendered clean, but this example must fail'


def test_same_spec_same_bytes_and_ids_are_per_figure():
    a, b = spec_of(HERE / 'flow.fig'), spec_of(HERE / 'tree.fig')
    assert render(a) == render(a)
    assert render(a, fig_id='one') != render(a, fig_id='two')
    ids = [e.get('id') for s in (a, b, spec_of(HERE / 'palette.fig')) for e in
           ET.fromstring('<div xmlns="http://www.w3.org/2000/svg">%s</div>' % render(s)).iter() if e.get('id')]
    assert len(ids) == len(set(ids))                 # two figures on one page never share an id


def test_every_palette_fill_has_a_class_and_a_print_pattern():
    svg = render(spec_of(HERE / 'palette.fig'))
    root = ET.fromstring(svg)
    fid = root.get('id')
    style = ''.join(s.text for s in root.iter(NS + 'style'))
    assert '@media print' in style
    for n, colour in enumerate(PALETTE, 1):
        box = [e for e in root.iter() if f'f{n}' in e.get('class', '').split() and e.get('data-role') == 'node']
        assert box and box[0].get('fill') == colour
        assert '#%s .f%d{fill:url(#%s-p%d)}' % (fid, n, fid, n) in style
        assert [p for p in root.iter(NS + 'pattern') if p.get('id') == '%s-p%d' % (fid, n)]
    looks = {re.sub(r' id="[^"]*"', '', ET.tostring(p).decode()) for p in root.iter(NS + 'pattern')}
    assert len(looks) == 7                           # seven different patterns


def test_caps_are_checks_with_clear_messages():
    chain = lambda n: ' -> '.join('b%d' % k for k in range(n))
    assert check(render(chain(30))) == []
    with pytest.raises(FigureError, match='31 boxes, more than 30'):
        render(chain(31))
    six = 'box a: ' + '\\n'.join('line%d' % k for k in range(6))
    assert check(render(six + '\na -> b')) == []
    with pytest.raises(FigureError, match='7 lines, more than 6'):
        render('box a: ' + '\\n'.join('line%d' % k for k in range(7)) + '\na -> b')


def test_a_wide_row_is_turned_and_a_wide_fan_out_becomes_an_outline():
    assert 'top to bottom' in describe(spec_of(HERE / 'wide-flow-turned.fig'))
    assert viewbox(ET.fromstring(render(spec_of(HERE / 'fan-out-outline.fig'))))[2] <= 420


def test_spec_errors_carry_the_line_number():
    with pytest.raises(FigureError) as e:
        render('box a: one\n\nboks b: two')
    assert e.value.line == 3 and "did you mean 'box id: label'" in str(e.value)
    with pytest.raises(FigureError, match='^line 2: .*not a cell'):
        render('vars: p=1\nptr p -> zz')


def sample():
    return render(spec_of(HERE / 'flow.fig'))


def test_check_flags_a_wide_viewbox_and_small_fonts():
    svg = sample()
    assert any('viewBox is' in p for p in check(re.sub(r'viewBox="0 0 \d+', 'viewBox="0 0 640', svg, count=1)))
    small = check(svg.replace('font-size="15"', 'font-size="12"'))
    assert any('under 13' in p for p in small)
    assert any('px on a 320 px phone' in p for p in check(svg.replace('font-size="14.5"', 'font-size="13"')
                                                             .replace('viewBox="0 0 416', 'viewBox="0 0 420')))


def test_check_flags_hard_coded_ink_and_missing_alt():
    svg = sample()
    assert any('hard-coded' in p for p in check(svg.replace('class="paper stroke"', 'fill="#fff" stroke="#000"', 1)))
    assert any('hard-coded' in p for p in check(svg.replace('class="ink"', 'fill="black"', 1)))
    assert any('aria-label' in p for p in check(re.sub(r' aria-label="[^"]*"', '', svg)))
    assert any('role' in p for p in check(svg.replace('role="img"', '')))


def test_check_flags_text_over_a_border_and_labels_on_each_other():
    svg = sample()
    assert any('crosses the border' in p for p in check(svg.replace('>you press', '>you press the Enter key twice')))
    two = ('<svg xmlns="http://www.w3.org/2000/svg" id="t" viewBox="0 0 200 100" role="img" aria-label="x">'
           '<text class="ink" data-role="label" data-id="a" font-size="15"><tspan x="20" y="30">Hello</tspan></text>'
           '<text class="ink" data-role="label" data-id="b" font-size="15"><tspan x="22" y="32">World</tspan></text></svg>')
    assert any('overlap' in p for p in check(two))


def test_check_flags_dark_text_missing_on_a_palette_fill():
    svg = render(spec_of(HERE / 'palette.fig'))
    bad = svg.replace('fill="#141414"', 'class="ink"', 1)
    assert any('must be #141414' in p for p in check(bad))
    assert any('print pattern' in p for p in check(re.sub(r'<pattern id="[^"]*-p2".*?</pattern>', '', svg)))


def test_palette_text_contrast():
    for colour in figure.PALETTE:
        assert figure.contrast('#141414', colour) >= 4.5


def test_spec_doc_examples_render_and_cover_every_layout():
    lines = (Path(__file__).parent.parent / 'docs' / 'FIGURE-SPEC.md').read_text(encoding='utf-8').splitlines()
    specs, k = [], 0
    while k < len(lines):
        if lines[k].startswith('**') and lines[k + 2].startswith('```'):
            end = lines.index('```', k + 3)
            specs.append('\n'.join(lines[k + 3:end]))
            k = end
        k += 1
    kinds = set()
    for spec in specs:
        svg = render(spec)
        assert check(svg) == [], spec
        kinds.add(ET.fromstring(svg).get('data-kind'))
    assert kinds == {'flow', 'tree', 'layers', 'sequence', 'memory', 'graph'}
