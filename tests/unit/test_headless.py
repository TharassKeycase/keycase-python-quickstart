"""Open Browser follows HEADLESS (no app or browser needed)."""
import pytest

from keywords.pre_condition import config_browser, headless_from_env
from utils.test_storage import get_browser_config


@pytest.mark.parametrize("value, expected", [
    (None, False), ("false", False), ("", False),
    ("true", True), ("TRUE", True), ("1", True), ("yes", True),
])
def test_headless_from_env(monkeypatch, value, expected):
    if value is None:
        monkeypatch.delenv("HEADLESS", raising=False)
    else:
        monkeypatch.setenv("HEADLESS", value)
    assert headless_from_env() is expected


def test_open_browser_uses_it(monkeypatch):
    monkeypatch.setenv("HEADLESS", "true")
    config_browser(url="https://example.com")
    assert get_browser_config()["headless"] is True
    monkeypatch.setenv("HEADLESS", "false")
    config_browser(url="https://example.com")
    assert get_browser_config()["headless"] is False
