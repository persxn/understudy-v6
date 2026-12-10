"""Open a URL in a real browser (Edge, headless) so a server sees a browser's genuine request."""
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge")
    try:
        b.new_page().goto(sys.argv[1], timeout=8000)
    except Exception as e:
        print("browser:", str(e).splitlines()[0])
    b.close()
