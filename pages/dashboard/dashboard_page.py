from __future__ import annotations

from typing import Optional

from playwright.sync_api import Page

from pages.base_page import BasePage
from utils.helpers import safe_int, safe_float

class DashboardPage(BasePage):
    """Page object for the CRM Demo App dashboard."""

    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page, base_url)
        self.path: str = "/"
      
        # ----- Dashboard header -----
        self.header_title: str = "role=heading[name='Dashboard']"
        self.header_welcome_subtitle: str = "text=/^Welcome back/i"

        # ----- Cards (top row) -----
        self.card_customers: str = "#dashboard-card-customers"
        self.card_orders: str = "#dashboard-card-orders"
        self.card_products: str = "#dashboard-card-products"
        self.card_users: str = "#dashboard-card-users"

        # Badges with counts
        self.count_customers: str = "#dashboard-count-customers .MuiChip-label"
        self.count_orders: str = "#dashboard-count-orders .MuiChip-label"
        self.count_products: str = "#dashboard-count-products .MuiChip-label"
        self.count_users: str = "#dashboard-count-users .MuiChip-label"

        # CTA buttons on cards
        self.btn_manage_customers: str = "#dashboard-manage-customers-btn"
        self.btn_manage_orders: str = "#dashboard-manage-orders-btn"
        self.btn_manage_products: str = "#dashboard-manage-products-btn"
        self.btn_manage_users: str = "#dashboard-manage-users-btn"

        # ----- Quick Stats -----
        self.quick_stats_section: str = "text=Quick Stats"
        self.card_total_revenue: str = "#dashboard-total-revenue-card"
        self.card_recent_orders: str = "#dashboard-recent-orders-card"
        self.card_avg_order_value: str = "#dashboard-avg-order-value-card"

        # Values inside quick stats cards
        # (the <h4> value is the number; we scope with descendant selector)
        self.val_total_revenue: str = "#dashboard-total-revenue-card h4"
        self.val_recent_orders: str = "#dashboard-recent-orders-card h4"
        self.val_avg_order_value: str = "#dashboard-avg-order-value-card h4"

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
            self.verify_element_visible(self.header_title)
            self.verify_element_visible(self.header_welcome_subtitle)

            # Top row cards
            self.verify_element_visible(self.card_customers)
            self.verify_element_visible(self.card_orders)
            self.verify_element_visible(self.card_products)
            self.verify_element_visible(self.card_users)

            # Quick stats section
            self.verify_element_visible(self.quick_stats_section)
            self.verify_element_visible(self.card_total_revenue)
            self.verify_element_visible(self.card_recent_orders)
            self.verify_element_visible(self.card_avg_order_value)

        except Exception as e:
            raise AssertionError("Dashboard page did not load all expected elements.") from e


    # ---------------------------
    # Actions (Cards)
    # ---------------------------
    def manage_customers(self) -> None:
        self.click(self.btn_manage_customers)

    def manage_orders(self) -> None:
        self.click(self.btn_manage_orders)

    def manage_products(self) -> None:
        self.click(self.btn_manage_products)

    def manage_users(self) -> None:
        self.click(self.btn_manage_users)

    # ---------------------------
    # Read values
    # ---------------------------
    def get_customers_count(self) -> int:
        return safe_int(self.get_text(self.count_customers))

    def get_orders_count(self) -> int:
        return safe_int(self.get_text(self.count_orders))

    def get_products_count(self) -> int:
        return safe_int(self.get_text(self.count_products))

    def get_users_count(self) -> int:
        return safe_int(self.get_text(self.count_users))

    def get_total_revenue(self) -> float:
        return safe_float(self.get_text(self.val_total_revenue))

    def get_recent_orders_30d(self) -> int:
        return safe_int(self.get_text(self.val_recent_orders))

    def get_avg_order_value(self) -> float:
        return safe_float(self.get_text(self.val_avg_order_value))

