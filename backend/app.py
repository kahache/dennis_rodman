"""
app.py — Rodman Historic Feats API
FastAPI backend that also serves the static frontend in ../frontend.

Run from the project root:
    uvicorn backend.app:app --port 8000 --reload
"""

from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse

from . import feats as feats_catalog
from . import rankings

FRONTEND_DIR = Path(__file__).parent.parent / "frontend"

app = FastAPI(
    title="Rodman Historic Feats API",
    description="Because The Worm deserves an API.",
    version="3.0.0",
)


# ---------------------------------------------------------------------------
# Frontend — one route per page and asset
# ---------------------------------------------------------------------------

_FRONTEND_ROUTES = {
    "/":          "index.html",
    "/ranking":   "ranking.html",
    "/timeline":  "timeline.html",
    "/career":    "career.html",
    "/style.css": "style.css",
    "/app.js":    "app.js",
}


def _serve(filename: str):
    def handler():
        return FileResponse(FRONTEND_DIR / filename)
    return handler


for _route, _filename in _FRONTEND_ROUTES.items():
    app.add_api_route(_route, _serve(_filename), include_in_schema=False)


# ---------------------------------------------------------------------------
# API routes
# ---------------------------------------------------------------------------

def _get_feat_or_404(feat_id: str) -> dict:
    feat = feats_catalog.get_feat(feat_id)
    if feat is None:
        raise HTTPException(status_code=404, detail=f"Feat '{feat_id}' not found.")
    return feat


@app.get("/api/feats", summary="List all historic feats")
def list_feats():
    all_feats = feats_catalog.get_all_feats()
    return {"feats": all_feats, "total": len(all_feats)}


@app.get("/api/feats/{feat_id}", summary="Get feat metadata")
def get_feat_meta(feat_id: str):
    return feats_catalog.public_view(_get_feat_or_404(feat_id))


@app.get("/api/feats/{feat_id}/ranking", summary="Get top-N ranking for a feat")
def get_ranking(feat_id: str, top_n: int = Query(10, ge=1, le=25)):
    feat = _get_feat_or_404(feat_id)
    result = rankings.load_ranking(feat, top_n=top_n)
    ranking = result["ranking"]
    return {
        **feats_catalog.public_view(feat),
        "feat_id":           feat_id,
        **result,
        "rodman_in_ranking": any(p["is_rodman"] for p in ranking),
        "rodman_is_first":   bool(ranking and ranking[0]["is_rodman"]),
    }


@app.get("/api/health", summary="Health check")
def health():
    return {"status": "ok", "message": "The Worm is alive 🐛"}
