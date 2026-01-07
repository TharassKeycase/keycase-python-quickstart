from __future__ import annotations

from typing import Optional
from playwright.sync_api import Page

from pages.base_page import BasePage

class NavBarPage(BasePage):
    """
    Top navbar actions for the KeyCase demo app.   
    """
    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page, base_url)

        # ---------- Navbar ----------
        self.navbar_logo: str = "#navbar-logo"
        self.navbar_logout_btn: str = "#navbar-logout-btn"
      
    # ---------------------------
    # Verification
    # ---------------------------
    def verify_loaded(self) -> None:
        """
        Verifies the navbar & sidebar skeleton is present.       
        """
        try:
            self.verify_element_visible(self.navbar_logo)
            self.verify_element_visible(self.navbar_logout_btn)      
        except Exception as e:
            raise AssertionError("Navbar page did not load all expected elements.") from e
      

    # ---------------------------
    # Actions (Navbar / Sidebar)
    # ---------------------------
    def logout(self) -> None:
        self.click(self.navbar_logout_btn)
        # Wait for logout redirect to login page
        self.page.wait_for_url("**/login", wait_until="networkidle")
  
    # ---------------------------
    # Helpers
    # ---------------------------
    def is_logged_in(self) -> bool:
        """Cheap check: logout button visible means session UI is up."""
        return self.is_visible(self.navbar_logout_btn)

    def is_user_badge_visible(self, user_name: str) -> bool:
        selector = f"text={user_name}"
        return self.is_visible(selector)

