"""
app.py — Rodman Historic Feats, development server.

This is how the project is meant to be used: run it locally. The optional
static export (scripts/build_static.py) writes the same pages and JSON.

Run from the project root:
    uvicorn backend.app:app --port 8000 --reload
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, HTMLResponse

from . import feats as feats_catalog
from . import pages

app = FastAPI(
    title="Rodman Historic Feats API",
    description="Because The Worm deserves an API.",
    version="3.1.0",
)


def _get_feat_or_404(feat_id: str) -> dict:
    feat = feats_catalog.get_feat(feat_id)
    if feat is None:
        raise HTTPException(status_code=404, detail=f"Feat '{feat_id}' not found.")
    return feat


# ---------------------------------------------------------------------------
# Frontend
# ---------------------------------------------------------------------------

def _page(filename: str):
    def handler():
        return HTMLResponse(pages.render_page(filename))
    return handler


def _file(relative_path: str):
    def handler():
        return FileResponse(pages.FRONTEND_DIR / relative_path)
    return handler


for _route, _filename in pages.PAGES.items():
    app.add_api_route(_route, _page(_filename), include_in_schema=False)

for _asset in pages.ASSETS:
    app.add_api_route(f"/{_asset}", _file(_asset), include_in_schema=False)


@app.get("/feat/{feat_id}", include_in_schema=False, response_class=HTMLResponse)
def feat_page(feat_id: str):
    return pages.render_feat_page(_get_feat_or_404(feat_id))


@app.get("/og/{name}.png", include_in_schema=False)
def og_image(name: str):
    path = pages.FRONTEND_DIR / "og" / f"{name}.png"
    known = name == "site" or feats_catalog.get_feat(name) is not None
    if not known or not path.is_file():
        raise HTTPException(status_code=404)
    return FileResponse(path)


@app.get("/fonts/{name}", include_in_schema=False)
def font(name: str):
    fonts = {p.name: p for p in (pages.FRONTEND_DIR / "fonts").glob("*.woff2")}
    if name not in fonts:
        raise HTTPException(status_code=404)
    return FileResponse(fonts[name], media_type="font/woff2")


# ---------------------------------------------------------------------------
# API — the ".json" paths are the ones the static site serves as files
# ---------------------------------------------------------------------------

@app.get("/api/feats.json", include_in_schema=False)
@app.get("/api/feats", summary="List all historic feats")
def list_feats():
    return pages.feats_payload()


@app.get("/api/feats/{feat_id}", summary="Get feat metadata")
def get_feat_meta(feat_id: str):
    return feats_catalog.public_view(_get_feat_or_404(feat_id))


@app.get("/api/feats/{feat_id}/ranking.json", include_in_schema=False)
@app.get("/api/feats/{feat_id}/ranking", summary="Get top-N ranking for a feat")
def get_ranking(feat_id: str, top_n: int = Query(10, ge=1, le=25)):
    return pages.ranking_payload(_get_feat_or_404(feat_id), top_n=top_n)


@app.get("/api/health", summary="Health check")
def health():
    return {"status": "ok", "message": "The Worm is alive 🐛"}
