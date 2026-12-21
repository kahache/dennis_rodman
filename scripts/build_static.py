"""
build_static.py — Writes the site as plain files to dist/.

The project is meant to be run locally with the development server. This
script is for anyone who prefers to host it as static files: the result
needs no Python at all. It uses only the standard library:

    python scripts/build_static.py

Set SITE_URL (e.g. https://example.com) to get absolute URLs in the
social-card tags; without it those tags are left out.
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



def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def _write_json(path: Path, payload: dict) -> None:
    _write(path, json.dumps(payload, ensure_ascii=False))


def build(dist: Path, site_url: str = "") -> None:
    if dist.exists():
        shutil.rmtree(dist)

    for filename in pages.PAGES.values():
        _write(dist / filename, pages.render_page(filename, site_url))
    for asset in pages.ASSETS:
        shutil.copy2(pages.FRONTEND_DIR / asset, dist / asset)
    for folder in pages.ASSET_DIRS:
        shutil.copytree(pages.FRONTEND_DIR / folder, dist / folder)

    _write_json(dist / "api" / "feats.json", pages.feats_payload())
    for feat in feats_catalog.FEATS.values():
        _write_json(dist / "api" / "feats" / feat["id"] / "ranking.json",
                    pages.ranking_payload(feat))
        _write(dist / "feat" / f"{feat['id']}.html",
               pages.render_feat_page(feat, site_url))


if __name__ == "__main__":
    target = ROOT / "dist"
    build(target, os.environ.get("SITE_URL", ""))
    print(f"Built {sum(1 for p in target.rglob('*') if p.is_file())} files in {target}")
