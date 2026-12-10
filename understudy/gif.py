"""W11 (part): any step-through animation in a built book → a GIF to share, drawn by the page itself.

  us gif <book>/<page.html> "<css selector of a .seq or .frames>" <out.gif> [--width 480] [--dark]

The browser opens the page, steps the stepper from first to last frame (Next button), screenshots the box at each
step, and Pillow joins them (2.2 s per step, last step held longer), optimised to stay small for chat apps.
"""
import io, sys
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent


def main():
    page, sel, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    width = int(sys.argv[sys.argv.index("--width") + 1]) if "--width" in sys.argv else 480
    frames = []
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        ctx = b.new_context(viewport={"width": width, "height": 900}, device_scale_factor=1,
                            color_scheme="dark" if "--dark" in sys.argv else "light", reduced_motion="reduce")
        pg = ctx.new_page()
        pg.goto((ROOT / "site" / page).as_uri()); pg.wait_for_timeout(400)
        box = pg.locator(sel).first
        box.scroll_into_view_if_needed()
        pg.add_style_tag(content=".seq-ctl, .frames-ctl { display: none !important; }")   # a GIF has no buttons
        nxt = box.locator(".next")
        for _ in range(60):
            frames.append(Image.open(io.BytesIO(box.screenshot())).convert("RGB"))
            if nxt.count() == 0 or nxt.evaluate("b => b.disabled"):
                break
            nxt.evaluate("b => b.click()"); pg.wait_for_timeout(150)
        b.close()
    pal = [f.quantize(colors=64, method=Image.Quantize.MEDIANCUT) for f in frames]
    durations = [2200] * (len(pal) - 1) + [4000]
    out.parent.mkdir(parents=True, exist_ok=True)
    pal[0].save(out, save_all=True, append_images=pal[1:], duration=durations, loop=0, optimize=True, disposal=2)
    print(f"gif: {out} ({len(frames)} frames, {out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
