"""`us` command: one entry point for every engine.

  us all <book>          run, build, plain-word report, PDFs, viewport check, click-through
  us run <book> [ids]    real output (cached)          us build <book>     site + checks
  us view <book>         viewport checks               us smoke <book>     click-through
  us pdf <page> <out>    print a page to PDF           us words <book>     plain-word report
  us cost start|stop|report <book> [what]   what writing cost (W5)
  us zip <book>          one zip that works offline from a folder
  us chapter <book> <chN> [--view]   write programs, run, build, report this chapter (W13)
  us outline <book> <chN> [--draft]  check the prose against the chapter outline, or draft one
  us gif <book>/<page> "<selector>" <out.gif>   a stepper as a shareable GIF
  us lint <book> [chN]   mechanical faults reader attacks keep finding (free)
  us text <book> <chN> [sec]   the page as plain text, for reviewers (code, real output, folds open)
  us score <book> <findings>   computed reader score from verified findings (8 = 1 weighted stop per 1,000 words)
  us vocab <book> <word…>      where the reader first met a word, and whether it was explained
  us brief <book> <chN> <sec> beginner|expert   the review prompt, filled the same way every time
  us printcheck <book>   what the browser would print: clipped code, unbreakable boxes, too-wide pages
  us recap <book> <chN>  what a chapter left the reader with (terms, code names, story, final project): the next writer reads this
  us shot …  us showrun …  us usage
"""
import runpy, sys

COMMANDS = {"all": "all", "run": "run", "build": "build", "view": "view", "smoke": "smoke", "pdf": "pdf",
            "words": "plainword", "shot": "shot", "showrun": "showrun", "usage": "usage", "cost": "cost", "zip": "pack", "chapter": "chapter", "outline": "outline", "gif": "gif", "lint": "lint", "text": "text", "score": "score", "vocab": "vocab", "brief": "brief", "printcheck": "printcheck", "recap": "recap"}


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        print(__doc__.strip()); sys.exit(0 if len(sys.argv) < 2 else 2)
    mod = COMMANDS[sys.argv[1]]
    sys.argv = [f"us {sys.argv[1]}"] + sys.argv[2:]
    runpy.run_module(f"understudy.{mod}", run_name="__main__")


if __name__ == "__main__":
    main()
