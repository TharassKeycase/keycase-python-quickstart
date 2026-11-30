from keycase_agent import keyword


from keywords.pre_condition import ensure_browser_session
from pages.orders.order_page import OrderPage
from utils.test_storage import get_browser_config

# Keycase plans usually pass parameter values as text, so numeric params are
# converted here instead of relying on the caller.


def _to_int(value, name: str) -> int:
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be a whole number, got {value!r}") from None


def _to_float(value, name: str) -> float:
    try:
        return float(str(value).strip().lstrip("$"))
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be a number, got {value!r}") from None


def _open_orders_page() -> OrderPage:
    """Load /orders fresh, so no half-filled form or remembered customer is left over."""
    page = ensure_browser_session()
    config = get_browser_config()
    order_page = OrderPage(page, config["base_url"])
    order_page.navigate_to(order_page.build_url(order_page.path))
    order_page.wait_until_not_loading()
    order_page.verify_loaded()
    return order_page


def _show_order(order_page: OrderPage, order_id: int) -> None:
    """Make sure the order's row is on screen (it may not be on the first page)."""
    if not order_page.is_order_displayed(order_id):
        order_page.search(str(order_id))
    if not order_page.is_order_displayed(order_id):
        raise AssertionError(f"Order #{order_id} not found")


@keyword("Add Order")
def add_order(customer_id: int, product_name: str, quantity: int) -> dict:
    """
    Create an order with one product for a customer in the CRM Demo App.

    `customer_id` is the customer's numeric id (e.g. the output of Add Customer),
    `product_name` must match a product name exactly, `quantity` must be > 0.

    Returns the new order id and its total.
    """
    customer_id = _to_int(customer_id, "customer_id")
    quantity = _to_int(quantity, "quantity")
    if quantity <= 0:
        raise ValueError(f"quantity must be greater than 0, got {quantity}")
    if not str(product_name or "").strip():
        raise ValueError("product_name must be provided")

    order_page = _open_orders_page()
    if not order_page.can_edit():
        raise AssertionError("Current user cannot add orders (Admin or Manager role required)")

    order_page.click_add_order()
    order_page.select_customer(customer_id)
    order_page.add_item(product_name, quantity)

    items = order_page.get_order_items()
    if len(items) != 1:
        raise AssertionError(f"Expected 1 item in the order form, found {len(items)}: {items}")
    expected_total = round(float(items[0]["price"]) * quantity, 2)
    form_total = order_page.get_form_total()
    if abs(form_total - expected_total) > 0.01:
        raise AssertionError(
            f"Order form total {form_total} does not match price x quantity {expected_total}"
        )

    order_page.submit_order(expected_toast=OrderPage.TOAST_ADDED)

    # The app does not show the new id; with the default sort (newest first)
    # it is the top row. Check it really is the order just created.
    order_id = order_page.get_first_order_id()
    if order_id is None:
        raise AssertionError("Order was submitted but no orders are listed")
    row_customer_id = order_page.get_order_customer_id(order_id)
    row_total = order_page.get_order_total(order_id)
    if row_customer_id != customer_id or abs(row_total - expected_total) > 0.01:
        raise AssertionError(
            f"Newest order #{order_id} does not match the order just created: "
            f"customer {row_customer_id} (expected {customer_id}), "
            f"total {row_total} (expected {expected_total})"
        )

    print(f"Order added successfully: #{order_id} for customer {customer_id}, total {row_total}")
    return {"order_id": order_id, "total": row_total}


@keyword("Delete Order")
def delete_order(order_id: int) -> None:
    """
    Delete an order in the CRM Demo App. The app deletes immediately (no confirmation).
    """
    if order_id in (None, ""):
        raise ValueError("order_id must be provided to delete an order")
    order_id = _to_int(order_id, "order_id")

    order_page = _open_orders_page()
    _show_order(order_page, order_id)
    order_page.delete_order(order_id)
    print(f"Order deleted successfully: #{order_id}")


SEARCH_VERIFY_CHECKS = {
    "none": lambda _count: True,
    "zero": lambda count: count == 0,
    "exactlyOne": lambda count: count == 1,
    "atLeastOne": lambda count: count >= 1,
    "moreThanOne": lambda count: count > 1,
}


@keyword("Search Orders")
def search_order(query: str, verify: str = "none") -> dict:
    """
    Search orders in the CRM Demo App by order id, customer name or customer email.

    `verify` optionally asserts on the number of matches:
      - "none"        : no assertion (default)
      - "zero"        : expect no matches
      - "exactlyOne"  : expect exactly one match
      - "atLeastOne"  : expect one or more matches
      - "moreThanOne" : expect more than one match

    Counts only the orders on the first table page (10 rows by default).
    Returns the matching order ids and count.
    """
    if verify not in SEARCH_VERIFY_CHECKS:
        raise ValueError(
            f"Invalid verify option: {verify!r}, can only be of type: {', '.join(SEARCH_VERIFY_CHECKS)}"
        )

    order_page = _open_orders_page()
    order_page.search(str(query))
    order_ids = order_page.get_order_ids()
    count = len(order_ids)
    print(f"Search Orders '{query}' matched {count} order(s): {order_ids}")

    if not SEARCH_VERIFY_CHECKS[verify](count):
        raise AssertionError(
            f"Search Orders verify={verify!r} failed for query {query!r}: "
            f"got {count} match(es) {order_ids}"
        )

    return {"count": count, "order_ids": order_ids}


@keyword("Verify Order")
def verify_order(order_id: int, expected_customer_id: str = "", expected_total: str = "") -> dict:
    """
    Verify an order row in the CRM Demo App. Only the expectations that are
    filled in are checked; an empty value means "don't check".

    Returns the order's customer id and total as shown in the table.
    """
    order_id = _to_int(order_id, "order_id")

    order_page = _open_orders_page()
    _show_order(order_page, order_id)
    actual_customer_id = order_page.get_order_customer_id(order_id)
    actual_total = order_page.get_order_total(order_id)

    errors = []
    if str(expected_customer_id).strip():
        expected = _to_int(expected_customer_id, "expected_customer_id")
        if actual_customer_id != expected:
            errors.append(f"customer id {actual_customer_id} (expected {expected})")
    if str(expected_total).strip():
        expected = _to_float(expected_total, "expected_total")
        if abs(actual_total - expected) > 0.01:
            errors.append(f"total {actual_total} (expected {expected})")
    if errors:
        raise AssertionError(f"Order #{order_id} mismatch: " + ", ".join(errors))

    print(f"Order #{order_id} verified: customer {actual_customer_id}, total {actual_total}")
    return {"customer_id": actual_customer_id, "total": actual_total}
