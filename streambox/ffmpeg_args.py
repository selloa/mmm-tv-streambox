"""FFmpeg encoding and RTMP output arguments."""

from __future__ import annotations

from streambox.config import Settings


def build_ffmpeg_encoder_args(settings: Settings) -> list[str]:
    """Shared video/audio encode flags for Twitch-oriented RTMP (FLV)."""
    gop = max(settings.output_fps * settings.gop_seconds, 1)
    vf: list[str] = []
    if settings.max_height is not None:
        vf.append(f"scale=-2:{settings.max_height}")
    vf_arg: list[str] = []
    if vf:
        vf_arg = ["-vf", ",".join(vf)]

    return [
        "-hide_banner",
        "-loglevel",
        "info",
        "-c:v",
        "libx264",
        "-preset",
        settings.ffmpeg_preset,
        "-pix_fmt",
        "yuv420p",
        *vf_arg,
        "-r",
        str(settings.output_fps),
        "-g",
        str(gop),
        "-keyint_min",
        str(gop),
        "-b:v",
        settings.video_bitrate,
        "-maxrate",
        settings.video_bitrate,
        "-bufsize",
        _bufsize(settings.video_bitrate),
        "-c:a",
        "aac",
        "-b:a",
        settings.audio_bitrate,
        "-ar",
        str(settings.audio_sample_rate),
        "-ac",
        "2",
    ]


def _bufsize(video_bitrate: str) -> str:
    """Double maxrate-style string when it ends with k/M; otherwise return a default."""
    s = video_bitrate.strip().lower()
    if s.endswith("k"):
        try:
            n = int(s[:-1])
            return f"{n * 2}k"
        except ValueError:
            pass
    return "9000k"


def build_ffmpeg_args_pipe(settings: Settings, rtmp_url: str) -> list[str]:
    """stdin (`-`) as input → FLV to RTMP."""
    return [
        settings.ffmpeg_binary,
        "-i",
        "-",
        *build_ffmpeg_encoder_args(settings),
        "-f",
        "flv",
        rtmp_url,
    ]


def build_ffmpeg_args_file(settings: Settings, input_path: str, rtmp_url: str) -> list[str]:
    """Read file with -re (real-time pacing) → FLV to RTMP."""
    return [
        settings.ffmpeg_binary,
        "-re",
        "-i",
        input_path,
        *build_ffmpeg_encoder_args(settings),
        "-f",
        "flv",
        rtmp_url,
    ]
