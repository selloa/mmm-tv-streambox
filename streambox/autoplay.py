"""Choosing the next catalog row after one relay finishes."""

from __future__ import annotations

import random

from streambox.catalog import CatalogError, Episode


def next_sequential(playable: list[Episode], current: Episode) -> Episode:
    """
    Next row among ``playable`` (CSV order): after last, wrap to first.
    ``current`` must appear in ``playable`` by ``catalog_id``.
    """
    if not playable:
        raise CatalogError("No playable episodes in catalog")
    ids = [e.catalog_id for e in playable]
    try:
        idx = ids.index(current.catalog_id)
    except ValueError as e:
        raise CatalogError(
            f"Episode {current.catalog_id!r} not in playable list for sequential autoplay"
        ) from e
    return playable[(idx + 1) % len(playable)]


def next_random(
    playable: list[Episode],
    current: Episode,
    *,
    rng: random.Random | None = None,
) -> Episode:
    """Another random playable row; avoids repeating the same id when pool size > 1."""
    if not playable:
        raise CatalogError("No playable episodes in catalog")
    if len(playable) == 1:
        return playable[0]
    gen = rng if rng is not None else random.Random()
    nxt = gen.choice(playable)
    tries = 0
    while nxt.catalog_id == current.catalog_id and tries < len(playable) * 8:
        nxt = gen.choice(playable)
        tries += 1
    return nxt


def advance_after_success(
    playable: list[Episode],
    current: Episode,
    *,
    random_mode: bool,
    rng: random.Random | None,
) -> Episode:
    if random_mode:
        return next_random(playable, current, rng=rng)
    return next_sequential(playable, current)
