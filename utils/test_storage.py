"""
Test storage utility for sharing data during test execution.
Provides a simple key-value store accessible from BeforeRun, AfterRun, and keywords.
"""
import threading
from typing import Any, Dict, Optional

_storage = threading.local()

def init_storage():
    """Initialize the test storage for the current thread."""
    _storage.data = {}

def set_value(key: str, value: Any) -> None:
    """Store a value in the test storage."""
    if not hasattr(_storage, 'data'):
        init_storage()
    _storage.data[key] = value

def get_value(key: str, default: Any = None) -> Any:
    """Retrieve a value from the test storage."""
    if not hasattr(_storage, 'data'):
        init_storage()
    return _storage.data.get(key, default)

def get_all() -> Dict[str, Any]:
    """Get all stored values."""
    if not hasattr(_storage, 'data'):
        init_storage()
    return _storage.data.copy()

def clear_storage() -> None:
    """Clear all stored values."""
    if hasattr(_storage, 'data'):
        _storage.data.clear()

def has_key(key: str) -> bool:
    """Check if a key exists in storage."""
    if not hasattr(_storage, 'data'):
        return False
    return key in _storage.data

# Convenience functions for common test data
def set_browser_config(config: Dict[str, Any]) -> None:
    """Set the browser config for the test run."""
    set_value('browser_config', config)
    
def get_browser_config() -> Optional[Dict[str, Any]]:
    """Get the browser config for the test run."""
    return get_value('browser_config')

def set_test_user(username: str, password: str) -> None:
    """Set the test user credentials."""
    set_value('test_user', {'username': username, 'password': password})

def get_test_user() -> Optional[Dict[str, str]]:
    """Get the test user credentials."""
    return get_value('test_user')

def set_current_session(session_data: Any) -> None:
    """Store current session data."""
    set_value('current_session', session_data)

def get_current_session() -> Any:
    """Get current session data."""
    return get_value('current_session')

def set_base_url(url: str) -> None:
    """Set the base URL for the test run."""
    set_value('base_url', url)

def get_base_url() -> Optional[str]:
    """Get the base URL for the test run."""
    return get_value('base_url')

def set_browser_session(playwright, browser, context, page) -> None:
    """Store browser session components."""
    set_value('playwright_instance', playwright)
    set_value('browser_instance', browser) 
    set_value('browser_context', context)
    set_value('current_page', page)

def get_browser_session() -> Optional[Dict[str, Any]]:
    """Get stored browser session."""
    return {
        'playwright': get_value('playwright_instance'),
        'browser': get_value('browser_instance'),
        'context': get_value('browser_context'), 
        'page': get_value('current_page')
    }

def close_browser_session() -> None:
    """Close the browser and stop Playwright, then clear the session.

    Playwright must be stopped as well as the browser: a still-running
    sync Playwright instance blocks any new sync_playwright().start()
    on the same thread.
    """
    browser = get_value('browser_instance')
    playwright = get_value('playwright_instance')
    try:
        if browser:
            browser.close()
    finally:
        try:
            if playwright:
                playwright.stop()
        finally:
            clear_browser_session()

def clear_browser_session() -> None:
    """Clear browser session from storage.""" 
    set_value('playwright_instance', None)
    set_value('browser_instance', None)
    set_value('browser_context', None)
    set_value('current_page', None)