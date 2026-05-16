"""Run yt-dlp → FFmpeg relay to Twitch (pipe default, file optional)."""

from __future__ import annotations

import re
import signal
import subprocess
import sys
import threading
from pathlib import Path
from typing import Callable

from streambox.catalog import Episode
from streambox.config import Settings, redact_rtmp, redact_secrets, rtmp_destination
from streambox.ffmpeg_args import build_ffmpeg_args_file, build_ffmpeg_args_pipe
from streambox.resolution import format_stream_height
from streambox.stream_promo import emit_stream_promo
from streambox.youtube_url import canonical_youtube_url
from streambox.yt_dlp_args import build_ytdlp_download_args

EXIT_CONFIG = 1
EXIT_YTDLP = 2
EXIT_FFMPEG = 3


def effective_url(episode: Episode, settings: Settings) -> str:
    raw = (
        settings.source_url_override.strip()
        if settings.source_url_override
        else episode.youtube_longplay_url.strip()
    )
    return canonical_youtube_url(raw)


def _safe_catalog_filename(catalog_id: str) -> str:
    s = re.sub(r"[^\w.\-]+", "_", catalog_id.strip())
    return s or "episode"


def _redact_argv(argv: list[str], settings: Settings) -> list[str]:
    out = list(argv)
    key = settings.twitch_stream_key
    for i, a in enumerate(out):
        if key and key in a:
            out[i] = redact_secrets(a, key)
        elif "rtmp://" in a and "live.twitch.tv" in a.lower():
            out[i] = redact_rtmp(a)
    return out


def print_dry_run(
    episode: Episode,
    settings: Settings,
    relay_mode: str,
    url: str,
) -> None:
    """Print resolved catalog row and redacted command lines."""
    dest = "***"
    if settings.twitch_stream_key:
        dest = redact_rtmp(rtmp_destination(settings))
    else:
        dest = redact_rtmp(f"{settings.twitch_rtmp_base}/***")

    print("=== dry-run ===", file=sys.stderr)
    print(f"catalog_id={episode.catalog_id}", file=sys.stderr)
    print(f"title={episode.title}", file=sys.stderr)
    print(f"relay_mode={relay_mode}", file=sys.stderr)
    print(f"output_resolution={format_stream_height(settings.max_height)}", file=sys.stderr)
    print(f"source_url={url}", file=sys.stderr)
    print(f"rtmp_destination={dest}", file=sys.stderr)

    if relay_mode == "pipe":
        yargs = build_ytdlp_download_args(settings, url, relay_mode="pipe", output_file=None)
        rtmp_actual = (
            rtmp_destination(settings)
            if settings.twitch_stream_key
            else f"{settings.twitch_rtmp_base}/PLACEHOLDER_KEY"
        )
        ffargs = build_ffmpeg_args_pipe(settings, rtmp_actual)
        print(f"\nyt-dlp: {yargs}", file=sys.stderr)
        print(f"\nffmpeg: {_redact_argv(ffargs, settings)}", file=sys.stderr)
    else:
        tmp = settings.temp_dir / f"{_safe_catalog_filename(episode.catalog_id)}.mkv"
        yargs = build_ytdlp_download_args(settings, url, relay_mode="file", output_file=tmp)
        rtmp_actual = (
            rtmp_destination(settings)
            if settings.twitch_stream_key
            else f"{settings.twitch_rtmp_base}/PLACEHOLDER_KEY"
        )
        ffargs = build_ffmpeg_args_file(settings, str(tmp), rtmp_actual)
        print(f"\nyt-dlp: {yargs}", file=sys.stderr)
        print(f"\nffmpeg: {_redact_argv(ffargs, settings)}", file=sys.stderr)


def _drain_stream(stream, prefix: str, sink: Callable[[str], None]) -> None:
    try:
        for line in iter(stream.readline, b""):
            if not line:
                break
            try:
                text = line.decode("utf-8", errors="replace").rstrip()
            except Exception:
                text = str(line)
            if text:
                sink(f"[{prefix}] {text}")
    finally:
        try:
            stream.close()
        except Exception:
            pass


def run_relay(
    episode: Episode,
    settings: Settings,
    *,
    relay_mode: str,
    dry_run: bool = False,
) -> int:
    url = effective_url(episode, settings)
    if not url.strip():
        print("episode has empty source URL", file=sys.stderr)
        return EXIT_CONFIG

    if dry_run:
        if not emit_stream_promo(episode, settings, dry_run=True):
            return EXIT_CONFIG
        print_dry_run(episode, settings, relay_mode, url)
        return 0

    if not settings.twitch_stream_key:
        print("TWITCH_STREAM_KEY is required for live relay", file=sys.stderr)
        return EXIT_CONFIG

    if not emit_stream_promo(episode, settings, dry_run=False):
        return EXIT_CONFIG

    rtmp_url = rtmp_destination(settings)

    settings.temp_dir.mkdir(parents=True, exist_ok=True)

    active: list[subprocess.Popen[bytes]] = []

    def _cleanup_procs(*_args: object) -> None:
        for p in active:
            if p.poll() is None:
                try:
                    p.terminate()
                except Exception:
                    pass

    prev_int = signal.signal(signal.SIGINT, lambda s, f: (_cleanup_procs(), signal.default_int_handler(s, f)))  # type: ignore[misc]
    prev_term = None
    if hasattr(signal, "SIGTERM"):
        prev_term = signal.signal(signal.SIGTERM, lambda s, f: (_cleanup_procs(), sys.exit(143)))  # type: ignore[misc]

    try:
        if relay_mode == "pipe":
            return _run_pipe(episode, settings, url, rtmp_url, active)
        if relay_mode == "file":
            return _run_file(episode, settings, url, rtmp_url, active)
        print(f"unknown relay_mode: {relay_mode!r}", file=sys.stderr)
        return EXIT_CONFIG
    finally:
        signal.signal(signal.SIGINT, prev_int)
        if prev_term is not None:
            signal.signal(signal.SIGTERM, prev_term)


def _run_pipe(
    episode: Episode,
    settings: Settings,
    url: str,
    rtmp_url: str,
    active: list[subprocess.Popen[bytes]],
) -> int:
    ff_cmd = build_ffmpeg_args_pipe(settings, rtmp_url)
    yd_cmd = build_ytdlp_download_args(settings, url, relay_mode="pipe", output_file=None)

    print(f"Piping to Twitch: {redact_rtmp(rtmp_url)}", file=sys.stderr)

    ff = subprocess.Popen(
        ff_cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        stderr=None,
    )
    active.append(ff)

    yd = subprocess.Popen(
        yd_cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    active.append(yd)

    yd_stderr_lines: list[str] = []

    def sink(msg: str) -> None:
        yd_stderr_lines.append(msg)

    stderr_thread = threading.Thread(
        target=_drain_stream,
        args=(yd.stderr, "yt-dlp", sink),
        daemon=True,
    )
    stderr_thread.start()

    def pump() -> None:
        assert yd.stdout is not None
        assert ff.stdin is not None
        try:
            while True:
                chunk = yd.stdout.read(1024 * 1024)
                if not chunk:
                    break
                ff.stdin.write(chunk)
        except BrokenPipeError:
            pass
        finally:
            try:
                ff.stdin.close()
            except Exception:
                pass
            try:
                yd.stdout.close()
            except Exception:
                pass

    pump_thread = threading.Thread(target=pump, daemon=False)
    pump_thread.start()

    yd_rc = yd.wait()
    if yd_rc != 0:
        try:
            ff.terminate()
        except OSError:
            pass
    pump_thread.join()

    stderr_thread.join(timeout=5)
    ff_rc = ff.wait()

    if yd_rc != 0:
        for ln in yd_stderr_lines[-30:]:
            print(ln, file=sys.stderr)
        print(f"yt-dlp exited with code {yd_rc}", file=sys.stderr)
        return EXIT_YTDLP
    if ff_rc != 0:
        print(f"ffmpeg exited with code {ff_rc}", file=sys.stderr)
        return EXIT_FFMPEG
    return 0


def _run_file(
    episode: Episode,
    settings: Settings,
    url: str,
    rtmp_url: str,
    active: list[subprocess.Popen[bytes]],
) -> int:
    out = settings.temp_dir / f"{_safe_catalog_filename(episode.catalog_id)}.mkv"
    if out.exists():
        try:
            out.unlink()
        except OSError:
            pass

    yd_cmd = build_ytdlp_download_args(settings, url, relay_mode="file", output_file=out)
    print(f"Downloading to temp file → streaming: {redact_rtmp(rtmp_url)}", file=sys.stderr)
    dl = subprocess.Popen(
        yd_cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )
    active.append(dl)
    dl_stderr: list[str] = []

    def sink(msg: str) -> None:
        dl_stderr.append(msg)

    t = threading.Thread(target=_drain_stream, args=(dl.stderr, "yt-dlp", sink), daemon=True)
    t.start()
    dl_rc = dl.wait()
    t.join(timeout=5)

    try:
        if dl_rc != 0:
            for ln in dl_stderr[-30:]:
                print(ln, file=sys.stderr)
            print(f"yt-dlp exited with code {dl_rc}", file=sys.stderr)
            return EXIT_YTDLP

        ff_cmd = build_ffmpeg_args_file(settings, str(out), rtmp_url)
        ff = subprocess.Popen(
            ff_cmd,
            stdout=subprocess.DEVNULL,
            stderr=None,
        )
        active.append(ff)
        ff_rc = ff.wait()
        if ff_rc != 0:
            print(f"ffmpeg exited with code {ff_rc}", file=sys.stderr)
            return EXIT_FFMPEG
        return 0
    finally:
        try:
            out.unlink(missing_ok=True)
        except OSError:
            pass
