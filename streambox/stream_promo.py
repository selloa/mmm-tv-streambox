"""Stream title (Helix) + go-live promo text from CSV metadata."""

from __future__ import annotations

import sys
from pathlib import Path

from streambox.catalog import Episode
from streambox.config import Settings
from streambox.promo_format import clamp_text, format_promo_template
from streambox.twitch_helix import TwitchApiError, get_broadcaster_id, modify_channel_information

DEFAULT_TITLE_TEMPLATE = "{catalog_id}: {title} | MMM longplay"
DEFAULT_GO_LIVE_TEMPLATE = (
    "Live now: {title} ({catalog_id})\n"
    "Maniac Mansion Mania - community longplay\n"
    "Authors: {authors}\n"
    "Wiki: {wiki_url}"
)


def build_title_and_notification(episode: Episode, settings: Settings) -> tuple[str, str]:
    tv = settings.twitch_title_template.strip()
    nv = settings.twitch_go_live_template.strip()
    title = format_promo_template(tv or DEFAULT_TITLE_TEMPLATE, episode)
    note = format_promo_template(nv or DEFAULT_GO_LIVE_TEMPLATE, episode)
    title = clamp_text(title.strip(), settings.twitch_title_max_len)
    note = clamp_text(note.strip(), settings.twitch_go_live_max_len)
    return title, note


def twitch_api_configured(settings: Settings) -> bool:
    return bool(settings.twitch_client_id.strip() and settings.twitch_access_token.strip())


def emit_stream_promo(episode: Episode, settings: Settings, *, dry_run: bool) -> bool:
    """
    Print title + notification, write promo file, optionally PATCH Twitch title via Helix.

    Returns ``False`` if strict API mode and Helix PATCH fails (caller should abort relay).
    """
    title, notification = build_title_and_notification(episode, settings)
    out_file = Path(settings.twitch_promo_output_path)

    print("", file=sys.stderr)
    print("=== Twitch stream info (from catalog) ===", file=sys.stderr)
    print(f"stream_title={title}", file=sys.stderr)
    print("go_live_notification_text:", file=sys.stderr)
    print(notification, file=sys.stderr)
    print("--- end go_live_notification ---", file=sys.stderr)

    if dry_run:
        if twitch_api_configured(settings):
            print(
                "(dry-run) Would PATCH Helix channel title via TWITCH_ACCESS_TOKEN.",
                file=sys.stderr,
            )
        else:
            print(
                "(dry-run) Set TWITCH_CLIENT_ID + TWITCH_ACCESS_TOKEN to update title on Twitch automatically.",
                file=sys.stderr,
            )
        print(
            "Twitch does not expose follower 'notify' message text via public Helix; "
            "copy the block above into Stream Manager -> Go Live notification if your flow supports it.",
            file=sys.stderr,
        )
        return True

    try:
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out_file.write_text(
            "stream_title:\n"
            + title
            + "\n\n"
            + "go_live_notification_text:\n"
            + notification
            + "\n",
            encoding="utf-8",
        )
        print(f"wrote promo copy: {out_file}", file=sys.stderr)
    except OSError as e:
        print(f"warning: could not write promo file {out_file}: {e}", file=sys.stderr)

    if not twitch_api_configured(settings):
        print(
            "Helix: skipped (no TWITCH_CLIENT_ID / TWITCH_ACCESS_TOKEN). "
            "Paste title in Creator Dashboard if needed.",
            file=sys.stderr,
        )
        return True

    try:
        bid = (
            settings.twitch_broadcaster_id.strip()
            or get_broadcaster_id(settings.twitch_client_id, settings.twitch_access_token)
        )
        modify_channel_information(
            bid,
            settings.twitch_client_id,
            settings.twitch_access_token,
            title=title,
            game_id=settings.twitch_game_id,
        )
        print("Helix: channel title updated on Twitch.", file=sys.stderr)
    except TwitchApiError as e:
        print(f"Helix error: {e}", file=sys.stderr)
        if settings.twitch_api_strict:
            return False
        print(
            "Continuing relay (TWITCH_API_STRICT is off). Fix token/scopes and retry.",
            file=sys.stderr,
        )
    return True
