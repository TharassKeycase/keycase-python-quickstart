from keywords.pre_condition import config_browser, login, verify_login_fails, get_current_page, close_browser
from keywords.customers import add_customer, search_customer
from keywords.orders import add_order, delete_order, search_order, verify_order
from keywords.dashboard import verify_dashboard_counts

__all__ = [
    "config_browser", "login", "verify_login_fails", "get_current_page", "close_browser",
    "add_customer", "search_customer",
    "add_order", "delete_order", "search_order", "verify_order",
    "verify_dashboard_counts",
]


