"""W12: the engines as MCP tools, for Claude apps outside Claude Code (desktop, and any MCP client).

Run: `python -m understudy.mcp_server` (stdio). Claude Desktop config:
  {"mcpServers": {"understudy": {"command": "python", "args": ["-m", "understudy.mcp_server"],
                                 "cwd": "C:/path/to/understudy"}}}
Every tool returns a short text report (one line per stage), never page contents or images.
"""
import subprocess, sys
from pathlib import Path
from mcp.server.mcpserver import MCPServer

ROOT = Path(__file__).resolve().parent.parent
server = MCPServer("understudy", instructions=(
    "Engines for Understudy books (offline, AI-free study sites). Books live in books/<book>/. "
    "Write chapter sources with your own file tools, then use these tools to run programs, build, and check. "
    "Read plugin/skills/write-section/SKILL.md for the source syntax before writing."))


def _us(*args, timeout=900):
    r = subprocess.run([sys.executable, "-m", "understudy.cli", *args], cwd=ROOT, capture_output=True,
                       text=True, encoding="utf-8", errors="replace", timeout=timeout)
    out = (r.stdout.strip() or r.stderr.strip())[-6000:]
    return out or "(no output)"


def _safe(name):
    if not name or any(c in name for c in "/\\.:") or not (ROOT / "books" / name).is_dir():
        raise ValueError(f"unknown book '{name}'")
    return name


@server.tool(description="List the books in this Understudy repository.")
def list_books() -> str:
    return "\n".join(sorted(p.name for p in (ROOT / "books").iterdir() if (p / "book.toml").exists()))


@server.tool(description="Write a chapter's programs (programs.txt), run what changed, build, and report this chapter's runs, warnings, uncommon words and outline problems. chapter is like 'ch5'.")
def chapter(book: str, chapter: str, view: bool = False) -> str:
    return _us("chapter", _safe(book), chapter, *(["--view"] if view else []))


@server.tool(description="Build a book into site/<book>/ and run every build check (one line).")
def build(book: str) -> str:
    return _us("build", _safe(book))


@server.tool(description="Run a book's real programs (cached by hash) and report one line.")
def run(book: str) -> str:
    return _us("run", _safe(book))


@server.tool(description="Show real output of given run ids (space-separated), trimmed.")
def show_runs(book: str, ids: str) -> str:
    return _us("showrun", _safe(book), *ids.split())


@server.tool(description="Open every page at phone and laptop widths, light and dark, and report layout problems.")
def view(book: str) -> str:
    return _us("view", _safe(book))


@server.tool(description="List uncommon words the book uses that it never explains.")
def words(book: str) -> str:
    _us("words", _safe(book))
    return (ROOT / "plainword-report.txt").read_text(encoding="utf-8")[:6000]


@server.tool(description="Pack a built book as an offline zip (site/<book>.zip) and return its path.")
def zip_book(book: str) -> str:
    return _us("zip", _safe(book))


if __name__ == "__main__":
    server.run("stdio")
