from __future__ import annotations

import re
from typing import Dict, List, Optional, Union

from playwright.sync_api import Locator, Page, expect

from pages.base_page import BasePage
from utils.helpers import safe_float, safe_int


class OrderPage(BasePage):
    """Page object for the CRM Demo App order management page (/orders).

    The page has two mutually exclusive modes:
      - list mode: search/sort bar, orders table, pagination
      - form mode: create/edit order form (the table is hidden)
    `#add-order-button` toggles between them ("Add Order" <-> "Cancel").
    Add/Edit/Delete are only rendered for Admin and Manager users.
    """

    # Toast messages shown by the app (react-hot-toast); the orders page has
    # no error alert element, so toasts are the only feedback.
    TOAST_ADDED = "Order added successfully"
    TOAST_EDITED = "Order edited successfully"
    TOAST_DELETED = "Order deleted successfully"

    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page, base_url)
        self.path: str = "/orders"

        # ----- Header & Controls -----
        self.btn_add_order: str = "#add-order-button"  # label switches to "Cancel" in form mode
        self.input_search: str = "#search-filter-input"
        self.btn_search_clear: str = "#search-clear-btn"
        self.select_sort_by: str = "#sort-by-select"
        self.btn_sort_order_toggle: str = "#sort-order-toggle-btn"

        # ----- Table -----
        self.table_orders: str = "#orders-table"
        self.table_header: str = "#orders-table-header"
        self.table_rows: str = "#orders-table tbody tr[id^='order-row-']"

        # Row template (dynamic by order id)
        self.row: str = "#order-row-{}"
        self.row_order_id: str = "#order-id-{}"
        self.row_customer_name: str = "#order-customer-name-{}"
        self.row_customer_id: str = "#order-customer-id-{}"
        self.row_total: str = "#order-total-{}"
        self.row_edit_btn: str = "#edit-order-{}"
        self.row_delete_btn: str = "#delete-order-{}"

        # ----- Empty states -----
        self.btn_add_first_order: str = "#add-first-order-btn"
        self.btn_clear_search_empty: str = "#clear-search-orders-btn"

        # ----- Pagination (shared component) -----
        self.pagination_rows_select: str = "#pagination-rows-select"
        self.pagination_first: str = "#pagination-first-page-btn"
        self.pagination_prev: str = "#pagination-prev-page-btn"
        self.pagination_next: str = "#pagination-next-page-btn"
        self.pagination_last: str = "#pagination-last-page-btn"

        # ----- Loading overlay -----
        self.loading_spinner: str = "[role='progressbar']"

        # ---------------------------
        # Order Form (create / edit)
        # ---------------------------
        self.form_title_create: str = "h1:text-is('Create New Order')"
        self.form_title_edit: str = "h1:text-is('Edit Order #{}')"
        self.alert_editing_info: str = "#orders-editing-info-alert"

        # Autocomplete inputs (MUI): click, type, then pick a role=option.
        # MUI puts the Autocomplete's id on the <input>, overriding the
        # TextField's "order-*-input" id from the source.
        self.input_customer: str = "#order-customer-select"
        self.input_product: str = "#order-product-select"
        self.autocomplete_options: str = "[role='listbox'] [role='option']"

        self.input_quantity: str = "#order-quantity-input"
        self.btn_add_to_order: str = "#add-to-order-btn"

        # Items table (dynamic by product id, except quantity which uses item id)
        self.table_items: str = "#order-items-table"
        self.items_rows: str = "#order-items-table tbody tr[id^='order-item-row-']"
        self.item_row: str = "#order-item-row-{}"
        self.item_product: str = "#order-item-product-{}"
        self.item_price: str = "#order-item-price-{}"
        self.item_total: str = "#order-item-total-{}"
        self.item_quantity_input: str = "#order-item-quantity-{}"  # order item id
        self.item_delete_btn: str = "#delete-order-item-{}"

        self.btn_submit_order: str = "#submit-order-btn"  # "Create Order" / "Update Order"

    # ---------------------------
    # Navigation
    # ---------------------------
    def navigate(self) -> None:
        super().navigate(self.path)
        self.wait_for_page_load()
        self.wait_until_not_loading()

    # ---------------------------
    # Verification
    # ---------------------------
    def verify_loaded(self) -> None:
        """Verify the page is in list mode: table present, or the empty state."""
        try:
            expect(
                self.page.locator(self.table_orders)
                .or_(self.page.get_by_text("No Orders Yet"))
                .or_(self.page.get_by_text("No Results Found"))
            ).to_be_visible(timeout=self.timeout)
        except Exception as e:
            raise AssertionError("Order page did not load all expected elements.") from e

    def verify_form_open(self, order_id: Optional[int] = None) -> None:
        """Verify the create form (or the edit form for `order_id`) is shown."""
        selector = (
            self.form_title_edit.format(order_id) if order_id is not None
            else self.form_title_create
        )
        self.verify_element_visible(selector)

    def can_edit(self) -> bool:
        """Add/Edit are only rendered for Admin and Manager users."""
        return self.page.locator(self.btn_add_order).count() > 0

    def wait_until_not_loading(self, timeout: Optional[int] = None) -> None:
        self.page.locator(self.loading_spinner).first.wait_for(
            state="hidden", timeout=timeout or self.timeout
        )

    def wait_for_toast(self, message: str, timeout: int = 10_000) -> None:
        self.page.get_by_text(message).first.wait_for(state="visible", timeout=timeout)

    # ---------------------------
    # List actions
    # ---------------------------
    def click_add_order(self) -> None:
        """Open the create form from list mode."""
        if self.page.locator(self.btn_add_first_order).is_visible():
            self.click(self.btn_add_first_order)
        else:
            self.click(self.btn_add_order)
        self.verify_form_open()

    def cancel_order_form(self) -> None:
        """Close the form (the add button reads "Cancel" in form mode)."""
        self.click(self.btn_add_order)
        self.verify_loaded()

    def search(self, text: str) -> None:
        """Search is server-side with a 500ms debounce; waits for the refresh."""
        self.fill(self.input_search, text)
        self.page.wait_for_timeout(600)  # let the debounce fire
        self.wait_for_page_load()
        self.wait_until_not_loading()

    def clear_search(self) -> None:
        if self.page.locator(self.btn_search_clear).is_visible():
            self.click(self.btn_search_clear)
        else:
            self.fill(self.input_search, "")
        self.page.wait_for_timeout(600)
        self.wait_for_page_load()
        self.wait_until_not_loading()

    def sort_by(self, option_text: str) -> None:
        """Sort by "Order ID", "Total", "Created Date" or "State" (MUI Select)."""
        self.click(self.select_sort_by)
        self.page.get_by_role("option", name=option_text, exact=True).click()
        self.wait_for_page_load()
        self.wait_until_not_loading()

    def toggle_sort_order(self) -> None:
        self.click(self.btn_sort_order_toggle)
        self.wait_for_page_load()
        self.wait_until_not_loading()

    def edit_order(self, order_id: int) -> None:
        self.click(self.row_edit_btn.format(order_id))
        self.verify_form_open(order_id)

    def delete_order(self, order_id: int) -> None:
        """Delete immediately: the app shows no confirmation dialog for orders."""
        row = self.page.locator(self.row.format(order_id))
        row.wait_for(state="visible", timeout=5000)
        self.click(self.row_delete_btn.format(order_id))
        row.wait_for(state="detached", timeout=self.timeout)

    # ---------------------------
    # Table reads
    # ---------------------------
    def get_order_ids(self) -> List[int]:
        """Numeric order ids shown on the current table page, top to bottom."""
        rows = self.page.locator(self.table_rows)
        ids: List[int] = []
        for i in range(rows.count()):
            rid = rows.nth(i).get_attribute("id") or ""
            m = re.search(r"order-row-(\d+)", rid)
            if m:
                ids.append(int(m.group(1)))
        return ids

    def get_first_order_id(self) -> Optional[int]:
        """Top row id. With the default sort (Created Date, desc) this is the newest order."""
        ids = self.get_order_ids()
        return ids[0] if ids else None

    def is_order_displayed(self, order_id: int) -> bool:
        return self.page.locator(self.row.format(order_id)).count() > 0

    def get_order_customer_name(self, order_id: int) -> str:
        return self.get_text(self.row_customer_name.format(order_id)).strip()

    def get_order_customer_id(self, order_id: int) -> int:
        return safe_int(self._strip_number(self.get_text(self.row_customer_id.format(order_id))))

    def get_order_total(self, order_id: int) -> float:
        return safe_float(self._strip_number(self.get_text(self.row_total.format(order_id))))

    def get_total_orders_displayed(self) -> int:
        return self.page.locator(self.table_rows).count()

    # ---------------------------
    # Form actions
    # ---------------------------
    def select_customer(self, customer: Union[int, str]) -> None:
        """Pick a customer by id (int or digit string) or by exact name.

        Options are labelled "{name} (ID: {id})". Selecting by id is the most
        reliable (e.g. the id returned by Add Customer). Changing the customer
        clears any items already added, so select the customer first.
        """
        customer_str = str(customer).strip()
        if customer_str.isdigit():
            search_text = f"(ID: {customer_str})"
            pattern = re.compile(rf"\(ID: {re.escape(customer_str)}\)$")
        else:
            search_text = customer_str
            pattern = re.compile(rf"^{re.escape(customer_str)} \(ID: \d+\)$")
        self._select_autocomplete(self.input_customer, search_text, pattern, f"customer {customer!r}")

    def select_product(self, product_name: str) -> None:
        """Pick a product by exact name. Options are labelled "{name} - ${price}"."""
        name = product_name.strip()
        pattern = re.compile(rf"^{re.escape(name)} - \$")
        self._select_autocomplete(self.input_product, name, pattern, f"product {product_name!r}")

    def set_quantity(self, quantity: int) -> None:
        self.fill(self.input_quantity, str(quantity))

    def add_item(self, product_name: str, quantity: int) -> None:
        """Select a product, set the quantity and click "Add to Order".

        Adding a product that is already in the order increases its quantity
        instead of adding a second row.
        """
        if quantity <= 0:
            raise ValueError(f"Quantity must be greater than 0, got {quantity}")
        self.select_product(product_name)
        self.set_quantity(quantity)
        add_btn = self.page.locator(self.btn_add_to_order)
        expect(add_btn).to_be_enabled()
        add_btn.click()
        self.page.locator(self.items_rows).filter(has_text=product_name).first.wait_for(
            state="visible", timeout=5000
        )

    def remove_item(self, product_id: int) -> None:
        row = self.page.locator(self.item_row.format(product_id))
        self.click(self.item_delete_btn.format(product_id))
        row.wait_for(state="detached", timeout=5000)

    def update_item_quantity(self, product_name: str, quantity: int) -> None:
        """Change the quantity of an item already in the order (found by product name)."""
        if quantity <= 0:
            raise ValueError(f"Quantity must be greater than 0, got {quantity}")
        row = self.page.locator(self.items_rows).filter(has_text=product_name).first
        row.wait_for(state="visible", timeout=5000)
        row.locator("input[type='number']").fill(str(quantity))

    def submit_order(self, expected_toast: Optional[str] = None) -> None:
        """Click "Create Order"/"Update Order" and wait for the list to come back.

        The form closes right away; the list then refreshes from the server.
        Pass `expected_toast` (e.g. OrderPage.TOAST_ADDED) to also assert the
        success message.
        """
        self.click(self.btn_submit_order)
        if expected_toast:
            self.wait_for_toast(expected_toast)
        self.page.locator(self.btn_submit_order).wait_for(state="hidden", timeout=self.timeout)
        self.wait_for_page_load()
        self.wait_until_not_loading()
        self.verify_loaded()

    # ---------------------------
    # Form reads
    # ---------------------------
    def get_order_items(self) -> List[Dict[str, Union[int, str, float]]]:
        """Items currently in the form: product_id, product_name, quantity, price, total."""
        rows = self.page.locator(self.items_rows)
        items: List[Dict[str, Union[int, str, float]]] = []
        for i in range(rows.count()):
            row = rows.nth(i)
            m = re.search(r"order-item-row-(\d+)", row.get_attribute("id") or "")
            if not m:
                continue
            product_id = int(m.group(1))
            items.append({
                "product_id": product_id,
                "product_name": (
                    row.locator(self.item_product.format(product_id))
                    .locator(".MuiTypography-body1").inner_text().strip()
                ),
                "quantity": safe_int(row.locator("input[type='number']").input_value()),
                "price": safe_float(self._strip_number(
                    row.locator(self.item_price.format(product_id)).inner_text())),
                "total": safe_float(self._strip_number(
                    row.locator(self.item_total.format(product_id)).inner_text())),
            })
        return items

    def get_form_total(self) -> float:
        """Sum of the line totals shown in the form."""
        return round(sum(float(item["total"]) for item in self.get_order_items()), 2)

    def is_submit_visible(self) -> bool:
        """The submit button only appears once at least one item is added."""
        return self.page.locator(self.btn_submit_order).is_visible()

    # ---------------------------
    # Pagination
    # ---------------------------
    def select_rows_per_page(self, value: str) -> None:
        """MUI Select with options 5, 10, 20, 50, 100."""
        self.click(self.pagination_rows_select)
        self.page.get_by_role("option", name=str(value), exact=True).click()
        self.wait_for_page_load()
        self.wait_until_not_loading()

    def go_to_first_page(self) -> None:
        self.click(self.pagination_first)
        self.wait_until_not_loading()

    def go_to_next_page(self) -> None:
        self.click(self.pagination_next)
        self.wait_until_not_loading()

    def go_to_prev_page(self) -> None:
        self.click(self.pagination_prev)
        self.wait_until_not_loading()

    def go_to_last_page(self) -> None:
        self.click(self.pagination_last)
        self.wait_until_not_loading()

    # ---------------------------
    # Helpers
    # ---------------------------
    def _select_autocomplete(
        self, input_selector: str, search_text: str, option_pattern: re.Pattern, what: str
    ) -> None:
        """Type into an MUI Autocomplete and click the option whose label matches."""
        field: Locator = self.page.locator(input_selector)
        field.wait_for(state="visible", timeout=self.timeout)
        field.click()
        self.fill(input_selector, search_text)  # typed visibly in demo mode
        option = self.page.locator(self.autocomplete_options).filter(has_text=option_pattern)
        try:
            option.first.wait_for(state="visible", timeout=5000)
        except Exception as e:
            raise AssertionError(f"No option found for {what} (searched {search_text!r})") from e
        if option.count() > 1:
            labels = option.all_inner_texts()
            raise AssertionError(f"Ambiguous {what}: {len(labels)} options match: {labels}")
        option.first.click()
        expect(field).to_have_value(option_pattern)

    @staticmethod
    def _strip_number(text: str) -> str:
        """'$1,234.50' -> '1234.50', '#12' -> '12'."""
        return re.sub(r"[^\d.\-]", "", text or "")
