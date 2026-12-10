"""Wire the new library page into the builder: each book writes shelf.json; site/index.html comes from understudy.shelf."""
from pathlib import Path

B = Path(__file__).resolve().parents[3] / "understudy" / "build.py"
s = B.read_text(encoding="utf-8")
start = s.index("    # shelf, manifest, service worker")
end = s.index('    (SITE / "manifest.webmanifest")')
new = '''    # library page (loading screen -> graph of books and chapters), manifest, service worker
    from understudy import shelf
    (out / "shelf.json").write_text(json.dumps(shelf.summary(book, chapters, rendered, graph), ensure_ascii=False), encoding="utf-8")
    (SITE / "index.html").write_text(shelf.page(SITE), encoding="utf-8")
'''
s = s[:start] + new + s[end:]
B.write_text(s, encoding="utf-8", newline="\n")
print("build.py: library page wired")
