"""Unit tests for the feat catalog."""

import pytest

from backend import feats as feats_catalog
from backend.rankings import DATA_DIR

REQUIRED_KEYS = {"id", "title", "subtitle", "description", "icon", "unit",
                 "decimals", "data_file"}

ALL_FEATS = list(feats_catalog.FEATS.items())


@pytest.mark.parametrize("key,feat", ALL_FEATS)
class TestEachFeat:
    def test_has_exactly_the_required_keys(self, key, feat):
        assert feat.keys() == REQUIRED_KEYS

    def test_id_matches_catalog_key(self, key, feat):
        assert feat["id"] == key

    def test_id_is_safe_in_urls_and_file_names(self, key, feat):
        assert key.replace("_", "").isalnum() and key == key.lower()

    def test_text_fields_are_not_blank(self, key, feat):
        for field in ("title", "subtitle", "description", "icon", "unit"):
            assert feat[field].strip(), f"'{field}' is blank"

    def test_data_file_exists(self, key, feat):
        assert (DATA_DIR / feat["data_file"]).is_file()


def test_every_data_file_belongs_to_a_feat():
    """No orphan data files left behind when a feat is removed."""
    used = {feat["data_file"] for feat in feats_catalog.FEATS.values()}
    on_disk = {path.name for path in DATA_DIR.glob("*.json")}
    assert on_disk == used


def test_get_all_feats_returns_every_feat_without_internal_fields():
    summaries = feats_catalog.get_all_feats()
    assert [s["id"] for s in summaries] == list(feats_catalog.FEATS)
    assert all("data_file" not in s for s in summaries)


def test_get_feat_returns_full_config():
    assert feats_catalog.get_feat("season_rpg")["data_file"] == "season_rpg.json"


@pytest.mark.parametrize("feat_id", ["does_not_exist", ""])
def test_get_feat_returns_none_for_unknown_id(feat_id):
    assert feats_catalog.get_feat(feat_id) is None
