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

    def clear_login_form(self) -> None:
        self.fill(self.username_input, "")
        self.fill(self.password_input, "")

    def get_username_placeholder(self) -> str | None:
        return self.get_attribute(self.username_input, "placeholder")

    def get_password_placeholder(self) -> str | None:
        return self.get_attribute(self.password_input, "placeholder")