"""
pages.py — Builds the HTML pages and API payloads.

Both the FastAPI app (development) and scripts/build_static.py (the static
site that gets deployed) go through this module, so they cannot drift apart.
"""

from html import escape
from pathlib import Path

from . import feats as feats_catalog
from . import rankings

FRONTEND_DIR = Path(__file__).parent.parent / "frontend"

SITE_NAME = "Rodman Historic Feats"

# Page route -> source file. Assets are copied as they are.
PAGES = {
    "/":         "index.html",
    "/ranking":  "ranking.html",
    "/timeline": "timeline.html",
    "/career":   "career.html",
    "/method":   "method.html",
}
ASSETS = ["style.css", "app.js"]

_HEAD_MARKER = "<!-- head:extra -->"


# ---------------------------------------------------------------------------
# API payloads
# ---------------------------------------------------------------------------

def feats_payload() -> dict:
    all_feats = feats_catalog.get_all_feats()
    return {"feats": all_feats, "total": len(all_feats)}


def ranking_payload(feat: dict, top_n: int = 10) -> dict:
    result = rankings.load_ranking(feat, top_n=top_n)
    ranking = result["ranking"]
    return {
        **feats_catalog.public_view(feat),
        "feat_id":           feat["id"],
        **result,
        "rodman_in_ranking": any(p["is_rodman"] for p in ranking),
        "rodman_is_first":   bool(ranking and ranking[0]["is_rodman"]),
    }


# ---------------------------------------------------------------------------
# HTML
# ---------------------------------------------------------------------------

def _meta(title: str, description: str, site_url: str, path: str, image: str) -> str:
    """Social-card tags. Absolute URLs are only emitted when the site URL is known."""
    tags = [
        f'<meta name="description" content="{escape(description)}" />',
        f'<meta property="og:site_name" content="{escape(SITE_NAME)}" />',
        '<meta property="og:type" content="website" />',
        f'<meta property="og:title" content="{escape(title)}" />',
        f'<meta property="og:description" content="{escape(description)}" />',
        '<meta name="twitter:card" content="summary_large_image" />',
    ]
    if site_url:
        base = site_url.rstrip("/")
        tags += [
            f'<meta property="og:url" content="{escape(base + path)}" />',
            f'<meta property="og:image" content="{escape(base + image)}" />',
            '<meta property="og:image:width" content="1200" />',
            '<meta property="og:image:height" content="630" />',
        ]
    return "\n  ".join(tags)


def _inject(html: str, extra_head: str) -> str:
    if _HEAD_MARKER not in html:
        raise ValueError(f"page has no '{_HEAD_MARKER}' marker")
    return html.replace(_HEAD_MARKER, extra_head)


def render_page(filename: str, site_url: str = "", extra_head: str = "") -> str:
    """A regular page with the site-wide social card."""
    html = (FRONTEND_DIR / filename).read_text(encoding="utf-8")
    route = next(route for route, name in PAGES.items() if name == filename)
    meta = _meta(
        title=SITE_NAME,
        description="The rebounding records where Dennis Rodman ranks #1, "
                    "with the source and scope of every number.",
        site_url=site_url, path=route, image="/og/site.png",
    )
    return _inject(html, "\n  ".join(filter(None, [meta, extra_head])))


def render_feat_page(feat: dict, site_url: str = "", extra_head: str = "") -> str:
    """The ranking page for one feat, with its own title and social card."""
    html = (FRONTEND_DIR / "ranking.html").read_text(encoding="utf-8")
    title = f"{feat['title']} — {SITE_NAME}"
    html = html.replace("<title>Ranking — Rodman Historic Feats</title>",
                        f"<title>{escape(title)}</title>")
    meta = _meta(
        title=title, description=feat["description"], site_url=site_url,
        path=f"/feat/{feat['id']}", image=f"/og/{feat['id']}.png",
    )
    feat_tag = f'<meta name="feat-id" content="{escape(feat["id"])}" />'
    return _inject(html, "\n  ".join(filter(None, [meta, feat_tag, extra_head])))
