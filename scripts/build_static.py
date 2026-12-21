"""
build_static.py — Writes the deployable static site to dist/.

Uses only the standard library and the backend package, so the host's build
step needs nothing but Python:

    python scripts/build_static.py

Environment (both optional):
    SITE_URL   Public URL of the site, e.g. https://example.com. Needed for
               social cards; on Vercel it is taken from the production URL.
    VERCEL     Set by Vercel. Turns on its cookieless Web Analytics script.
"""

import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend import feats as feats_catalog  # noqa: E402
from backend import pages                   # noqa: E402

ANALYTICS_SNIPPET = (
    "<script>window.va = window.va || function () "
    "{ (window.vaq = window.vaq || []).push(arguments); };</script>\n  "
    '<script defer src="/_vercel/insights/script.js"></script>'
)


def site_url_from_env(env=os.environ) -> str:
    if env.get("SITE_URL"):
        return env["SITE_URL"]
    host = env.get("VERCEL_PROJECT_PRODUCTION_URL")
    return f"https://{host}" if host else ""


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def _write_json(path: Path, payload: dict) -> None:
    _write(path, json.dumps(payload, ensure_ascii=False))


def build(dist: Path, site_url: str = "", analytics: bool = False) -> None:
    if dist.exists():
        shutil.rmtree(dist)
    extra_head = ANALYTICS_SNIPPET if analytics else ""

    for filename in pages.PAGES.values():
        _write(dist / filename, pages.render_page(filename, site_url, extra_head))
    for asset in pages.ASSETS:
        shutil.copy2(pages.FRONTEND_DIR / asset, dist / asset)
    og_dir = pages.FRONTEND_DIR / "og"
    if og_dir.is_dir():
        shutil.copytree(og_dir, dist / "og")

    _write_json(dist / "api" / "feats.json", pages.feats_payload())
    for feat in feats_catalog.FEATS.values():
        _write_json(dist / "api" / "feats" / feat["id"] / "ranking.json",
                    pages.ranking_payload(feat))
        _write(dist / "feat" / f"{feat['id']}.html",
               pages.render_feat_page(feat, site_url, extra_head))


if __name__ == "__main__":
    target = ROOT / "dist"
    build(target, site_url_from_env(), analytics=bool(os.environ.get("VERCEL")))
    print(f"Built {sum(1 for p in target.rglob('*') if p.is_file())} files in {target}")
