"""Autoplay playlist selection."""

import random
import unittest

from streambox.autoplay import next_random, next_sequential
from streambox.catalog import Episode


def _eps() -> list[Episode]:
    return [
        Episode("EP-001", "A", "u1"),
        Episode("EP-002", "B", "u2"),
        Episode("EP-003", "C", "u3"),
    ]


class TestAutoplay(unittest.TestCase):
    def test_sequential_wrap(self) -> None:
        pool = _eps()
        n = next_sequential(pool, pool[2])
        self.assertEqual(n.catalog_id, "EP-001")

    def test_sequential_middle(self) -> None:
        pool = _eps()
        n = next_sequential(pool, pool[0])
        self.assertEqual(n.catalog_id, "EP-002")

    def test_random_changes_when_possible(self) -> None:
        pool = _eps()
        rng = random.Random(7)
        cur = pool[0]
        nxt = next_random(pool, cur, rng=rng)
        self.assertNotEqual(nxt.catalog_id, cur.catalog_id)


if __name__ == "__main__":
    unittest.main()
