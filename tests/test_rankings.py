"""Tests for ranking logic and for the integrity of the data files."""

import json
from datetime import date

import pytest

from backend import feats as feats_catalog
from backend import rankings

ALL_FEATS = list(feats_catalog.FEATS.values())
FEAT_IDS = [feat["id"] for feat in ALL_FEATS]


def raw_data(feat: dict) -> dict:
    with open(rankings.DATA_DIR / feat["data_file"], encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# rank_entries — pure logic
# ---------------------------------------------------------------------------

class TestRankEntries:
    def test_sorts_by_value_regardless_of_input_order(self):
        entries = [
            {"player": "Dennis Rodman", "value": 523},
            {"player": "Moses Malone", "value": 587},
        ]
        ranked = rankings.rank_entries(entries)
        assert [e["player"] for e in ranked] == ["Moses Malone", "Dennis Rodman"]
        assert [e["rank"] for e in ranked] == [1, 2]

    def test_ties_share_a_rank_and_the_next_rank_is_skipped(self):
        entries = [{"player": p, "value": v}
                   for p, v in [("A", 7), ("B", 4), ("C", 4), ("D", 3)]]
        assert [e["rank"] for e in rankings.rank_entries(entries)] == [1, 2, 2, 4]

    def test_tied_entries_keep_their_file_order(self):
        entries = [{"player": p, "value": 4} for p in ("First", "Second")]
        ranked = rankings.rank_entries(entries)
        assert [e["player"] for e in ranked] == ["First", "Second"]

    def test_is_rodman_comes_from_the_exact_name(self):
        entries = [
            {"player": "Dennis Rodman", "value": 2},
            {"player": "Rodman Smith", "value": 1},
        ]
        flags = [e["is_rodman"] for e in rankings.rank_entries(entries)]
        assert flags == [True, False]

    def test_team_defaults_to_none(self):
        assert rankings.rank_entries([{"player": "X", "value": 1}])[0]["team"] is None

    def test_optional_display_fields_pass_through(self):
        entry = {"player": "X", "value": 1, "season": "1991–92", "seasons": "a, b"}
        ranked = rankings.rank_entries([entry])[0]
        assert ranked["season"] == "1991–92"
        assert ranked["seasons"] == "a, b"

    def test_unknown_fields_are_dropped(self):
        ranked = rankings.rank_entries([{"player": "X", "value": 1, "secret": 1}])[0]
        assert "secret" not in ranked

    def test_does_not_mutate_the_input(self):
        entries = [{"player": "X", "value": 1}]
        rankings.rank_entries(entries)
        assert entries == [{"player": "X", "value": 1}]

    def test_empty_input(self):
        assert rankings.rank_entries([]) == []


# ---------------------------------------------------------------------------
# Data files — shape and provenance
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("feat", ALL_FEATS, ids=FEAT_IDS)
class TestDataFiles:
    def test_declares_source_scope_and_check_date(self, feat):
        data = raw_data(feat)
        assert data["source"].strip()
        assert data["scope"].strip()
        date.fromisoformat(data["as_of"])  # raises if not YYYY-MM-DD

    def test_has_entries(self, feat):
        assert len(raw_data(feat)["ranking"]) >= 5

    def test_entries_have_player_team_and_a_positive_number(self, feat):
        for entry in raw_data(feat)["ranking"]:
            assert entry["player"].strip()
            assert entry["team"].strip()
            assert isinstance(entry["value"], (int, float))
            assert not isinstance(entry["value"], bool)
            assert entry["value"] > 0

    def test_values_fit_the_feat_decimals(self, feat):
        for entry in raw_data(feat)["ranking"]:
            assert round(entry["value"], feat["decimals"]) == entry["value"]

    def test_no_duplicate_entries(self, feat):
        seen = [(e["player"], e.get("season") or e.get("seasons"))
                for e in raw_data(feat)["ranking"]]
        assert len(seen) == len(set(seen))

    def test_is_rodman_is_not_stored_in_the_file(self, feat):
        """The flag is derived from the name, so it cannot disagree with it."""
        assert all("is_rodman" not in e for e in raw_data(feat)["ranking"])


# ---------------------------------------------------------------------------
# The product promise: Rodman is #1 by value, with no tie at the top
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("feat", ALL_FEATS, ids=FEAT_IDS)
def test_rodman_holds_the_highest_value_outright(feat):
    entries = raw_data(feat)["ranking"]
    best = max(e["value"] for e in entries)
    holders = [e["player"] for e in entries if e["value"] == best]
    assert set(holders) == {rankings.RODMAN}, (
        f"'{feat['id']}': top value {best} is held by {holders}. "
        "Re-scope the feat or remove it; do not reorder the file."
    )


# ---------------------------------------------------------------------------
# load_ranking
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("feat", ALL_FEATS, ids=FEAT_IDS)
class TestLoadRanking:
    def test_first_entry_is_rodman_with_rank_one(self, feat):
        first = rankings.load_ranking(feat)["ranking"][0]
        assert first["rank"] == 1
        assert first["is_rodman"] is True

    def test_is_sorted_by_value_descending(self, feat):
        values = [e["value"] for e in rankings.load_ranking(feat, top_n=25)["ranking"]]
        assert values == sorted(values, reverse=True)

    def test_top_n_limits_the_result(self, feat):
        assert len(rankings.load_ranking(feat, top_n=3)["ranking"]) == 3

    def test_returns_provenance(self, feat):
        result = rankings.load_ranking(feat)
        data = raw_data(feat)
        assert (result["source"], result["as_of"], result["scope"]) == (
            data["source"], data["as_of"], data["scope"])
