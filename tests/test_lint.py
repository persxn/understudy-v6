import shutil
from pathlib import Path

from understudy import lint

ROOT = Path(__file__).resolve().parent.parent


def make(md):
    d = ROOT / "books" / "_linttest"
    d.mkdir(parents=True, exist_ok=True)
    (d / "book.toml").write_text('title = "t"\nchapters = ["ch1"]\n', encoding="utf-8")
    (d / "ch1.md").write_text(md, encoding="utf-8")
    return d


def codes(md):
    d = make(md)
    try:
        return [c for _, c, _ in lint.lint("_linttest", "ch1")["ch1"]]
    finally:
        shutil.rmtree(d)


HEAD = "+++\nnum = 1\ntitle = \"T\"\n+++\n\n## 1.1 First\n{id=a teaches=hash time=10}\n\n"


def test_count_power_absolute_acronym():
    c = codes(HEAD + "Three things to read:\n\n- one\n- two\n\nIt is {= 2^8 =} in all. Nobody can do it. CSRF is common.\n")
    assert "COUNT" in c and "POWER" in c and "ABSOLUTE" in c and "ACRONYM" in c


def test_explained_acronym_and_good_count_pass():
    c = codes(HEAD + "Two things:\n\n- one\n  goes on\n- two\n\n**CSRF** (cross-site request forgery) is an attack.\n")
    assert "COUNT" not in c and "ACRONYM" not in c


def test_shell_and_wide():
    c = codes(HEAD + "Run `registry.addInterceptor(x).addPathPatterns(\"/orders/**\")` now.\n\n```\nKEY=1 java -jar a.jar\n```\n")
    assert "WIDE" in c and "SHELL" in c
