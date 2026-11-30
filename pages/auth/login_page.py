from __future__ import annotations

from typing import Optional

from playwright.sync_api import Page

from pages.base_page import BasePage

class LoginPage(BasePage):
    """Login page object."""

    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page, base_url)
        self.path: str = "/login"
        
        # Locators
        self.username_input: str = "#username"
        self.password_input: str = "#password"
        self.login_button: str = "button[type='submit']"        
        self.error_alert: str = "#login-error-alert"
        # Field rules checked in the browser (required, min length) show here
        self.username_error: str = "#username-helper-text"
        self.password_error: str = "#password-helper-text"
        self.error_message: str = "#login-error-alert .MuiAlert-message"
        self.success_message: str = "#login-success-alert .MuiAlert-message"
        self.welcome_text: str = "text=Sign in to your account to continue"
       

    def navigate(self) -> None:
        super().navigate(self.path)
        self.wait_for_page_load()

    def login(self, username: str, password: str) -> None:
        self.enter_username(username)
        self.enter_password(password)
              
        
        self.click_login_button()

    def enter_username(self, username: str) -> None:
        self.fill(self.username_input, username)

    def enter_password(self, password: str) -> None:
        self.fill(self.password_input, password)

    def click_login_button(self) -> None:
        self.click(self.login_button)
        self.wait_for_page_load()
   

    def get_error_message(self) -> str:
        if self.is_visible(self.error_message):
            return self.get_text(self.error_message)
        return ""

    def get_success_message(self) -> str:
        if self.is_visible(self.success_message):
            return self.get_text(self.success_message)
        return ""

    def is_login_button_enabled(self) -> bool:
        return self.is_enabled(self.login_button)

    def is_error_displayed(self) -> bool:
        return self.is_visible(self.error_alert, timeout=5000)

    def is_success_displayed(self) -> bool:
        return self.is_visible(self.success_message, timeout=5000)

    def verify_login_page_loaded(self) -> None:
        """Verify all essential elements are present."""
        self.verify_element_visible(self.welcome_text)
        self.verify_element_visible(self.username_input)
        self.verify_element_visible(self.password_input)
        self.verify_element_visible(self.login_button)
        self.verify_element_visible(self.welcome_text)

    def get_rejection_message(self, timeout: int = 10_000) -> str:
        """Wait for the login to be rejected and return the message shown.

        A login can be rejected two ways: the server refuses the credentials
        (error alert), or a field rule stops the form from being sent (message
        under the username/password field). Returns "" if neither appears.
        """
        any_error = (
            self.page.locator(self.error_alert)
            .or_(self.page.locator(self.username_error))
            .or_(self.page.locator(self.password_error))
        )
        try:
            any_error.first.wait_for(state="visible", timeout=timeout)
        except Exception:
            return ""
        messages = [
            self.page.locator(s).inner_text().strip()
            for s in (self.error_alert, self.username_error, self.password_error)
            if self.page.locator(s).is_visible()
        ]
        return " | ".join(m for m in messages if m)

    def get_logged_in_username(self) -> Optional[str]:
        """Username of the active session, or None when nobody is logged in.

        Reads the app's NextAuth session endpoint through the browser context,
        so it sees the same cookies as the page. Returns None if the session
        can't be read.
        """
        try:
            response = self.page.request.get(self.build_url("api/auth/session"))
            if not response.ok:
                return None
            username = (response.json() or {}).get("username")
            return str(username) if username else None
        except Exception:
            return None

    def clear_login_form(self) -> None:
        self.fill(self.username_input, "")
        self.fill(self.password_input, "")

    def get_username_placeholder(self) -> str | None:
        return self.get_attribute(self.username_input, "placeholder")

    def get_password_placeholder(self) -> str | None:
        return self.get_attribute(self.password_input, "placeholder")