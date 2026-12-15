"""Integration tests for the FastAPI app, using TestClient (no real server)."""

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
            "decimals", "ranking", "source", "as_of", "scope",
            "rodman_in_ranking", "rodman_is_first",
        }
        assert data["ranking"][0].keys() == {
            "rank", "player", "team", "value", "is_rodman", "season",
        }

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


# ---------------------------------------------------------------------------
# Frontend routes
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("path,content_type", [
    ("/",          "text/html"),
    ("/ranking",   "text/html"),
    ("/timeline",  "text/html"),
    ("/career",    "text/html"),
    ("/style.css", "text/css"),
    ("/app.js",    "javascript"),
])
def test_frontend_files_are_served(client, path, content_type):
    res = client.get(path)
    assert res.status_code == 200
    assert content_type in res.headers["content-type"]
    assert res.content


def test_unknown_path_returns_404(client):
    assert client.get("/nope").status_code == 404
