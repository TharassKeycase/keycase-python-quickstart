"""
Pytest configuration for keyword testing.

This conftest.py provides fixtures for testing Keycase keywords.
Keywords are the reusable test actions that Keycase orchestrates.
"""
from __future__ import annotations

import os
from typing import Generator

import pytest
from dotenv import load_dotenv

from keywords.pre_condition import close_browser
from utils.test_storage import clear_storage

load_dotenv()


@pytest.fixture(scope="session")
def base_url() -> str:
    """Get base URL from environment."""
    return os.getenv("HTTP_URL", "http://localhost:3000")


@pytest.fixture(scope="session")
def test_credentials() -> dict:
    """Provide test credentials from environment."""
    return {
        "username": os.getenv("USER_NAME", ""),
        "password": os.getenv("PASSWORD", ""),
    }


@pytest.fixture(autouse=True)
def cleanup_after_test() -> Generator[None, None, None]:
    """
    Cleanup browser session after each test.
    This ensures each test starts with a fresh state.
    """
    yield
    # Cleanup after test
    try:
        close_browser()
    except Exception:
        pass
    clear_storage()
