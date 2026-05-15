"""yt-dlp command-line construction."""

from __future__ import annotations

from pathlib import Path

from streambox.config import RelayMode, Settings


def build_ytdlp_download_args(
    settings: Settings,
    url: str,
    *,
    relay_mode: RelayMode,
    output_file: Path | None,
) -> list[str]:
    """
    Build argv for yt-dlp.

    - pipe: `-o -` muxed to stdout (`--merge-output-format mkv`).
    - file: write merged media to ``output_file``.
    """
    fmt = settings.ytdlp_format
    cmd = [
        settings.ytdlp_binary,
        "--no-part",
        "--no-playlist",
        "-f",
        fmt,
        "--merge-output-format",
        "mkv",
    ]

    if relay_mode == "pipe":
        cmd += ["-o", "-"]
    else:
        if output_file is None:
            raise ValueError("file mode requires output_file")
        cmd += ["-o", str(output_file)]

    cmd.append(url)
    return cmd
