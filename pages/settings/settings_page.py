from __future__ import annotations

import re
from typing import Dict, List

from playwright.sync_api import Page

from pages.base_page import BasePage
from utils.helpers import safe_int


class SettingsPage(BasePage):
    """Page object for the CRM Demo App Settings page (robust, with confirm modal)."""

    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page, base_url)
        self.path: str = "/settings"

        # ----- Headings / sections -----
        self.header_h1: str = "role=heading[name='Settings']"
        self.section_db_reset_h2: str = "role=heading[name='Database Reset']"
        self.section_test_accounts_h6: str = "role=heading[name='Test Accounts (after reset)']"

        # ----- Alerts -----
        self.info_alert: str = "#settings-info-alert"
        self.warning_alert: str = "#settings-warning-alert"

        # ----- Summary list items -----
        # Prefer role/text based locators to avoid hashed classes
        self.summary_list: str = (
            "ul:has-text('Roles'):has-text('Users'):has-text('Customers')"
            ":has-text('Products'):has-text('Orders')"
        )
        self.item_roles: str = f"{self.summary_list} >> li:has-text('Roles')"
        self.item_users: str = f"{self.summary_list} >> li:has-text('Users')"
        self.item_customers: str = f"{self.summary_list} >> li:has-text('Customers')"
        self.item_products: str = f"{self.summary_list} >> li:has-text('Products')"
        self.item_orders: str = f"{self.summary_list} >> li:has-text('Orders')"

        # ----- Reset button (opens modal) -----
        self.btn_reset_db: str = "button:has-text('Reset Database')"

        # ----- Confirm modal (MUI Dialog) -----
        self.dialog_root: str = "div.MuiDialog-root[role='presentation']"
        self.dialog_backdrop: str = f"{self.dialog_root} .MuiBackdrop-root"
        self.dialog_paper: str = f"{self.dialog_root} .MuiDialog-paper[role='dialog']"
        self.dialog_title: str = "role=heading[name='Confirm Database Reset']"
        self.dialog_body_intro: str = "text=Are you sure you want to reset the entire database?"
        self.dialog_btn_cancel: str = "role=button[name='Cancel']"
        self.dialog_btn_confirm: str = "role=button[name='Yes, Reset Database']"

        # ----- Test accounts list -----
        self.test_accounts_list: str = "ul:near(:text('Test Accounts (after reset)'))"

        # Sidebar convenience
        self.sidebar_settings_btn: str = "#sidebar-nav-settings"

    # ---------------------------
    # Navigation
    # ---------------------------
    def navigate(self) -> None:
        super().navigate(self.path)
        self.wait_for_page_load()

    # ---------------------------
    # Verification
    # ---------------------------
    def verify_loaded(self) -> None:
        try:
            # Wait for page to load
            self.wait_for_page_load()
            
            # Debug: Check current URL
            current_url = self.page.url
            print(f"Current URL: {current_url}")
            
            # Try multiple selectors for the button
            selectors_to_try = [
                "button:has-text('Reset Database')",
                "button >> text=Reset Database",
                "[data-testid='RestoreIcon'] >> xpath=..",  # Parent of the icon
                "button.MuiButton-containedWarning:has-text('Reset')",
            ]
            
            found = False
            for selector in selectors_to_try:
                if self.is_visible(selector, timeout=2000):
                    print(f"Found button with selector: {selector}")
                    self.btn_reset_db = selector  # Update to working selector
                    found = True
                    break
            
            if not found:
                # Take screenshot for debugging
                self.page.screenshot(path="debug_settings_page.png")
                print("Screenshot saved as debug_settings_page.png")
                
                # Try to list all buttons on page
                buttons = self.page.locator("button").all_text_contents()
                print(f"All buttons on page: {buttons}")
                
                raise AssertionError("Settings page did not load - Reset Database button not found")
                
        except Exception as e:
            raise AssertionError(f"Settings page did not load all expected elements: {str(e)}") from e

    # ---------------------------
    # Actions (robust modal flow)
    # ---------------------------
    def open_reset_modal(self, timeout_ms: int = 10_000) -> None:
        """Clicks 'Reset Database' and waits for the confirm dialog to appear and be readable."""
        self._robust_click(self.btn_reset_db)
        # Wait for dialog root/paper to be visible
        self.page.locator(self.dialog_paper).wait_for(state="visible", timeout=timeout_ms)
        # Sanity-check dialog content
        self.verify_element_visible(self.dialog_title)
        self.verify_element_visible(self.dialog_body_intro)
        self.verify_element_visible(self.dialog_btn_cancel)
        self.verify_element_visible(self.dialog_btn_confirm)

    def confirm_reset(self, timeout_ms: int = 60_000) -> None:
        """
        Clicks 'Yes, Reset Database' in the modal, then waits until:
          - the dialog/backdrop disappear
          - network is idle (data reload finished)
          - page interactive again
        """
        self._robust_click(self.dialog_btn_confirm)

        # Modal should go away
        self._wait_dialog_disappear(timeout_ms=timeout_ms)

        # Let network settle (data rebuild, page updates)
        # Using generous timeout because reset may recreate data server-side.
        self.page.wait_for_load_state("networkidle", timeout=timeout_ms)

        # Ensure Settings page still shows core elements after reset
        self.verify_element_visible(self.header_h1)
        self.verify_element_visible(self.section_db_reset_h2)

    def cancel_reset(self, timeout_ms: int = 10_000) -> None:
        """Clicks 'Cancel' and waits for dialog to disappear."""
        self._robust_click(self.dialog_btn_cancel)
        self._wait_dialog_disappear(timeout_ms=timeout_ms)

    # ---------------------------
    # Reads
    # ---------------------------
    def get_summary_counts(self) -> Dict[str, int]:
        return {
            "roles": self._extract_leading_int(self.item_roles),
            "users": self._extract_leading_int(self.item_users),
            "customers": self._extract_leading_int(self.item_customers),
            "products": self._extract_leading_int(self.item_products),
            "orders": self._extract_leading_int(self.item_orders),
        }

    def get_test_accounts(self) -> List[str]:
        items = self.page.locator(f"{self.test_accounts_list} li .MuiListItemText-primary")
        n = items.count()
        usernames: List[str] = []
        for i in range(n):
            raw = (items.nth(i).inner_text() or "").strip()
            # Handles: "jane.user / test.user"
            parts = [p.strip() for p in re.split(r"[\/|,]", raw) if p.strip()]
            usernames.extend(parts)
        return usernames

    # ---------------------------
    # Helpers
    # ---------------------------
    def _extract_leading_int(self, selector: str) -> int:
        text = self.get_text(selector) or ""
        m = re.search(r"(\d+)", text)
        return safe_int(m.group(1) if m else "")

    def _robust_click(self, selector: str, timeout_ms: int = 15_000) -> None:
        """Scrolls into view, waits to be enabled, retries click if needed."""
        loc = self.page.locator(selector)
        loc.wait_for(state="visible", timeout=timeout_ms)
        try:
            loc.scroll_into_view_if_needed(timeout=timeout_ms)
        except Exception:
            # non-fatal; continue
            pass
        # Wait until not disabled
        self.page.wait_for_timeout(50)
        loc.click(timeout=timeout_ms, trial=True)  # preflight
        loc.click(timeout=timeout_ms)

    def _wait_dialog_disappear(self, timeout_ms: int = 30_000) -> None:
        """Waits for both dialog paper and backdrop to be detached/hidden."""
        # Backdrop disappears first or last depending on animation; wait for both.
        try:
            self.page.locator(self.dialog_paper).wait_for(state="hidden", timeout=timeout_ms)
        except Exception:
            # If still attached, wait for it to be detached
            self.page.locator(self.dialog_paper).wait_for(state="detached", timeout=timeout_ms)

        try:
            self.page.locator(self.dialog_backdrop).wait_for(state="hidden", timeout=timeout_ms)
        except Exception:
            self.page.locator(self.dialog_backdrop).wait_for(state="detached", timeout=timeout_ms)

    # ---------------------------
    # Convenience
    # ---------------------------
    def go_to_from_sidebar(self) -> None:
        self._robust_click(self.sidebar_settings_btn)
        self.verify_loaded()
