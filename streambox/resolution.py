"""Output height presets for FFmpeg scaling (YouTube → Twitch)."""

from __future__ import annotations

# Standard vertical resolutions (pixels); default relay output is 720p.
RESOLUTION_HEIGHTS: tuple[int, ...] = (144, 240, 360, 480, 720, 1080)
DEFAULT_RESOLUTION_HEIGHT = 720


def resolution_choices_label() -> str:
    return ", ".join(f"{h}p" for h in RESOLUTION_HEIGHTS)


def parse_stream_height(
    raw: str | int | None,
    *,
    default: int | None = DEFAULT_RESOLUTION_HEIGHT,
) -> int | None:
    """
    Parse a height preset for ``scale=-2:HEIGHT``.

    Accepts ``144`` … ``1080``, optional ``p`` suffix (``720p``), or ``off`` / ``0`` for no scaling.
    """
    if raw is None:
        return default

    if isinstance(raw, int):
        value = raw
    else:
        s = str(raw).strip().lower()
        if not s:
            return default
        if s in ("off", "none", "native", "source"):
            return None
        s = s.removesuffix("p")
        try:
            value = int(s, 10)
        except ValueError as e:
            raise ValueError(
                f"invalid resolution {raw!r}; use {resolution_choices_label()}, "
                f"or 0/off for no scaling"
            ) from e

    if value == 0:
        return None
    if value not in RESOLUTION_HEIGHTS:
        raise ValueError(
            f"resolution {value}p is not supported; choose {resolution_choices_label()}, "
            f"or 0/off for no scaling"
        )
    return value


def format_stream_height(height: int | None) -> str:
    if height is None:
        return "off (no scaling)"
    return f"{height}p"
