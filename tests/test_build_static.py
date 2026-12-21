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
    build_static.build(target, site_url=SITE, analytics=True)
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


def test_analytics_script_only_when_enabled(dist, tmp_path):
    assert "/_vercel/insights/script.js" in read(dist / "index.html")
    build_static.build(tmp_path / "dist", analytics=False)
    assert "_vercel" not in read(tmp_path / "dist" / "index.html")


def test_internal_links_point_to_files_that_exist(dist):
    """Clean URLs: /career is career.html, /feat/x is feat/x.html."""
    for page in dist.rglob("*.html"):
        for href in re.findall(r'(?:href|src)="(/[^"#?]*)"', read(page)):
            if href.startswith("/_vercel/"):
                continue
            target = dist / href.lstrip("/")
            candidates = [target, target.with_suffix(".html"), target / "index.html"]
            assert any(c.is_file() for c in candidates), f"{page.name}: {href}"


def test_build_replaces_a_previous_build(tmp_path):
    target = tmp_path / "dist"
    target.mkdir()
    (target / "stale.txt").write_text("old")
    build_static.build(target)
    assert not (target / "stale.txt").exists()


@pytest.mark.parametrize("env,expected", [
    ({"SITE_URL": "https://a.test"}, "https://a.test"),
    ({"VERCEL_PROJECT_PRODUCTION_URL": "b.vercel.app"}, "https://b.vercel.app"),
    ({"SITE_URL": "https://a.test", "VERCEL_PROJECT_PRODUCTION_URL": "b.vercel.app"}, "https://a.test"),
    ({}, ""),
])
def test_site_url_from_env(env, expected):
    assert build_static.site_url_from_env(env) == expected
