from __future__ import annotations

from typing import Any, Optional

from playwright.sync_api import Locator, Page, Response, expect

from utils.test_storage import get_browser_config

class BasePage:
    def __init__(self, page: Page, base_url: str) -> None:
        self.page: Page = page
        self.timeout: int = 30000
        self.base_url: str = base_url.rstrip("/")
    
    def build_url(self, path: str = "") -> str:
        """Build full URL from base URL and path."""
        path = path.lstrip("/") if path else ""
        return f"{self.base_url}/{path}" if path else self.base_url

    def navigate_to(self, url: str) -> Response | None:
        """Navigate to a full URL."""
        return self.page.goto(url, wait_until="networkidle")
    
    def navigate(self, path: str = "") -> Response | None:
        """Navigate to a path relative to base URL."""
        full_url = self.build_url(path)
        
        # Check if already on the target URL to avoid navigation conflicts
        current_url = self.page.url
        if current_url == full_url or current_url.rstrip('/') == full_url.rstrip('/'):
            # Already on the page, just wait for it to be ready
            self.wait_for_page_load()
            return None
            
        return self.navigate_to(full_url)

    def get_element(self, selector: str) -> Locator:
        return self.page.locator(selector)

    def click(self, selector: str, timeout: Optional[int] = None) -> None:
        element: Locator = self.get_element(selector)
        element.wait_for(state="visible", timeout=timeout or self.timeout)
        element.click()

    def fill(self, selector: str, text: str, timeout: Optional[int] = None) -> None:
        """Fill a field. In demo mode (Open Browser delay_ms > 0) the text is
        typed one character at a time so it is visible on screen."""
        element: Locator = self.get_element(selector)
        element.wait_for(state="visible", timeout=timeout or self.timeout)
        typing_delay = self._typing_delay_ms()
        if typing_delay and text:
            element.fill("")
            element.press_sequentially(text, delay=typing_delay)
        else:
            element.fill(text)

    @staticmethod
    def _typing_delay_ms() -> int:
        config = get_browser_config() or {}
        return int(config.get("typing_delay_ms", 0) or 0)

    def get_text(self, selector: str, timeout: Optional[int] = None) -> str:
        element: Locator = self.get_element(selector)
        element.wait_for(state="visible", timeout=timeout or self.timeout)
        return element.text_content() or ""

    def is_visible(self, selector: str, timeout: Optional[int] = None) -> bool:
        try:
            element: Locator = self.get_element(selector)
            element.wait_for(state="visible", timeout=timeout or 5000)
            return True
        except Exception:
            return False

    def is_enabled(self, selector: str) -> bool:
        element: Locator = self.get_element(selector)
        return element.is_enabled()

    def wait_for_selector(
        self, selector: str, state: str = "visible", timeout: Optional[int] = None
    ) -> Locator:
        return self.page.wait_for_selector(
            selector, state=state, timeout=timeout or self.timeout  # type: ignore
        )

    def take_screenshot(self, path: str) -> bytes:
        return self.page.screenshot(path=path, full_page=True)

    def get_attribute(self, selector: str, attribute: str) -> str | None:
        element: Locator = self.get_element(selector)
        return element.get_attribute(attribute)

    def select_option(self, selector: str, value: str | list[str]) -> list[str]:
        element: Locator = self.get_element(selector)
        return element.select_option(value)

    def check_checkbox(self, selector: str) -> None:
        element: Locator = self.get_element(selector)
        if not element.is_checked():
            element.check()

    def uncheck_checkbox(self, selector: str) -> None:
        element: Locator = self.get_element(selector)
        if element.is_checked():
            element.uncheck()

    def hover(self, selector: str) -> None:
        element: Locator = self.get_element(selector)
        element.hover()

    def press_key(self, key: str) -> None:
        self.page.keyboard.press(key)

    def get_page_title(self) -> str:
        return self.page.title()

    def get_page_url(self) -> str:
        return self.page.url

    def wait_for_page_load(self, timeout: Optional[int] = None) -> None:
        self.page.wait_for_load_state("networkidle", timeout=timeout or self.timeout)
    
    def wait_for_url(self, url_pattern: str, timeout: Optional[int] = None) -> None:
        """Wait for URL to match pattern."""
        self.page.wait_for_url(url_pattern, timeout=timeout or self.timeout, wait_until="networkidle")
    
    def is_on_page(self, path: str) -> bool:
        """Check if currently on a specific page path."""
        expected_url = self.build_url(path)
        current_url = self.page.url
        return current_url == expected_url or current_url.rstrip('/') == expected_url.rstrip('/')

    def verify_element_text(self, selector: str, expected_text: str) -> None:
        element: Locator = self.get_element(selector)
        expect(element).to_have_text(expected_text)

    def verify_element_visible(self, selector: str) -> None:
        element: Locator = self.get_element(selector)
        expect(element).to_be_visible()

    def verify_element_hidden(self, selector: str) -> None:
        element: Locator = self.get_element(selector)
        expect(element).to_be_hidden()

    def scroll_to_element(self, selector: str) -> None:
        element: Locator = self.get_element(selector)
        element.scroll_into_view_if_needed()

    def get_text_if_exists(self, selector: str, timeout: Optional[int] = None) -> str:
        """Get text content if element exists, return empty string otherwise."""
        try:
            element: Locator = self.get_element(selector)
            element.wait_for(state="visible", timeout=timeout or 1000)
            return element.text_content() or ""
        except Exception:
            return ""

    def select_option_by_text(self, selector: str, text: str) -> None:
        """Select option by visible text."""
        element: Locator = self.get_element(selector)
        element.select_option(label=text)