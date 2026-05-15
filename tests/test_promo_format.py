"""Template formatting from catalog rows."""

import unittest

from streambox.catalog import Episode
from streambox.promo_format import format_promo_template


class TestPromoFormat(unittest.TestCase):
    def test_basic_substitution(self) -> None:
        ep = Episode(
            catalog_id="EP-007",
            title="Hello",
            youtube_longplay_url="https://x",
            authors="Ada",
            wiki_url_mmm="https://wiki/",
        )
        s = format_promo_template("{catalog_id}: {title} ({authors})", ep)
        self.assertEqual(s, "EP-007: Hello (Ada)")

    def test_unknown_placeholder_preserved(self) -> None:
        ep = Episode(
            catalog_id="EP-001",
            title="T",
            youtube_longplay_url="u",
        )
        s = format_promo_template("{title} {not_a_real_key}", ep)
        self.assertEqual(s, "T {not_a_real_key}")


if __name__ == "__main__":
    unittest.main()
