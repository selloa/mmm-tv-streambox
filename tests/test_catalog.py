"""Tests for catalog loading."""

import unittest
from pathlib import Path
import tempfile

import random

from streambox.catalog import (
    CatalogError,
    Episode,
    episodes_with_youtube_url,
    get_episode_by_id,
    load_catalog,
    pick_random_episode,
)


MINIMAL_CSV = """catalog_id,category,title,release_date,authors,wiki_url_mmm,download_url_mmm_docman,youtube_longplay_url
EP-001,Cat,T1,,,,,https://example.com/watch?v=1
EP-002,Cat,T2,,,,,https://example.com/watch?v=2
"""

MISSING_COL_CSV = """catalog_id,title
EP-001,T1
"""


class TestCatalog(unittest.TestCase):
    def test_load_and_lookup(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "vod.csv"
            p.write_text(MINIMAL_CSV, encoding="utf-8")
            eps = load_catalog(p)
            self.assertEqual(len(eps), 2)
            ep = get_episode_by_id(eps, "EP-002")
            self.assertIsInstance(ep, Episode)
            self.assertEqual(ep.title, "T2")
            self.assertEqual(ep.youtube_longplay_url, "https://example.com/watch?v=2")

    def test_missing_required_column(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "bad.csv"
            p.write_text(MISSING_COL_CSV, encoding="utf-8")
            with self.assertRaises(CatalogError) as ctx:
                load_catalog(p)
            self.assertIn("youtube_longplay_url", str(ctx.exception))

    def test_unknown_id(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "vod.csv"
            p.write_text(MINIMAL_CSV, encoding="utf-8")
            eps = load_catalog(p)
            with self.assertRaises(CatalogError):
                get_episode_by_id(eps, "EP-999")

    def test_empty_url(self) -> None:
        csv_bad = """catalog_id,category,title,youtube_longplay_url
EP-001,Cat,T1,
"""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "vod.csv"
            p.write_text(csv_bad, encoding="utf-8")
            eps = load_catalog(p)
            with self.assertRaises(CatalogError):
                get_episode_by_id(eps, "EP-001")

    def test_episodes_with_url_excludes_empty(self) -> None:
        csv_mixed = """catalog_id,category,title,youtube_longplay_url
EP-001,Cat,T1,https://example.com/1
EP-002,Cat,T2,
"""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "vod.csv"
            p.write_text(csv_mixed, encoding="utf-8")
            eps = load_catalog(p)
            play = episodes_with_youtube_url(eps)
            self.assertEqual(len(play), 1)
            self.assertEqual(play[0].catalog_id, "EP-001")

    def test_pick_random_seed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "vod.csv"
            p.write_text(MINIMAL_CSV, encoding="utf-8")
            eps = load_catalog(p)
            a = pick_random_episode(eps, rng=random.Random(0))
            b = pick_random_episode(eps, rng=random.Random(0))
            self.assertEqual(a.catalog_id, b.catalog_id)


if __name__ == "__main__":
    unittest.main()
