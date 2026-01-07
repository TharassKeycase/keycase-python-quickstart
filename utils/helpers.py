"""
Helper utility functions for test automation.
"""
from playwright.sync_api import Page

def safe_int(value, default=0):
    """Safely convert value to int, return default if conversion fails."""
    try:
        return int(value)
    except (ValueError, TypeError):
        return default

def safe_float(value, default=0.0):
    """Safely convert value to float, return default if conversion fails."""
    try:
        return float(value)
    except (ValueError, TypeError):
        return default
    
def clear_and_type(page: Page, selector: str, text: str) -> None:
    el = page.locator(selector)
    el.click()
    el.press("Control+A")
    el.press("Delete")
    el.type(text)
   