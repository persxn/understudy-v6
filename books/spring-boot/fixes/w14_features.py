"""W14: code shown before its language feature is taught.
book.toml:  [features] name = "regex" ; assumed_features = [...]
section {…}: code=feat1,feat2  (this section teaches these features)   code_glosses=feat (used early, glossed in words)
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
B = ROOT / "understudy" / "build.py"
s = B.read_text(encoding="utf-8")

def rep(old, new):
    global s
    if s.count(old) != 1:
        raise SystemExit(f"{s.count(old)} matches for {old[:60]!r}")
    s = s.replace(old, new)

rep('''        src = (self.book.dir / p).read_text(encoding="utf-8")''',
    '''        src = (self.book.dir / p).read_text(encoding="utf-8")
        self.check_features(src, p)''')
rep('''    def d_src(self, a, inner):''',
    '''    def check_features(self, src, where):
        """W14: every language feature the shown code uses must be assumed, or taught at or before this section."""
        feats = self.book.meta.get("features", {})
        if not feats:
            return
        known = set(self.book.meta.get("assumed_features", [])) | self.book.features_taught
        for name, rx in feats.items():
            if name not in known and re.search(rx, re.sub(r"//[^\\n]*|/\\*.*?\\*/|\\"(?:\\\\.|[^\\"\\\\])*\\"", " ", src, flags=re.S)):
                problem(f"{self.slug}/{self.cur_section}: code {where} uses '{name}' before any section teaches it "
                        f"(add code={name} to the section that explains it, or code_glosses={name} where it is only glossed)", "warn")
                self.book.features_taught.add(name)   # report each feature once

    def d_src(self, a, inner):
        if a["_pos"] and a["_pos"][0] == "java":
            self.check_features("\\n".join(inner), "(listing)")''')
rep('''            self.book.glossed.update(slug(x) for x in meta.get("glosses", "").split(",") if x)''',
    '''            self.book.glossed.update(slug(x) for x in meta.get("glosses", "").split(",") if x)
            self.book.features_taught.update(x for x in (meta.get("code", "") + "," + meta.get("code_glosses", "")).split(",") if x)''')
rep('''        self.glossed = set()''', '''        self.glossed = set()
        self.features_taught = set()   # W14: language features taught so far''')
B.write_text(s, encoding="utf-8", newline="\n")

T = ROOT / "books" / "spring-boot" / "book.toml"
t = T.read_text(encoding="utf-8")
if "[features]" not in t:
    t += '''assumed_features = ["classes", "loops", "arrays", "strings"]

[features]
exceptions = '\\b(throw|throws|try|catch)\\b'
annotations = '(?m)^\\s*@[A-Z]\\w*'
reflection = '\\b(getDeclaredMethods|getDeclaredConstructors|getAnnotation|invoke|newInstance)\\('
interfaces = '\\b(interface|implements)\\b'
inheritance = '\\bextends\\b|\\bsuper\\('
generics = '\\b[A-Z]\\w*<[\\w?, <>]*>'
records = '\\brecord\\s+[A-Z]\\w*\\s*\\('
lambdas = '->'
threads = '\\b(Thread|AtomicInteger|synchronized|ExecutorService)\\b'
'''
    T.write_text(t, encoding="utf-8", newline="\n")
print("W14 added")
