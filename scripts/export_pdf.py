#!/usr/bin/env python3
"""Export docs/index.html to print-ready pdf/Messy-Jobs-FA.pdf via Playwright + Chrome."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
HTML_FILE = ROOT / "docs" / "index.html"
OUT_PDF = ROOT / "pdf" / "Messy-Jobs-FA.pdf"
CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
]


def find_chrome():
    for path in CHROME_CANDIDATES:
        if Path(path).exists():
            return path
    return None


def main():
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    exe = find_chrome()
    with sync_playwright() as p:
        launch_args = {"headless": True, "args": ["--disable-gpu", "--no-sandbox"]}
        if exe:
            launch_args["executable_path"] = exe
        browser = p.chromium.launch(**launch_args)
        page = browser.new_page(viewport={"width": 900, "height": 1100})
        page.goto(HTML_FILE.as_uri(), wait_until="networkidle")
        page.wait_for_function("() => window.__BOOK_READY__ === true", timeout=30000)
        page.wait_for_timeout(400)
        page.evaluate("() => document.fonts.ready")
        page.emulate_media(media="print")
        page.wait_for_timeout(300)
        page.pdf(
            path=str(OUT_PDF),
            width="8.5in",
            height="11in",
            print_background=True,
            prefer_css_page_size=True,
            margin={"top": "0in", "right": "0in", "bottom": "0in", "left": "0in"},
        )
        pages = page.evaluate("() => window.__BOOK_PAGE_COUNT__")
        browser.close()
    print(f"Exported {OUT_PDF} ({pages} pages, {OUT_PDF.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
