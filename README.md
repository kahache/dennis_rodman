# 🐛 Rodman Historic Feats

A tribute site for Dennis Rodman, meant to be run on your own machine. Nothing is loaded from third parties and nothing is tracked. Every feat shown is one where **The Worm ranks #1 by value**, inside a scope the page states openly, with the source of every number.

---

## Project Structure

```
dennis_rodman/
├── backend/
│   ├── app.py              # FastAPI server (how you run the site)
│   ├── pages.py            # Builds pages and JSON (shared by server and static build)
│   ├── feats.py            # Feat catalog
│   ├── rankings.py         # Loads a data file, sorts by value, assigns ranks
│   ├── requirements.txt    # Runtime dependencies
│   └── data/               # One checked snapshot per feat
├── frontend/
│   ├── index.html          # Feat cards
│   ├── ranking.html        # Top 10, scope switch, "Did you know", head-to-head
│   ├── career.html         # RPG by season (SVG chart)
│   ├── timeline.html       # The seven-title streak
│   ├── method.html         # "How we know": rule, sources, what was removed
│   ├── og/                 # Social-card images (generated, committed)
│   ├── fonts/              # Self-hosted fonts (SIL Open Font License)
│   ├── style.css
│   └── app.js
├── scripts/
│   ├── build_static.py     # Optional: writes the site as static files to dist/
│   └── make_og.py          # Regenerates the social-card images
├── tests/
├── requirements-dev.txt
└── pytest.ini
```

---

## Run It Locally

```bash
pip install -r backend/requirements.txt
uvicorn backend.app:app --port 8000 --reload
# open http://localhost:8000
```

## Run Tests

```bash
pip install -r requirements-dev.txt
pytest
```

The tests need no network access. They also run on every push and pull request (`.github/workflows/tests.yml`).

## Optional: Build It as Static Files

The project is meant to be run locally, as above. If you prefer to host it somewhere, this writes the whole site (pages, JSON, fonts, images) to `dist/` as plain files, using only Python's standard library:

```bash
python scripts/build_static.py
```

A test checks that the built JSON equals what the development server returns.

After changing a feat or its data, regenerate the social cards with `python scripts/make_og.py` (needs Chrome or Edge) and commit the images.

---

## The Feats

| Feat | Rodman's record | Scope | Source |
|------|-----------------|-------|--------|
| Highest Rebound Rate in a Season | 29.73% in 1994–95 | All-time (tracked since 1970–71) | Basketball-Reference |
| Most Rebounding Titles | 7 | Since 1973–74 | Wikipedia, Basketball-Reference |
| Most Consecutive Rebounding Titles | 7 straight (1991–92 to 1997–98) | All-time | Wikipedia, Basketball-Reference |
| Highest Single-Season RPG | 18.7 in 1991–92 | Since 1979–80 | Basketball-Reference |
| Highest Offensive Rebound Rate in a Season | 20.83% in 1994–95 | All-time (tracked since 1973–74) | Basketball-Reference |
| Most Offensive Rebounds in a Season | 523 in 1991–92 | Since 1982–83 | Basketball-Reference |

Scopes matter. Where the scope is narrower than all-time, the ranking page has an "All-time" switch that shows the full list and where Rodman really sits in it.

## Data

Each file in `backend/data/` is a snapshot copied by hand from a public source and checked on the date in its `as_of` field. It declares its `source` and `scope`, and an `all_time` block when the scope is narrower than all-time. The order of entries means nothing: rankings are sorted by value, and ties share a rank. Seasons in progress are left out.

To add a feat, add its data file and an entry in `backend/feats.py`. `tests/test_rankings.py` fails if Rodman is not the outright leader — in that case re-scope the feat honestly or leave it out.

The career stats in the head-to-head drawer (`PLAYER_STATS` in `frontend/app.js`) come from each player's Basketball-Reference page, checked 2026-12-21. Team abbreviations were added by hand where the source table does not show them.

## License

Code: MIT (`LICENSE`). Text, data files and images: CC BY-SA 4.0 (`LICENSE-CONTENT.md`). Fonts: SIL Open Font License 1.1 (`frontend/fonts/`). Not affiliated with the NBA, any team or player, or the sources cited.
