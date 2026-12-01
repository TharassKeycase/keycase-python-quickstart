from __future__ import annotations

from typing import Optional
from urllib.parse import urlparse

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

        Reads the app's NextAuth session endpoint. When the page is on the app,
        the request is made by the browser itself (fetch in the page), so it uses
        the same cookies, proxy and certificates as the page. Playwright's
        page.request is sent from Playwright's own process instead: on machines
        with a company proxy or HTTPS scanning (common on Windows) it can fail
        while the page works, which made a logged-in browser look logged out.
        """
        session_url = self.build_url("api/auth/session")
        if self._page_is_on_app():
            try:
                session = self.page.evaluate(
                    """async (url) => {
                        const response = await fetch(url, { credentials: "same-origin", headers: { Accept: "application/json" } });
                        return response.ok ? await response.json() : null;
                    }""",
                    session_url,
                )
                return self._username_from(session)
            except Exception as error:
                print(f"Could not read the session in the browser ({error}); trying a direct request")

        # Page not on the app yet (a fresh browser): a direct request with the
        # context's cookies. A fresh browser has no session cookie anyway.
        try:
            response = self.page.request.get(session_url)
            if not response.ok:
                print(f"Could not read the session: HTTP {response.status}; assuming nobody is logged in")
                return None
            return self._username_from(response.json())
        except Exception as error:
            print(f"Could not read the session ({error}); assuming nobody is logged in")
            return None

    def _page_is_on_app(self) -> bool:
        app, page = urlparse(self.base_url), urlparse(self.page.url or "")
        return (page.scheme, page.netloc) == (app.scheme, app.netloc)

    @staticmethod
    def _username_from(session: object) -> Optional[str]:
        username = session.get("username") if isinstance(session, dict) else None
        return str(username) if username else None

    def wait_for_login_form_or_app(self, app_selector: str, timeout: int = 10_000) -> None:
        """Wait until the login form shows, or the app (when the login page
        redirected an already logged-in browser away)."""
        try:
            self.page.locator(self.username_input).or_(self.page.locator(app_selector)).first.wait_for(
                state="visible", timeout=timeout
            )
        except Exception:
            pass  # verify_login_page_loaded reports what is missing

    def clear_login_form(self) -> None:
        self.fill(self.username_input, "")
        self.fill(self.password_input, "")

    def get_username_placeholder(self) -> str | None:
        return self.get_attribute(self.username_input, "placeholder")

    def get_password_placeholder(self) -> str | None:
        return self.get_attribute(self.password_input, "placeholder")