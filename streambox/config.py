"""Environment-driven settings and redacted logging helpers."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from streambox.resolution import DEFAULT_RESOLUTION_HEIGHT, parse_stream_height

RelayMode = Literal["pipe", "file"]


def _env_int(name: str, default: int | None) -> int | None:
    v = os.environ.get(name)
    if v is None or v.strip() == "":
        return default
    try:
        return int(v.strip(), 10)
    except ValueError:
        return default


def _env_bool(name: str, default: bool = False) -> bool:
    v = os.environ.get(name)
    if v is None or v.strip() == "":
        return default
    return v.strip().lower() in ("1", "true", "yes", "on")


@dataclass(frozen=True)
class Settings:
    twitch_stream_key: str
    twitch_rtmp_base: str
    relay_mode: RelayMode
    catalog_path: Path
    source_url_override: str | None
    ffmpeg_preset: str
    video_bitrate: str
    audio_bitrate: str
    audio_sample_rate: int
    output_fps: int
    gop_seconds: int
    max_height: int | None
    ytdlp_format: str
    ytdlp_binary: str
    ffmpeg_binary: str
    temp_dir: Path
    # Twitch Helix (optional) + promo text
    twitch_client_id: str
    twitch_access_token: str
    twitch_broadcaster_id: str
    twitch_game_id: str | None
    twitch_title_template: str
    twitch_go_live_template: str
    twitch_title_max_len: int
    twitch_go_live_max_len: int
    twitch_promo_output_path: Path
    twitch_api_strict: bool


class ConfigError(ValueError):
    pass


def default_catalog_path() -> Path:
    return Path(os.environ.get("CATALOG_PATH", "source/vod_index.csv"))


def default_temp_dir() -> Path:
    import tempfile

    base = os.environ.get("TEMP") or os.environ.get("TMP") or tempfile.gettempdir()
    return Path(base) / "mmm-tv-streambox"


def load_settings(*, require_stream_key: bool = True) -> Settings:
    key = (os.environ.get("TWITCH_STREAM_KEY") or "").strip()
    if require_stream_key and not key:
        raise ConfigError("TWITCH_STREAM_KEY is required unless using --dry-run")

    base = (os.environ.get("TWITCH_RTMP_BASE") or "rtmp://live.twitch.tv/app").strip().rstrip("/")

    mode_raw = (os.environ.get("RELAY_MODE") or "pipe").strip().lower()
    if mode_raw not in ("pipe", "file"):
        raise ConfigError(f"RELAY_MODE must be 'pipe' or 'file', got {mode_raw!r}")
    relay_mode: RelayMode = mode_raw  # type: ignore[assignment]

    cat = default_catalog_path()
    override = os.environ.get("SOURCE_URL")
    override_s = override.strip() if override else ""
    src_override = override_s if override_s else None

    ffmpeg_preset = (os.environ.get("FFMPEG_PRESET") or "veryfast").strip()
    video_bitrate = (os.environ.get("VIDEO_BITRATE") or "4500k").strip()
    audio_bitrate = (os.environ.get("AUDIO_BITRATE") or "160k").strip()
    sr = _env_int("AUDIO_SAMPLE_RATE", 44100) or 44100
    fps = _env_int("OUTPUT_FPS", 30) or 30
    gop_s = _env_int("GOP_SECONDS", 2) or 2

    mh_raw = os.environ.get("STREAMBOX_MAX_HEIGHT")
    if mh_raw is None or not mh_raw.strip():
        max_height: int | None = DEFAULT_RESOLUTION_HEIGHT
    else:
        try:
            max_height = parse_stream_height(mh_raw.strip(), default=None)
        except ValueError as e:
            raise ConfigError(
                f"STREAMBOX_MAX_HEIGHT: {e}. "
                f"Set 0 or off to disable scaling."
            ) from e

    fmt = (
        os.environ.get("YT_DLP_FORMAT")
        or "bv*+ba/bv+ba/bestvideo+bestaudio/best"
    ).strip()

    td = default_temp_dir()
    promo_default = td / "last_twitch_promo.txt"

    twitch_client_id = (os.environ.get("TWITCH_CLIENT_ID") or "").strip()
    twitch_access_token = (os.environ.get("TWITCH_ACCESS_TOKEN") or "").strip()
    twitch_broadcaster_id = (os.environ.get("TWITCH_BROADCASTER_ID") or "").strip()
    gid = (os.environ.get("TWITCH_GAME_ID") or "").strip()
    twitch_game_id: str | None = gid if gid else None

    title_tpl = os.environ.get("TWITCH_TITLE_TEMPLATE")
    twitch_title_template = (title_tpl if title_tpl is not None else "").strip()

    notify_tpl = os.environ.get("TWITCH_GO_LIVE_NOTIFICATION_TEMPLATE")
    twitch_go_live_template = (notify_tpl if notify_tpl is not None else "").strip()

    tmax = _env_int("TWITCH_TITLE_MAX_CHARS", 140) or 140
    gmax = _env_int("TWITCH_GO_LIVE_NOTIFICATION_MAX_CHARS", 420) or 420

    promo_path_raw = os.environ.get("TWITCH_PROMO_OUTPUT_PATH")
    twitch_promo_output_path = (
        Path(promo_path_raw.strip())
        if promo_path_raw and promo_path_raw.strip()
        else promo_default.resolve()
    )

    return Settings(
        twitch_stream_key=key,
        twitch_rtmp_base=base,
        relay_mode=relay_mode,
        catalog_path=cat,
        source_url_override=src_override,
        ffmpeg_preset=ffmpeg_preset,
        video_bitrate=video_bitrate,
        audio_bitrate=audio_bitrate,
        audio_sample_rate=sr,
        output_fps=fps,
        gop_seconds=gop_s,
        max_height=max_height,
        ytdlp_format=fmt,
        ytdlp_binary=(os.environ.get("YT_DLP_BINARY") or "yt-dlp").strip(),
        ffmpeg_binary=(os.environ.get("FFMPEG_BINARY") or "ffmpeg").strip(),
        temp_dir=td,
        twitch_client_id=twitch_client_id,
        twitch_access_token=twitch_access_token,
        twitch_broadcaster_id=twitch_broadcaster_id,
        twitch_game_id=twitch_game_id,
        twitch_title_template=twitch_title_template,
        twitch_go_live_template=twitch_go_live_template,
        twitch_title_max_len=tmax,
        twitch_go_live_max_len=gmax,
        twitch_promo_output_path=twitch_promo_output_path,
        twitch_api_strict=_env_bool("TWITCH_API_STRICT", False),
    )


def rtmp_destination(settings: Settings) -> str:
    if not settings.twitch_stream_key:
        raise ConfigError("Missing TWITCH_STREAM_KEY for RTMP URL")
    return f"{settings.twitch_rtmp_base}/{settings.twitch_stream_key}"


def redact_rtmp(url: str) -> str:
    """Mask stream key / path after .../app/ for logs."""
    if not url:
        return url
    # rtmp://live.twitch.tv/app/SECRET -> rtmp://live.twitch.tv/app/***
    m = re.match(r"^(rtmp://[^/]+/app/)(.+)$", url, re.IGNORECASE)
    if m:
        return f"{m.group(1)}***"
    if "live.twitch.tv" in url:
        return re.sub(r"(/app/)([^/?#]+)", r"\1***", url, count=1, flags=re.IGNORECASE)
    return "***"


def redact_secrets(text: str, stream_key: str) -> str:
    if not stream_key:
        return text
    if stream_key in text:
        text = text.replace(stream_key, "***")
    return text
