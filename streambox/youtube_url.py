"""Normalize YouTube URLs so playlist / index query params cannot change the selected video."""

from __future__ import annotations

from urllib.parse import parse_qs, urlparse


def canonical_youtube_url(url: str) -> str:
    """
    Strip playlist noise (``list``, ``index``, etc.) by keeping only the video id.

    Catalog rows often use ``watch?v=...&list=...&index=N`` share links; those extras
    can cause yt-dlp or YouTube routing to behave like a playlist and pick the wrong
    episode.
    """
    u = url.strip()
    if not u:
        return u

    parsed = urlparse(u)
    host = parsed.netloc.lower()

    if "youtu.be" in host:
        vid = parsed.path.strip("/").split("/")[0]
        if vid:
            return f"https://www.youtube.com/watch?v={vid}"
        return u

    if "youtube.com" in host or "youtube-nocookie.com" in host:
        qs = parse_qs(parsed.query)
        v = qs.get("v", [None])[0]
        if v:
            return f"https://www.youtube.com/watch?v={v}"
        parts = [p for p in parsed.path.split("/") if p]
        if len(parts) >= 2 and parts[0] in ("shorts", "live", "embed"):
            return f"https://www.youtube.com/watch?v={parts[1]}"

    return u
