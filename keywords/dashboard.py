from keycase_agent import keyword

from utils.test_storage import get_browser_config, get_value, set_value
from keywords.pre_condition import ensure_browser_session
from pages.dashboard.dashboard_page import DashboardPage

# The last counts read in this run, so a later check can say "+1"
LAST_COUNTS_KEY = "dashboard_counts"


def _check(label: str, expected: str, actual: int, previous: dict) -> str:
    """Return an error text, or "" when `actual` meets `expected`.

    `expected` is "" (not checked), a number ("20"), or a change since the
    previous reading in this run ("+1", "-1", "+0").
    """
    expected = str(expected or "").strip()
    if not expected:
        return ""
    if expected[0] in "+-":
        if label not in previous:
            raise ValueError(
                f"{label}={expected!r} compares with an earlier reading, but the dashboard "
                "has not been checked before in this run. Add a 'Verify Dashboard Counts' "
                "step (with empty values) before this one."
            )
        try:
            target = previous[label] + int(expected)
        except ValueError:
            raise ValueError(f"{label} must be a number or +N/-N, got {expected!r}") from None
        if actual != target:
            return f"{label} is {actual} (expected {previous[label]} {expected} = {target})"
        return ""
    try:
        target = int(expected)
    except ValueError:
        raise ValueError(f"{label} must be a number or +N/-N, got {expected!r}") from None
    if actual != target:
        return f"{label} is {actual} (expected {target})"
    return ""


@keyword("Verify Dashboard Counts")
def verify_dashboard_counts(
    customers: str = "", orders: str = "", products: str = "", users: str = ""
) -> dict:
    """
    Check the counts on the dashboard tiles (customers, orders, products, users).

    Each value can be:
      - empty  : not checked (just read and remembered)
      - "20"   : must be exactly 20
      - "+1"   : must be 1 more than the previous reading in this run (also "-1", "+0")

    Every call remembers the counts, so a typical check is:
    Verify Dashboard Counts (empty) -> Add Customer -> Verify Dashboard Counts (customers = +1)

    Returns the current counts.
    """
    page = ensure_browser_session()
    dashboard_page = DashboardPage(page, get_browser_config()["base_url"])
    dashboard_page.navigate_to(dashboard_page.build_url(dashboard_page.path))
    dashboard_page.verify_loaded()

    counts = {
        "customers": dashboard_page.get_customers_count(),
        "orders": dashboard_page.get_orders_count(),
        "products": dashboard_page.get_products_count(),
        "users": dashboard_page.get_users_count(),
    }
    previous = get_value(LAST_COUNTS_KEY) or {}
    expected = {"customers": customers, "orders": orders, "products": products, "users": users}
    errors = [e for e in (_check(k, expected[k], counts[k], previous) for k in counts) if e]

    set_value(LAST_COUNTS_KEY, counts)
    print(f"Dashboard counts: {counts}")
    if errors:
        raise AssertionError("Dashboard counts mismatch: " + "; ".join(errors))
    return counts
