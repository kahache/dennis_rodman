"""
feats.py — Catalog of Dennis Rodman historic feats.

Rule: a feat belongs here only if Rodman is #1 *by value* in its data file,
within the scope that file declares. tests/test_rankings.py enforces it.
"""

FEATS: dict[str, dict] = {
    "trb_pct_season": {
        "id": "trb_pct_season",
        "title": "Highest Rebound Rate in a Season",
        "subtitle": "Best single-season total rebound percentage, all-time",
        "description": (
            "In 1994–95 Rodman grabbed an estimated 29.7% of every available "
            "rebound while he was on the floor. Nobody else has reached 27%."
        ),
        "icon": "🧲",
        "unit": "% of available rebounds",
        "decimals": 2,
        "data_file": "trb_pct_season.json",
    },
    "rebounding_titles": {
        "id": "rebounding_titles",
        "title": "Most Rebounding Titles",
        "subtitle": "Players with the most NBA rebounding crowns since 1973–74",
        "description": (
            "Rodman led the league in rebounds per game seven times. Since "
            "Wilt Chamberlain retired, nobody has won more."
        ),
        "icon": "👑",
        "unit": "rebounding titles",
        "decimals": 0,
        "data_file": "rebounding_titles.json",
    },
    "consecutive_titles": {
        "id": "consecutive_titles",
        "title": "Most Consecutive Rebounding Titles",
        "subtitle": "Longest streaks of consecutive NBA rebounding crowns, all-time",
        "description": (
            "Seven straight, from 1991–92 to 1997–98. No player in NBA history "
            "has a longer streak; Moses Malone is next with five."
        ),
        "icon": "🔗",
        "unit": "consecutive titles",
        "decimals": 0,
        "data_file": "consecutive_titles.json",
    },
    "season_rpg": {
        "id": "season_rpg",
        "title": "Highest Single-Season RPG",
        "subtitle": "Best rebounds-per-game averages since 1979–80",
        "description": (
            "In 1991–92, Rodman averaged 18.7 rebounds per game. The five "
            "best averages since 1979–80 are all his."
        ),
        "icon": "📈",
        "unit": "rebounds per game",
        "decimals": 1,
        "data_file": "season_rpg.json",
    },
    "orb_pct_season": {
        "id": "orb_pct_season",
        "title": "Highest Offensive Rebound Rate in a Season",
        "subtitle": "Best single-season offensive rebound percentage, all-time",
        "description": (
            "In 1994–95 Rodman collected an estimated 20.8% of his own team's "
            "misses while he was on the floor, the best mark on record."
        ),
        "icon": "♻️",
        "unit": "% of available offensive rebounds",
        "decimals": 2,
        "data_file": "orb_pct_season.json",
    },
    "offensive_rebounds_season": {
        "id": "offensive_rebounds_season",
        "title": "Most Offensive Rebounds in a Season",
        "subtitle": "Single-season leaders since 1982–83",
        "description": (
            "Rodman grabbed 523 offensive rebounds in 1991–92. Only Moses "
            "Malone's 1978–82 peak ranks higher, and nobody has matched it since."
        ),
        "icon": "💥",
        "unit": "offensive rebounds",
        "decimals": 0,
        "data_file": "offensive_rebounds_season.json",
    },
}

_INTERNAL_FIELDS = {"data_file"}


def public_view(feat: dict) -> dict:
    """Return a feat without the fields that only the backend needs."""
    return {k: v for k, v in feat.items() if k not in _INTERNAL_FIELDS}


def get_all_feats() -> list[dict]:
    """Return every feat, public fields only."""
    return [public_view(f) for f in FEATS.values()]


def get_feat(feat_id: str) -> dict | None:
    """Return full feat config or None if not found."""
    return FEATS.get(feat_id)
