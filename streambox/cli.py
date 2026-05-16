"""CLI entry: `streambox run ...`."""

from __future__ import annotations

import argparse
import random
import sys
from dataclasses import replace
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

from streambox import __version__
from streambox.autoplay import advance_after_success
from streambox.catalog import (
    CatalogError,
    episodes_with_youtube_url,
    get_episode_by_id,
    load_catalog,
    pick_random_episode,
)
from streambox.config import ConfigError, load_settings
from streambox.relay import EXIT_CONFIG, run_relay
from streambox.resolution import (
    RESOLUTION_HEIGHTS,
    parse_stream_height,
    resolution_choices_label,
)


def _bootstrap_env() -> None:
    if load_dotenv is not None:
        load_dotenv()


def _resolve_catalog_path(path: Path) -> Path:
    p = path.expanduser()
    if p.is_absolute():
        return p.resolve()
    return (Path.cwd() / p).resolve()


def main(argv: list[str] | None = None) -> None:
    _bootstrap_env()

    parser = argparse.ArgumentParser(
        prog="streambox",
        description="Relay MMM YouTube longplays to Twitch (yt-dlp + FFmpeg).",
    )
    parser.add_argument(
        "-V",
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    run_p = sub.add_parser("run", help="Relay a single catalog episode")
    pick = run_p.add_mutually_exclusive_group(required=True)
    pick.add_argument("--catalog-id", help="e.g. EP-001")
    pick.add_argument(
        "--random",
        action="store_true",
        help="Pick a random episode that has a YouTube URL",
    )
    run_p.add_argument(
        "--random-seed",
        type=int,
        default=None,
        metavar="N",
        help="Optional seed for --random (reproducible picks)",
    )
    run_p.add_argument(
        "--relay-mode",
        choices=["pipe", "file"],
        default=None,
        help="Override RELAY_MODE (environment default is pipe)",
    )
    run_p.add_argument(
        "--catalog-path",
        type=Path,
        default=None,
        help="Override CATALOG_PATH (default: source/vod_index.csv)",
    )
    run_p.add_argument(
        "--dry-run",
        action="store_true",
        help="Print resolved row and redacted commands; do not stream",
    )
    run_p.add_argument(
        "--playlist",
        action="store_true",
        help=(
            "After each successful relay, play the next episode: "
            "sequential CSV order wrapping from --catalog-id, or another random episode from --random"
        ),
    )
    res_choices = [str(h) for h in RESOLUTION_HEIGHTS] + ["off"]
    run_p.add_argument(
        "--resolution",
        choices=res_choices,
        default=None,
        metavar="HEIGHT",
        help=(
            f"Output height for FFmpeg scaling ({resolution_choices_label()}); "
            f"default 720p or STREAMBOX_MAX_HEIGHT in .env; off = no scaling"
        ),
    )

    args = parser.parse_args(argv)

    if args.cmd != "run":
        parser.print_help()
        raise SystemExit(EXIT_CONFIG)

    if args.random_seed is not None and not args.random:
        run_p.error("--random-seed only applies together with --random")

    try:
        settings = load_settings(require_stream_key=not args.dry_run)
    except ConfigError as e:
        print(str(e), file=sys.stderr)
        raise SystemExit(EXIT_CONFIG)

    if args.random and settings.source_url_override:
        print(
            "Warning: SOURCE_URL is set—it overrides each episode's YouTube URL "
            "(the random choice only affects catalog metadata printed here).",
            file=sys.stderr,
        )

    if args.playlist and settings.source_url_override:
        print(
            "Warning: SOURCE_URL overrides every playlist item to the same YouTube URL.",
            file=sys.stderr,
        )

    if args.catalog_path is not None:
        settings = replace(settings, catalog_path=args.catalog_path)

    if args.resolution is not None:
        try:
            max_height = parse_stream_height(args.resolution, default=None)
        except ValueError as e:
            print(str(e), file=sys.stderr)
            raise SystemExit(EXIT_CONFIG)
        settings = replace(settings, max_height=max_height)

    catalog_file = _resolve_catalog_path(Path(settings.catalog_path))
    try:
        episodes = load_catalog(catalog_file)
    except CatalogError as e:
        print(str(e), file=sys.stderr)
        raise SystemExit(EXIT_CONFIG)

    playable = episodes_with_youtube_url(episodes)

    try:
        rng_for_random: random.Random | None
        if args.random:
            rng_for_random = (
                random.Random(args.random_seed)
                if args.random_seed is not None
                else random.Random()
            )
            cur = pick_random_episode(episodes, rng=rng_for_random)
            print(
                f"random pick: catalog_id={cur.catalog_id} — {cur.title}",
                file=sys.stderr,
            )
        else:
            rng_for_random = None
            cid = args.catalog_id
            if cid is None:
                run_p.error("expected --catalog-id unless using --random")
            cur = get_episode_by_id(episodes, cid)
    except CatalogError as e:
        print(str(e), file=sys.stderr)
        raise SystemExit(EXIT_CONFIG)

    mode = args.relay_mode if args.relay_mode is not None else settings.relay_mode

    if args.dry_run:
        if args.playlist:
            print(
                "Note: --playlist is ignored during --dry-run (single preview only).",
                file=sys.stderr,
            )
        raise SystemExit(run_relay(cur, settings, relay_mode=mode, dry_run=True))

    if not args.playlist:
        raise SystemExit(run_relay(cur, settings, relay_mode=mode, dry_run=False))

    n = 1
    while True:
        try:
            rc = run_relay(cur, settings, relay_mode=mode, dry_run=False)
        except KeyboardInterrupt:
            print("", file=sys.stderr)
            print("playlist: stopped by user (Ctrl+C).", file=sys.stderr)
            raise SystemExit(130)
        if rc != 0:
            raise SystemExit(rc)

        cur = advance_after_success(
            playable,
            cur,
            random_mode=args.random,
            rng=rng_for_random if args.random else None,
        )
        n += 1
        label = "random next:" if args.random else "playlist next:"
        print(
            f"{label} #{n} catalog_id={cur.catalog_id} — {cur.title}",
            file=sys.stderr,
        )


if __name__ == "__main__":
    main()
