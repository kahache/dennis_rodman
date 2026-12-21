"""
make_og.py — Renders the social-card images (1200x630 PNG) into frontend/og/.

Run it by hand after changing a feat or its data, then commit the images:

    python scripts/make_og.py

It needs a Chromium-based browser (Chrome, Edge or Chromium). Set BROWSER to
its path if it is not found automatically. The deployed site never runs this
script: the images are committed.
"""

import os
import shutil
import subprocess
import sys
import tempfile
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend import feats as feats_catalog  # noqa: E402
from backend import rankings                # noqa: E402

OUT_DIR = ROOT / "frontend" / "og"
WIDTH, HEIGHT = 1200, 630
FONTS_URI = (ROOT / "frontend" / "fonts").as_uri()

BROWSER_CANDIDATES = [
    "chrome", "google-chrome", "chromium", "chromium-browser", "msedge",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]

TEMPLATE = """<!DOCTYPE html>
<html><head><meta charset="UTF-8">
<style>
  @font-face {{ font-family: 'Bebas Neue'; src: url('{fonts}/bebas-neue-400.woff2'); }}
  @font-face {{ font-family: 'DM Mono'; font-weight: 400; src: url('{fonts}/dm-mono-400.woff2'); }}
  @font-face {{ font-family: 'DM Mono'; font-weight: 500; src: url('{fonts}/dm-mono-500.woff2'); }}
  @font-face {{ font-family: 'Inter Tight'; font-weight: 400 700; src: url('{fonts}/inter-tight-variable.woff2'); }}
  * {{ margin: 0; box-sizing: border-box; }}
  html, body {{ width: {width}px; height: {height}px; }}
  body {{
    background: radial-gradient(ellipse at 20% 0%, rgba(206,17,65,0.35), transparent 60%), #0a0a0a;
    color: #f0f0f0; font-family: 'Inter Tight', sans-serif;
    padding: 64px 72px; display: flex; flex-direction: column; justify-content: space-between;
  }}
  .eyebrow {{ font-family: 'DM Mono', monospace; font-size: 24px; letter-spacing: 0.12em;
              text-transform: uppercase; color: #FFB81C; }}
  .value {{ font-family: 'Bebas Neue', sans-serif; font-size: 200px; line-height: 0.9; color: #FFB81C; }}
  .unit  {{ font-family: 'DM Mono', monospace; font-size: 28px; color: #bbb; margin-top: 4px; }}
  .title {{ font-family: 'Bebas Neue', sans-serif; font-size: {title_size}px; line-height: 1; margin-top: 20px; }}
  .scope {{ font-family: 'DM Mono', monospace; font-size: 26px; color: #FFB81C; margin-top: 10px; }}
  .unit, .scope {{ font-variant-ligatures: none; }}
  .foot  {{ display: flex; justify-content: space-between; align-items: flex-end;
            font-family: 'DM Mono', monospace; font-size: 22px; color: #999; }}
  .foot b {{ color: #f0f0f0; font-weight: 500; }}
</style></head>
<body>
  <div class="eyebrow">{eyebrow}</div>
  <div>
    {hero}
    <div class="title">{title}</div>
    <div class="scope">{scope}</div>
  </div>
  <div class="foot"><span><b>{left}</b></span><span>{right}</span></div>
</body></html>
"""


def find_browser() -> str:
    for candidate in filter(None, [os.environ.get("BROWSER"), *BROWSER_CANDIDATES]):
        found = shutil.which(candidate) or (candidate if Path(candidate).is_file() else None)
        if found:
            return found
    sys.exit("No Chromium-based browser found. Set BROWSER to its path.")


def format_value(value, decimals: int) -> str:
    return f"{value:.{decimals}f}" if decimals else f"{value:,}"


def feat_card(feat: dict) -> str:
    result = rankings.load_ranking(feat, top_n=1)
    top = result["ranking"][0]
    when = top.get("season") or top.get("seasons")
    hero = (f'<div class="value">{escape(format_value(top["value"], feat["decimals"]))}</div>'
            f'<div class="unit">{escape(feat["unit"])} · {escape(when)}</div>')
    return TEMPLATE.format(
        fonts=FONTS_URI,
        width=WIDTH, height=HEIGHT, title_size=76,
        eyebrow="Dennis Rodman · #1",
        hero=hero,
        title=escape(feat["title"]),
        scope=escape(feat["subtitle"]),
        left="Rodman Historic Feats",
        right=f"Source checked {escape(result['as_of'])}",
    )


def site_card() -> str:
    return TEMPLATE.format(
        fonts=FONTS_URI,
        width=WIDTH, height=HEIGHT, title_size=150,
        eyebrow="The rebounding records where The Worm ranks #1",
        hero="",
        title="RODMAN<br>HISTORIC FEATS",
        scope="",
        left=f"{len(feats_catalog.FEATS)} records",
        right="Every number with its source and scope",
    )


def render(browser: str, html: str, target: Path, workdir: Path) -> None:
    page = workdir / f"{target.stem}.html"
    page.write_text(html, encoding="utf-8")
    subprocess.run(
        [browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
         f"--user-data-dir={workdir / 'profile'}",
         f"--window-size={WIDTH},{HEIGHT}", "--virtual-time-budget=5000",
         f"--screenshot={target}", page.as_uri()],
        check=True, capture_output=True, timeout=120,
    )
    if not target.is_file():
        sys.exit(f"The browser did not write {target}")


def main() -> None:
    browser = find_browser()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        workdir = Path(tmp)
        render(browser, site_card(), OUT_DIR / "site.png", workdir)
        for feat in feats_catalog.FEATS.values():
            render(browser, feat_card(feat), OUT_DIR / f"{feat['id']}.png", workdir)
    print(f"Wrote {len(list(OUT_DIR.glob('*.png')))} images to {OUT_DIR}")


if __name__ == "__main__":
    main()
