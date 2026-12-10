"""Unit tests for the deterministic cores of the engines. Run: python -m pytest -q tests"""
import os
from understudy import build, run, plainword


def test_calc_formats_and_computes():
    assert build.calc("600*30/60") == "300"
    assert build.calc("2**16") == "65,536"
    assert build.calc('len("Idli ₹30\\n".encode())') == "11"
    assert build.calc("7/2") == "3.5"


def test_args_of_quotes_and_positionals():
    a = build.args_of('code/x.java from=a/b.java title="pom.xml (part)" wrap')
    assert a["_pos"] == ["code/x.java", "wrap"] and a["from"] == "a/b.java" and a["title"] == "pom.xml (part)"


def test_kv_collects_multiline_values():
    d = build.kv(["q: first", "hint: one", "hint: two", "solution: line 1", "line 2"])
    assert d["hint"] == ["one", "two"] and d["solution"] == ["line 1\nline 2"]


def test_parse_blocks_nests():
    blocks = build.parse_blocks(["text", "::: build", "::: piece P", "inner", ":::", ":::", "after"])
    assert blocks[0] == ("md", "text") and blocks[1][1] == "build" and blocks[2] == ("md", "after")
    inner = build.parse_blocks(blocks[1][3])
    assert inner[0][1] == "piece"


def test_java_highlight_keeps_text():
    src = 'String s = "a \\"b\\""; // note\n@Route("/x") int n = 42;'
    out = build.hl_java(src)
    assert 'class="k-s"' in out and 'class="k-c"' in out and 'class="k-a"' in out and 'class="k-n"' in out
    import html, re
    assert html.unescape(re.sub(r"<[^>]+>", "", out)) == src


def test_scrub_hides_private_data():
    home = os.path.expanduser("~")
    text = f"x-client-ip: 1.2.3.4\nset-cookie: a=b\nstarted by {os.path.basename(home)} in {home}\\proj"
    out = run.scrub(text, {"redact": ["x-client-ip"], "drop": ["^set-cookie"]})
    assert "1.2.3.4" not in out and "a=b" not in out and os.path.basename(home) not in out
    assert "(1 long or private lines removed by the author)" in out


def test_autolink_skips_code_and_links_once():
    class B:  # a minimal stand-in for Book
        sections = [{"id": "s1"}, {"id": "s2"}]
        terms = {"port": {"term": "Port", "chapter": "ch1", "section": "s1"}}
        term_index, all_sections, glossed = {}, ["s1", "s2"], set()
    html = "<p>A port here, <code>port</code>, and port again.</p>"
    out = build.autolink(B, html, "s2", "ch1")
    assert out.count('class="t"') == 1 and "<code>port</code>" in out


def test_plainword_ignores_code_and_keys():
    assert plainword.words("keys: idempotent => x") == []
    assert "idempotent" not in [w.lower() for w in plainword.words("Use `idempotent` here")]
    assert "Hypertext" in plainword.words("**H**ypertext")


def test_outline_sections_and_mismatch(tmp_path, monkeypatch):
    from understudy import outline
    book = tmp_path / "books" / "b"
    (book / "outlines").mkdir(parents=True)
    (book / "ch1.md").write_text("## 1.1 A\n{id=a teaches=x,y code=records time=10}\ntext\n## End\n{id=e kind=end}\n", encoding="utf-8")
    (book / "outlines" / "ch1.toml").write_text('[[section]]\nid = "a"\nteaches = ["x"]\nfeatures = ["records"]\n', encoding="utf-8")
    monkeypatch.setattr(outline, "ROOT", tmp_path)
    ps = outline.check("b", "ch1")
    assert any("teaches" in p for p in ps) and not any("records" in p and "features" in p for p in ps)
