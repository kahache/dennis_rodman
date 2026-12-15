# 🐛 Rodman Historic Feats

A tribute app for Dennis Rodman. Every feat shown is one where **The Worm ranks #1 by value**, within a scope the app states openly.

---

## Project Structure

```
dennis_rodman/
├── backend/
│   ├── app.py              # FastAPI app: API + static frontend
│   ├── feats.py            # Feat catalog
│   ├── rankings.py         # Loads a data file, sorts by value, assigns ranks
│   ├── requirements.txt    # Runtime dependencies
│   └── data/               # One checked snapshot per feat
├── frontend/
│   ├── index.html          # Feat cards
│   ├── ranking.html        # Top 10, "Did you know", head-to-head drawer
│   ├── career.html         # RPG by season (SVG chart)
│   ├── timeline.html       # The seven-title streak
│   ├── style.css
│   └── app.js
├── tests/
│   ├── test_feats.py       # Catalog shape
│   ├── test_rankings.py    # Ranking logic, data integrity, "Rodman is #1"
│   └── test_api.py         # Endpoints, input validation, frontend routes
├── requirements-dev.txt    # Runtime + test dependencies
├── pytest.ini
└── README.md
```

---

## Quick Start

```bash
# 1 — Install dependencies
pip install -r backend/requirements.txt

# 2 — Start the server (from the project root)
uvicorn backend.app:app --port 8000 --reload

# 3 — Open http://localhost:8000
```

---

## Run Tests

```bash
# From the project root
pip install -r requirements-dev.txt
pytest
```

The tests need no network access. They also run on every push and pull request (`.github/workflows/tests.yml`).

---

## The Feats

| Feat | Rodman's record | Scope | Source |
|------|-----------------|-------|--------|
| Most Rebounding Titles | 7 | Since 1973–74 | Wikipedia |
| Highest Single-Season RPG | 18.7 in 1991–92 | League-leading averages since 1979–80 | Wikipedia |
| Most Offensive Rebounds in a Season | 523 in 1991–92 | Since 1982–83 | Basketball-Reference |
| Most Consecutive Rebounding Titles | 7 straight (1991–92 to 1997–98) | All-time | Wikipedia |

Scopes matter. All-time, three Moses Malone seasons (1978–79 to 1981–82) rank above Rodman's 523 offensive rebounds, and Wilt Chamberlain won 11 rebounding titles before 1973. The ranking page shows the scope and the source under each title.

## Data

Each file in `backend/data/` is a snapshot checked by hand on the date in its `as_of` field, and declares its `source` and `scope`. The order of entries in a file means nothing: rankings are sorted by value, and ties share a rank.

To add a feat, add its data file and an entry in `backend/feats.py`. `tests/test_rankings.py` fails if Rodman is not the outright leader — in that case re-scope the feat honestly or leave it out.

The career stats in the head-to-head drawer (`PLAYER_STATS` in `frontend/app.js`) and the "Did you know" anecdotes have **not** been checked against a source yet, except for the rebounding-title counts.
