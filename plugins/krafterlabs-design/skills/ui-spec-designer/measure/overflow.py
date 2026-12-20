#!/usr/bin/env python3
"""Optional check: does preview.html overflow horizontally? Uses a local headless Chromium, no network.

  overflow.py <pack-or-html> [--browser PATH] [--widths 700,1100,1440] [--require]

Loads the preview at each width in the light and dark theme and reports pages whose scroll width is
wider than the window. Exits 0 when clean or when no browser is found (say so in your report), 1 on
overflow, 2 on bad input or, with --require, when no browser is found. Lives in measure/, not
scripts/, because the pack scripts promise to start no processes.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PROBE = ("<script>addEventListener('load',function(){var e=document.documentElement;"
         "e.setAttribute('data-ow',e.scrollWidth>e.clientWidth+1?'overflow '+e.scrollWidth:'ok');});</script>")
NAMES = ("chromium", "chromium-browser", "google-chrome", "google-chrome-stable", "chrome")


def find_browser(explicit=None):
    for c in (explicit, os.environ.get("CHROME_BIN")):
        if c:
            return c if Path(c).exists() else shutil.which(c)
    for n in NAMES:
        if shutil.which(n):
            return shutil.which(n)
    return None


def measure(browser, html, width, theme):
    src = html.replace("</body>", PROBE + "</body>") if "</body>" in html else html + PROBE
    if theme:
        src = src.replace("<html", f'<html data-theme="{theme}"', 1)
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "p.html"
        f.write_text(src, encoding="utf-8")
        r = subprocess.run([browser, "--headless", "--disable-gpu", "--no-sandbox", f"--window-size={width},900",
                            "--virtual-time-budget=3000", "--dump-dom", f.as_uri()],
                           capture_output=True, text=True, timeout=60)
    m = re.search(r'data-ow="([^"]*)"', r.stdout)
    return m.group(1) if m else "no-result"


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("target")
    ap.add_argument("--browser")
    ap.add_argument("--widths", default="700,1100,1440")
    ap.add_argument("--require", action="store_true")
    a = ap.parse_args(argv)
    t = Path(a.target)
    t = t / "preview.html" if t.is_dir() else t
    if not t.is_file():
        print(f"error: {t} not found", file=sys.stderr)
        return 2
    browser = find_browser(a.browser)
    if not browser:
        print("skipped: no local Chromium found (set CHROME_BIN or pass --browser); overflow was not checked")
        return 2 if a.require else 0
    html, bad = t.read_text(encoding="utf-8"), 0
    for w in (int(x) for x in a.widths.split(",")):
        for theme in ("light", "dark"):
            res = measure(browser, html, w, theme)
            ok = res == "ok"
            bad += not ok
            print(f"{'ok  ' if ok else 'FAIL'} {w}px {theme}: {res}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
