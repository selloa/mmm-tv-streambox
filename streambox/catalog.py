"""Load and query `vod_index.csv`."""

from __future__ import annotations

import csv
import random
from dataclasses import dataclass
from pathlib import Path


REQUIRED_COLUMNS = (
    "catalog_id",
    "title",
    "youtube_longplay_url",
)


@dataclass(frozen=True)
class Episode:
    """One catalog row with fields used by the relay and optional metadata."""

    catalog_id: str
    title: str
    youtube_longplay_url: str
    category: str = ""
    release_date: str = ""
    authors: str = ""
    wiki_url_mmm: str = ""
    download_url_mmm_docman: str = ""


class CatalogError(ValueError):
    pass


def load_catalog(path: Path) -> list[Episode]:
    if not path.is_file():
        raise CatalogError(f"Catalog not found: {path}")

    text = path.read_text(encoding="utf-8-sig")
    reader = csv.DictReader(text.splitlines())
    if reader.fieldnames is None:
        raise CatalogError("Catalog has no header row")

    headers = [h.strip() if h else "" for h in reader.fieldnames]
    missing = [c for c in REQUIRED_COLUMNS if c not in headers]
    if missing:
        raise CatalogError(f"Catalog missing required columns: {', '.join(missing)}")

    episodes: list[Episode] = []
    for row in reader:
        if not row:
            continue
        cid = (row.get("catalog_id") or "").strip()
        title = (row.get("title") or "").strip()
        url = (row.get("youtube_longplay_url") or "").strip()
        if not cid and not title and not url:
            continue
        episodes.append(
            Episode(
                catalog_id=cid,
                title=title,
                youtube_longplay_url=url,
                category=(row.get("category") or "").strip(),
                release_date=(row.get("release_date") or "").strip(),
                authors=(row.get("authors") or "").strip(),
                wiki_url_mmm=(row.get("wiki_url_mmm") or "").strip(),
                download_url_mmm_docman=(row.get("download_url_mmm_docman") or "").strip(),
            )
        )
    return episodes


def get_episode_by_id(episodes: list[Episode], catalog_id: str) -> Episode:
    needle = catalog_id.strip()
    for ep in episodes:
        if ep.catalog_id == needle:
            if not ep.youtube_longplay_url:
                raise CatalogError(
                    f"Episode {catalog_id!r} has an empty youtube_longplay_url"
                )
            return ep
    raise CatalogError(f"Unknown catalog_id: {catalog_id!r}")


def episodes_with_youtube_url(episodes: list[Episode]) -> list[Episode]:
    """Rows that have a non-empty ``youtube_longplay_url`` (can be relayed)."""
    return [e for e in episodes if e.youtube_longplay_url.strip()]


def pick_random_episode(
    episodes: list[Episode],
    *,
    rng: random.Random | None = None,
) -> Episode:
    """Return a random playable episode, or raise if the pool is empty."""
    pool = episodes_with_youtube_url(episodes)
    if not pool:
        raise CatalogError("No episodes with a YouTube URL to choose from")
    if rng is None:
        return random.choice(pool)
    return rng.choice(pool)
