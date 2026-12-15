"""
rankings.py — Loads a feat's ranking from its data file.

The data files in data/ are hand-checked snapshots; each one declares its
source, the date it was checked and the scope it covers. The order of the
entries in a file carries no meaning: rankings are always sorted by value.

Ranking entry shape:
  {
    "rank":      int,            # 1-based; ties share a rank (1, 2, 2, 4)
    "player":    str,
    "team":      str | None,
    "value":     int | float,
    "is_rodman": bool,
    "season" / "seasons": str    # optional display field
  }
"""

import json
from functools import lru_cache
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
RODMAN = "Dennis Rodman"


@lru_cache(maxsize=None)
def _load(filename: str) -> dict:
    with open(DATA_DIR / filename, encoding="utf-8") as f:
        return json.load(f)


def rank_entries(entries: list[dict]) -> list[dict]:
    """Sort by value, highest first, and assign ranks. Ties share a rank."""
    ordered = sorted(entries, key=lambda e: e["value"], reverse=True)
    ranked = []
    for position, entry in enumerate(ordered, start=1):
        tied_with_previous = ranked and ranked[-1]["value"] == entry["value"]
        ranked.append({
            "rank":      ranked[-1]["rank"] if tied_with_previous else position,
            "player":    entry["player"],
            "team":      entry.get("team"),
            "value":     entry["value"],
            "is_rodman": entry["player"] == RODMAN,
            **{k: entry[k] for k in ("season", "seasons") if k in entry},
        })
    return ranked


def load_ranking(feat: dict, top_n: int = 10) -> dict:
    """Return the top-N ranking for a feat plus where the data comes from."""
    data = _load(feat["data_file"])
    return {
        "ranking": rank_entries(data["ranking"])[:top_n],
        "source":  data["source"],
        "as_of":   data["as_of"],
        "scope":   data["scope"],
    }
