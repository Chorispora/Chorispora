#!/usr/bin/env python3
"""Fetch the ghfind strip card and redraw it in the profile's own style (assets/ghfind.svg).

Stdlib only, so it runs as-is in GitHub Actions.
"""
import base64
import html
import pathlib
import re
import sys
import urllib.request

USER = "chorispora"
SRC = f"https://ghfind.com/api/card/mini/{USER}?variant=strip&theme=dark"
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "ghfind.svg"
FONT = ROOT / "assets" / "fonts" / "DepartureMono-Regular.woff2"

BG, LINE, DIM, MID, FG, PURPLE = "#050505", "#2C2B2A", "#5A5856", "#9A9794", "#ECEAE6", "#A98BFF"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "chorispora-profile-card"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


def texts(svg):
    """Return the card's <text> contents in document order."""
    return [html.unescape(re.sub(r"<[^>]+>", "", t)).strip()
            for t in re.findall(r"<text\b[^>]*>(.*?)</text>", svg, re.S)]


def esc(s):
    return html.escape(s, quote=False)


def build(src_svg):
    t = texts(src_svg)
    # order on the strip card: @user, Lv, top line, title, ghfind.com, languages
    if len(t) < 6 or not t[0].startswith("@") or not t[1].lower().startswith("lv"):
        raise SystemExit(f"unexpected card layout: {t!r}")
    user, level, rank, title, _brand, langs = t[:6]
    m = re.search(r'<image[^>]+href="(data:image/[^"]+)"', src_svg)
    avatar = m.group(1) if m else None
    font = base64.b64encode(FONT.read_bytes()).decode()

    av = ""
    if avatar:
        av = f"""
  <defs>
    <clipPath id="av"><circle cx="34" cy="34" r="15"/></clipPath>
    <filter id="mono"><feColorMatrix type="saturate" values="0"/></filter>
  </defs>
  <image href="{avatar}" x="19" y="19" width="30" height="30" clip-path="url(#av)" filter="url(#mono)" preserveAspectRatio="xMidYMid slice"/>
  <circle cx="34" cy="34" r="15.5" fill="none" stroke="{DIM}"/>"""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="420" height="88" viewBox="0 0 420 88" role="img" aria-label="{esc(user)} — {esc(level)} {esc(title)} · ghfind.com">
  <title>{esc(user)} — {esc(level)} {esc(title)} · ghfind.com</title>
  <style>
    @font-face {{ font-family: 'Departure Mono'; src: url(data:font/woff2;base64,{font}) format('woff2'); }}
    text {{ font-family: 'Departure Mono', 'SF Mono', Menlo, Consolas, monospace; }}
  </style>
  <rect x="0.5" y="0.5" width="419" height="87" fill="{BG}" stroke="{LINE}"/>{av}
  <text x="60" y="31" font-size="11" fill="{FG}" letter-spacing="0.5">{esc(user)}</text>
  <text x="60" y="47" font-size="11" fill="{DIM}">{esc(rank.lower())}</text>
  <text x="404" y="35" font-size="22" fill="{FG}" text-anchor="end">{esc(level.upper())}</text>
  <text x="404" y="50" font-size="11" fill="{PURPLE}" text-anchor="end" letter-spacing="0.5">{esc(title.lower())}</text>
  <line x1="16" y1="60.5" x2="404" y2="60.5" stroke="{LINE}" stroke-dasharray="2 3"/>
  <text x="16" y="77" font-size="11" fill="{MID}">ghfind.com</text>
  <text x="404" y="77" font-size="11" fill="{DIM}" text-anchor="end">{esc(langs.lower())}</text>
</svg>
"""


def main():
    new = build(fetch(SRC))
    old = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
    if new == old:
        print("unchanged")
        return
    OUT.write_text(new, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(new) // 1024} KB)")


if __name__ == "__main__":
    sys.exit(main())
