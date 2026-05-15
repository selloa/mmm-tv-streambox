"""Minimal Twitch Helix calls (stdlib only)."""

from __future__ import annotations

import json
import urllib.error
import urllib.request


class TwitchApiError(Exception):
    pass


def _helix_json(
    method: str,
    url: str,
    *,
    client_id: str,
    oauth_token: str,
    body: dict | None = None,
    timeout: float = 30.0,
) -> dict | None:
    data = None if body is None else json.dumps(body).encode("utf-8")
    headers = {
        "Client-Id": client_id.strip(),
        "Authorization": f"Bearer {oauth_token.strip()}",
    }
    if body is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            if not raw.strip():
                return None
            return json.loads(raw)
    except urllib.error.HTTPError as e:
        msg = e.read().decode("utf-8", errors="replace")
        raise TwitchApiError(f"Helix HTTP {e.code} for {url}: {msg}") from e


def get_broadcaster_id(client_id: str, oauth_token: str) -> str:
    """Resolve numeric user id for the account that owns the OAuth token."""
    data = _helix_json(
        "GET",
        "https://api.twitch.tv/helix/users",
        client_id=client_id,
        oauth_token=oauth_token,
    )
    if not data or not data.get("data"):
        raise TwitchApiError("Helix /users returned no data (invalid token?)")
    return str(data["data"][0]["id"])


def modify_channel_information(
    broadcaster_id: str,
    client_id: str,
    oauth_token: str,
    *,
    title: str | None = None,
    game_id: str | None = None,
) -> None:
    """
    PATCH https://api.twitch.tv/helix/channels
    Requires user access token with ``channel:manage:broadcast``.
    """
    body: dict[str, object] = {}
    if title is not None:
        body["title"] = title
    if game_id is not None and game_id.strip():
        body["game_id"] = game_id.strip()
    if not body:
        return
    url = f"https://api.twitch.tv/helix/channels?broadcaster_id={broadcaster_id}"
    _helix_json("PATCH", url, client_id=client_id, oauth_token=oauth_token, body=body)
