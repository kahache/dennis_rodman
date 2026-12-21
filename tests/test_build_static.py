"""The static site must contain the same pages and JSON as the dev server."""

import json
import re

import pytest
from fastapi.testclient import TestClient

from backend import feats as feats_catalog
from backend import pages
from backend.app import app
from scripts import build_static

FEAT_IDS = list(feats_catalog.FEATS)
SITE = "https://example.test"


@pytest.fixture(scope="module")
def dist(tmp_path_factory):
    target = tmp_path_factory.mktemp("site") / "dist"
    build_static.build(target, site_url=SITE)
    return target


@pytest.fixture(scope="module")
def client():
    return TestClient(app)


def read(path):
    return path.read_text(encoding="utf-8")


def test_feats_json_equals_the_api(dist, client):
    assert json.loads(read(dist / "api" / "feats.json")) == client.get("/api/feats.json").json()


@pytest.mark.parametrize("feat_id", FEAT_IDS)
def test_ranking_json_equals_the_api(dist, client, feat_id):
    built = json.loads(read(dist / "api" / "feats" / feat_id / "ranking.json"))
    assert built == client.get(f"/api/feats/{feat_id}/ranking.json").json()


def test_every_page_and_asset_is_written(dist):
    for name in [*pages.PAGES.values(), *pages.ASSETS]:
        assert (dist / name).is_file(), name
    for feat_id in FEAT_IDS:
        assert (dist / "feat" / f"{feat_id}.html").is_file()
        assert (dist / "og" / f"{feat_id}.png").is_file()
    assert (dist / "og" / "site.png").is_file()


def test_no_page_keeps_the_placeholder(dist):
    for page in dist.rglob("*.html"):
        assert "head:extra" not in read(page), page.name


@pytest.mark.parametrize("feat_id", FEAT_IDS)
def test_feat_page_has_its_own_social_card(dist, feat_id):
    html = read(dist / "feat" / f"{feat_id}.html")
    assert f'<meta property="og:url" content="{SITE}/feat/{feat_id}" />' in html
    assert f'<meta property="og:image" content="{SITE}/og/{feat_id}.png" />' in html
    assert f'<meta name="feat-id" content="{feat_id}" />' in html


def test_absolute_urls_are_left_out_when_the_site_url_is_unknown(tmp_path):
    build_static.build(tmp_path / "dist")
    html = read(tmp_path / "dist" / "index.html")
    assert "og:title" in html
    assert "og:image" not in html and "og:url" not in html


def test_internal_links_point_to_files_that_exist(dist):
    """Clean URLs: /career is career.html, /feat/x is feat/x.html."""
    for page in dist.rglob("*.html"):
        for href in re.findall(r'(?:href|src)="(/[^"#?]*)"', read(page)):
            target = dist / href.lstrip("/")
            candidates = [target, target.with_suffix(".html"), target / "index.html"]
            assert any(c.is_file() for c in candidates), f"{page.name}: {href}"


def test_build_replaces_a_previous_build(tmp_path):
    target = tmp_path / "dist"
    target.mkdir()
    (target / "stale.txt").write_text("old")
    build_static.build(target)
    assert not (target / "stale.txt").exists()




# ---------------------------------------------------------------------------
# No inline scripts and nothing loaded from a third party, so the site works
# offline and can be hosted behind a strict Content-Security-Policy.
# ---------------------------------------------------------------------------

ALLOWED_ORIGINS = (
    "https://github.com/",                 # links
    "https://creativecommons.org/",        # links
    "https://example.test",                # the SITE used in this build
)


def test_pages_have_no_inline_scripts_or_event_handlers(dist):
    for page in dist.rglob("*.html"):
        html = read(page)
        for tag in re.findall(r"<script\b[^>]*>", html):
            assert " src=" in tag, f"{page.name}: inline script"
        assert not re.search(r"\son[a-z]+\s*=", html), f"{page.name}: inline event handler"


def test_pages_only_reference_allowed_origins(dist):
    for page in dist.rglob("*.html"):
        for url in re.findall(r'(?:href|src|content)="(https?://[^"]+)"', read(page)):
            assert url.startswith(ALLOWED_ORIGINS), f"{page.name}: {url}"


def test_scripts_are_same_origin(dist):
    for page in dist.rglob("*.html"):
        for src in re.findall(r'<script\b[^>]*\ssrc="([^"]+)"', read(page)):
            assert src.startswith("/") and not src.startswith("//"), f"{page.name}: {src}"


def test_fonts_are_self_hosted(dist):
    css = read(dist / "style.css")
    assert "@import" not in css
    # Inline SVG data URLs name the SVG namespace; nothing may be *loaded* over http(s).
    assert not re.search(r"url\(\s*['\"]?https?:", css)
    fonts = re.findall(r"url\('(/fonts/[^']+)'\)", css)
    assert len(fonts) == 4
    for font in fonts:
        assert (dist / font.lstrip("/")).read_bytes().startswith(b"wOF2"), font
    assert len(list((dist / "fonts").glob("OFL-*.txt"))) == 3
