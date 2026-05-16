"""Resolution preset parsing."""

from __future__ import annotations

import os

import pytest

from streambox.config import ConfigError, load_settings
from streambox.resolution import (
    DEFAULT_RESOLUTION_HEIGHT,
    parse_stream_height,
)


def test_default_height_is_720():
    assert DEFAULT_RESOLUTION_HEIGHT == 720
    assert parse_stream_height(None) == 720


@pytest.mark.parametrize(
    "raw,expected",
    [
        (144, 144),
        ("240", 240),
        ("360p", 360),
        ("480", 480),
        (720, 720),
        ("1080p", 1080),
        (0, None),
        ("off", None),
        ("native", None),
    ],
)
def test_parse_stream_height_valid(raw, expected):
    assert parse_stream_height(raw, default=None) == expected


def test_parse_stream_height_rejects_unknown():
    with pytest.raises(ValueError, match="not supported"):
        parse_stream_height(576, default=None)


def test_load_settings_default_max_height(monkeypatch):
    monkeypatch.delenv("STREAMBOX_MAX_HEIGHT", raising=False)
    s = load_settings(require_stream_key=False)
    assert s.max_height == 720


def test_load_settings_max_height_from_env(monkeypatch):
    monkeypatch.setenv("STREAMBOX_MAX_HEIGHT", "480")
    s = load_settings(require_stream_key=False)
    assert s.max_height == 480


def test_load_settings_max_height_off(monkeypatch):
    monkeypatch.setenv("STREAMBOX_MAX_HEIGHT", "off")
    s = load_settings(require_stream_key=False)
    assert s.max_height is None


def test_load_settings_invalid_max_height(monkeypatch):
    monkeypatch.setenv("STREAMBOX_MAX_HEIGHT", "900")
    with pytest.raises(ConfigError, match="STREAMBOX_MAX_HEIGHT"):
        load_settings(require_stream_key=False)
