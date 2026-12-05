#!/usr/bin/env python3
"""Measure every bar in the deck against the number printed beside it.

    python3 presentation/check_bars.py

Each bar element carries data-label (the text shown next to it) and data-full (the value that
fills the whole track). This script opens the deck at 1920x1080 and 1280x720, shows every slide
fully built, waits for the animations, and compares rendered bar width / track width with
label / full. It fails if any bar is off by more than 0.5% of its track.

Needs Playwright for Python and a Chrome or Chromium it can launch. Nothing is written to disk.
"""
import functools
import http.server
import os
import re
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
SIZES = [(1920, 1080), (1280, 720)]
TOLERANCE = 0.005

READ = """() => Array.from(document.querySelectorAll('.slide.active [data-full]')).map(el => {
  const bar = el.getBoundingClientRect(), track = el.parentElement.getBoundingClientRect();
  const row = el.parentElement.previousElementSibling;
  return {label: el.dataset.label, full: parseFloat(el.dataset.full), bar: bar.width, track: track.width,
          left: bar.left - track.left, row: row ? Array.from(row.childNodes).filter(n => n.nodeType === 3).map(n => n.textContent).join('').trim() : ''};
})"""


def number(label):
    match = re.search(r"-?[\d,]*\.?\d+", label)
    return float(match.group(0).replace(",", "")) if match else None


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    handler = functools.partial(Quiet, directory=HERE)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def main():
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("check_bars.py needs Playwright: pip install playwright")
    server = serve()
    url = "http://127.0.0.1:%d/index.html" % server.server_address[1]
    rows, bad = [], 0
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome")
        except Exception:
            browser = p.chromium.launch()
        for width, height in SIZES:
            page = browser.new_page(viewport={"width": width, "height": height})
            page.goto(url)
            page.wait_for_timeout(500)
            for index in range(page.evaluate("VB.count")):
                page.evaluate("VB.show(%d, true)" % index)
                page.wait_for_timeout(2600)
                slide = page.evaluate("document.querySelector('.slide.active').id")
                for item in page.evaluate(READ):
                    value = number(item["label"])
                    expected = value / item["full"] if value is not None and item["full"] else None
                    measured = item["bar"] / item["track"] if item["track"] else None
                    ok = expected is not None and measured is not None and abs(measured - expected) <= TOLERANCE + 1e-9 \
                        and abs(item["left"]) < 0.5
                    bad += not ok
                    rows.append(("%dx%d" % (width, height), "%d %s" % (index + 1, slide), item["row"][:28], item["label"][:12],
                                 "%.4f" % expected if expected is not None else "?",
                                 "%.4f" % measured if measured is not None else "?", "ok" if ok else "FAIL"))
            page.close()
        browser.close()
    server.shutdown()
    head = ("size", "slide", "row", "label", "expected", "measured", "")
    widths = [max(len(str(r[i])) for r in rows + [head]) for i in range(len(head))]
    for r in [head] + rows:
        print("  ".join(str(c).ljust(w) for c, w in zip(r, widths)).rstrip())
    print("\n%d bars measured, %d outside %.1f%% of the track" % (len(rows), bad, TOLERANCE * 100))
    return 1 if bad or not rows else 0


if __name__ == "__main__":
    sys.exit(main())
