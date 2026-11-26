from __future__ import annotations
from playwright.sync_api import Page
from pages.base_page import BasePage

class Sidebar(BasePage):
    """Reusable sidebar component."""

    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page, base_url)
        self.toggle_btn: str = "#sidebar-toggle-btn"
        self.nav_dashboard: str = "#sidebar-nav-dashboard"
        self.nav_customers: str = "#sidebar-nav-customers"
        self.nav_orders: str = "#sidebar-nav-orders"
        self.nav_products: str = "#sidebar-nav-products"
        self.nav_users: str = "#sidebar-nav-users"
        self.nav_profile: str = "#sidebar-nav-profile"
        self.nav_settings: str = "#sidebar-nav-settings"
        self.nav_docs: str = "#sidebar-nav-docs"
        self.nav_about: str = "#sidebar-about-btn"

    # Actions
    def toggle(self) -> None:
        self.click(self.toggle_btn)

    def open_dashboard(self) -> None:
        self.click(self.nav_dashboard)

    def open_customers(self) -> None:
        self.click(self.nav_customers)

    def open_orders(self) -> None:
        self.click(self.nav_orders)

    def open_products(self) -> None:
        self.click(self.nav_products)

    def open_users(self) -> None:
        self.click(self.nav_users)

    def open_profile(self) -> None:
        self.click(self.nav_profile)

    def open_settings(self) -> None:
        self.click(self.nav_settings)

    def open_api_docs(self) -> None:
        self.click(self.nav_docs)

    def open_about(self) -> None:
        self.click(self.nav_about)
