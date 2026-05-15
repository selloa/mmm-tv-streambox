"""Build stream title and go-live promo text from ``Episode`` + templates."""

from __future__ import annotations

from streambox.catalog import Episode


def episode_format_vars(episode: Episode) -> dict[str, str]:
    """Placeholders available in ``TWITCH_*_TEMPLATE`` strings."""
    return {
        "catalog_id": episode.catalog_id,
        "title": episode.title,
        "category": episode.category,
        "authors": episode.authors or "—",
        "release_date": episode.release_date or "—",
        "wiki_url": episode.wiki_url_mmm or "",
        "download_url": episode.download_url_mmm_docman or "",
    }


class _FmtMap(dict[str, str]):
    def __missing__(self, key: str) -> str:
        return "{" + key + "}"


def format_promo_template(template: str, episode: Episode) -> str:
    """
    Substitute `{catalog_id}`, `{title}`, etc. Missing keys remain as `{name}` literal.
    """
    return template.format_map(_FmtMap(episode_format_vars(episode)))


def clamp_text(text: str, max_len: int) -> str:
    if max_len <= 0 or len(text) <= max_len:
        return text
    cut = max_len - 1
    return text[:cut].rstrip() + "…"
