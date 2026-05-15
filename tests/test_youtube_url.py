"""Tests for YouTube URL canonicalization."""

import unittest

from streambox.youtube_url import canonical_youtube_url


class TestYoutubeUrl(unittest.TestCase):
    def test_strips_playlist_params(self) -> None:
        u = (
            "https://www.youtube.com/watch?v=1Bm9CZWhGv4"
            "&list=PLF3YnSazju8E_2kO3nKy7oloZHG80C5l5&index=3"
        )
        self.assertEqual(
            canonical_youtube_url(u),
            "https://www.youtube.com/watch?v=1Bm9CZWhGv4",
        )

    def test_youtu_be(self) -> None:
        self.assertEqual(
            canonical_youtube_url("https://youtu.be/abcXYZ12345"),
            "https://www.youtube.com/watch?v=abcXYZ12345",
        )

    def test_non_youtube_unchanged(self) -> None:
        u = "https://example.com/video"
        self.assertEqual(canonical_youtube_url(u), u)


if __name__ == "__main__":
    unittest.main()
