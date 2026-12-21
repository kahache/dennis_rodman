"""Integration tests for the development server, using TestClient."""

import pytest
from fastapi.testclient import TestClient

from backend import feats as feats_catalog
from backend.app import app

FEAT_IDS = list(feats_catalog.FEATS)


@pytest.fixture(scope="module")
def client():
    return TestClient(app)


def test_health(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


# ---------------------------------------------------------------------------
# GET /api/feats and /api/feats/{id}
# ---------------------------------------------------------------------------

class TestFeats:
    def test_lists_every_feat(self, client):
        data = client.get("/api/feats").json()
        assert [f["id"] for f in data["feats"]] == FEAT_IDS
        assert data["total"] == len(FEAT_IDS)

    def test_list_does_not_leak_internal_fields(self, client):
        for feat in client.get("/api/feats").json()["feats"]:
            assert "data_file" not in feat

    @pytest.mark.parametrize("feat_id", FEAT_IDS)
    def test_get_one_feat(self, client, feat_id):
        res = client.get(f"/api/feats/{feat_id}")
        assert res.status_code == 200
        assert res.json()["id"] == feat_id
        assert "data_file" not in res.json()

    def test_unknown_feat_returns_404(self, client):
        res = client.get("/api/feats/does_not_exist")
        assert res.status_code == 404
        assert "does_not_exist" in res.json()["detail"]


# ---------------------------------------------------------------------------
# GET /api/feats/{id}/ranking
# ---------------------------------------------------------------------------

class TestRanking:
    @pytest.mark.parametrize("feat_id", FEAT_IDS)
    def test_rodman_is_first_for_every_feat(self, client, feat_id):
        data = client.get(f"/api/feats/{feat_id}/ranking").json()
        assert data["rodman_is_first"] is True
        assert data["rodman_in_ranking"] is True
        assert data["ranking"][0]["player"] == "Dennis Rodman"

    def test_response_shape(self, client):
        data = client.get("/api/feats/season_rpg/ranking").json()
        assert data.keys() == {
            "feat_id", "id", "title", "subtitle", "description", "icon", "unit",
            "decimals", "ranking", "source", "as_of", "scope", "all_time",
            "rodman_in_ranking", "rodman_is_first",
        }
        assert data["ranking"][0].keys() == {
            "rank", "player", "team", "value", "is_rodman", "season",
        }
        assert data["all_time"].keys() == {"scope", "ranking", "rodman_best"}

    def test_feat_that_is_already_all_time_has_no_all_time_block(self, client):
        data = client.get("/api/feats/trb_pct_season/ranking").json()
        assert data["all_time"] is None

    def test_default_returns_at_most_ten(self, client):
        data = client.get("/api/feats/rebounding_titles/ranking").json()
        assert 1 <= len(data["ranking"]) <= 10

    def test_top_n_is_respected(self, client):
        data = client.get("/api/feats/rebounding_titles/ranking?top_n=3").json()
        assert [e["rank"] for e in data["ranking"]] == [1, 2, 3]

    @pytest.mark.parametrize("top_n", ["0", "-1", "26", "999", "abc", "1.5"])
    def test_invalid_top_n_is_rejected(self, client, top_n):
        res = client.get(f"/api/feats/season_rpg/ranking?top_n={top_n}")
        assert res.status_code == 422

    @pytest.mark.parametrize("top_n", [1, 25])
    def test_top_n_bounds_are_accepted(self, client, top_n):
        res = client.get(f"/api/feats/season_rpg/ranking?top_n={top_n}")
        assert res.status_code == 200

    def test_unknown_feat_returns_404(self, client):
        assert client.get("/api/feats/unknown/ranking").status_code == 404


class TestStaticStylePaths:
    """The frontend asks for the '.json' paths, which the static site serves as files."""

    def test_feats_json_matches_feats(self, client):
        assert client.get("/api/feats.json").json() == client.get("/api/feats").json()

    @pytest.mark.parametrize("feat_id", FEAT_IDS)
    def test_ranking_json_matches_ranking(self, client, feat_id):
        assert (client.get(f"/api/feats/{feat_id}/ranking.json").json()
                == client.get(f"/api/feats/{feat_id}/ranking").json())

    def test_unknown_feat_ranking_json_returns_404(self, client):
        assert client.get("/api/feats/unknown/ranking.json").status_code == 404


# ---------------------------------------------------------------------------
# Frontend routes
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("path,content_type", [
    ("/",          "text/html"),
    ("/ranking",   "text/html"),
    ("/timeline",  "text/html"),
    ("/career",    "text/html"),
    ("/method",    "text/html"),
    ("/style.css", "text/css"),
    ("/app.js",    "javascript"),
])
def test_frontend_files_are_served(client, path, content_type):
    res = client.get(path)
    assert res.status_code == 200
    assert content_type in res.headers["content-type"]
    assert res.content
    assert "head:extra" not in res.text


@pytest.mark.parametrize("feat_id", FEAT_IDS)
def test_feat_page_carries_its_id_and_title(client, feat_id):
    res = client.get(f"/feat/{feat_id}")
    assert res.status_code == 200
    assert f'<meta name="feat-id" content="{feat_id}" />' in res.text
    assert feats_catalog.FEATS[feat_id]["title"] in res.text


def test_unknown_feat_page_returns_404(client):
    assert client.get("/feat/chaos_index").status_code == 404


@pytest.mark.parametrize("name", ["site", *FEAT_IDS])
def test_social_card_images_are_served(client, name):
    res = client.get(f"/og/{name}.png")
    assert res.status_code == 200
    assert res.headers["content-type"] == "image/png"
    assert res.content.startswith(b"\x89PNG")


def test_unknown_social_card_returns_404(client):
    assert client.get("/og/nope.png").status_code == 404


def test_unknown_path_returns_404(client):
    assert client.get("/nope").status_code == 404


def test_fonts_are_served(client):
    res = client.get("/fonts/bebas-neue-400.woff2")
    assert res.status_code == 200
    assert res.headers["content-type"] == "font/woff2"
    assert res.content.startswith(b"wOF2")


@pytest.mark.parametrize("name", ["nope.woff2", "OFL-DMMono.txt", "..%2fapp.js"])
def test_other_files_in_the_fonts_route_return_404(client, name):
    assert client.get(f"/fonts/{name}").status_code == 404
