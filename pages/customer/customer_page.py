from __future__ import annotations

from typing import Optional
from playwright.sync_api import Page, expect

from pages.base_page import BasePage
from utils.helpers import safe_int
import re
from typing import Dict, List

class CustomerPage(BasePage):
    """Page object for the CRM Demo App customer management page."""

    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page, base_url)
        self.path: str = "/customers"

        # ----- Header & Controls -----
        self.btn_add_customer: str = "#add-customer-button"
        self.input_search: str = "#search-filter-input"
        self.select_sort_by: str = "#sort-by-select"
        self.btn_sort_order_toggle: str = "#sort-order-toggle-btn"

        # ----- Table -----
        self.table_customers: str = "#customers-table"
        self.table_header: str = "#customers-table-header"
        self.table_rows: str = "tbody tr[id^='customer-row-']"

        # Row template (dynamic by id)
        self.row_name: str = "#customer-name-{}"
        self.row_email: str = "#customer-email-{}"
        self.row_city: str = "#customer-city-{}"
        self.row_edit_btn: str = "#edit-customer-{}"
        self.row_delete_btn: str = "#delete-customer-{}"

        # ----- Pagination -----
        self.pagination_rows_select: str = "#pagination-rows-select"
        self.pagination_first: str = "#pagination-first-page-btn"
        self.pagination_prev: str = "#pagination-prev-page-btn"
        self.pagination_next: str = "#pagination-next-page-btn"
        self.pagination_last: str = "#pagination-last-page-btn"

        self.pagination_info: str = "p.MuiTypography-body2.css-f1egar"
        self.pagination_page: str = "p.MuiTypography-body2.css-yqyp62"

        # ---------------------------
        # CRUD Customer Form
        # ---------------------------       
        self.form_title: str = "h1:has-text('ADD Customer')"

        # Inputs
        self.input_name: str = "#customer_name"
        self.input_email: str = "#customer_email"
        self.input_address: str = "#customer_address"
        self.input_city: str = "#customer_city"
        self.input_country: str = "#customer_country"
        self.input_phone: str = "#customer_phone"

        # Buttons
        self.btn_cancel_form: str = "#add-customer-button"   # changes to "Cancel" inside dialog
        self.btn_submit_form: str = "#add_customer_submit"

        # Error labels (helper texts)
        self.error_name: str = "#customer_name-helper-text"
        self.error_email: str = "#customer_email-helper-text"
        self.error_address: str = "#customer_address-helper-text"
        self.error_city: str = "#customer_city-helper-text"
        self.error_country: str = "#customer_country-helper-text"
        self.error_phone: str = "#customer_phone-helper-text"
        self.error_form_alert: str = "#customers-error-alert"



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
            self.verify_element_visible(self.btn_add_customer)
            # self.verify_element_visible(self.input_search)
            # self.verify_element_visible(self.table_customers)
            # self.verify_element_visible(self.table_header)
        except Exception as e:
            raise AssertionError("Customer page did not load all expected elements.") from e

    # ---------------------------
    # Actions
    # ---------------------------
    def click_add_customer(self) -> None:
        self.click(self.btn_add_customer)

    def search(self, text: str) -> None:
        """Clear any previous search, then search for `text`.

        The search box keeps its value while the browser stays on the page,
        so it is emptied and checked first, and the final value is checked
        to be exactly `text`.
        """
        box = self.page.locator(self.input_search)
        self.fill(self.input_search, "")
        expect(box).to_have_value("")
        if text:
            self.fill(self.input_search, text)
        expect(box).to_have_value(text)

    def sort_by(self, option_text: str) -> None:
        self.select_option_by_text(self.select_sort_by, option_text)

    def toggle_sort_order(self) -> None:
        self.click(self.btn_sort_order_toggle)

    def edit_customer(self, customer_id: int) -> None:
        self.click(self.row_edit_btn.format(customer_id))

    def delete_customer(self, customer_id: int) -> None:
        """Delete a customer and wait until it is really gone.

        The app deletes immediately (no confirmation). Waiting for the row to
        disappear matters: leaving the page right after the click can cancel
        the delete request.
        """
        row = self.page.locator(f"#customer-row-{customer_id}")
        self.page.locator(self.row_delete_btn.format(customer_id)).wait_for(state="visible", timeout=5000)
        self.click(self.row_delete_btn.format(customer_id))
        row.wait_for(state="detached", timeout=self.timeout)
        self.wait_for_page_load()


    # ---------------------------
    # Table reads
    # ---------------------------
    def get_customer_name(self, customer_id: int) -> str:
        return self.get_text(self.row_name.format(customer_id))

    def get_customer_email(self, customer_id: int) -> str:
        return self.get_text(self.row_email.format(customer_id))

    def get_customer_city(self, customer_id: int) -> str:
        return self.get_text(self.row_city.format(customer_id))

    def get_total_customers_displayed(self) -> int:
        return len(self.page.query_selector_all(self.table_rows))

    def get_customer_ids(self) -> List[int]:
        """Return the numeric customer ids currently displayed in the table (post-filter)."""
        rows = self.page.locator(self.table_rows)
        ids: List[int] = []
        for i in range(rows.count()):
            rid = rows.nth(i).get_attribute("id") or ""
            m = re.search(r"customer-row-(\d+)", rid)
            if m:
                ids.append(int(m.group(1)))
        return ids

    def get_customer_id_by_email(self, email: str) -> int:
        """
        Filters the table by unique email and returns the numeric customer id.
        Works regardless of pagination.
        """
        # Use the search box to narrow to the single row
        self.search(email)

        # Find the first row containing that email
        row = self.page.locator("tbody tr[id^='customer-row-']").filter(has_text=email).first
        row.wait_for(state="visible", timeout=5000)

        # Extract id from <tr id="customer-row-5">
        rid = row.get_attribute("id")  # e.g. 'customer-row-5'
        if not rid:
            raise AssertionError(f"Could not read row id for email {email!r}")

        m = re.search(r"customer-row-(\d+)", rid)
        if not m:
            raise AssertionError(f"Unexpected row id format: {rid!r}")

        return int(m.group(1))
    
    # ---------------------------
    # Form Reads
    # ---------------------------
    def get_name_error(self) -> str:
        return self.get_text(self.error_name)

    def get_email_error(self) -> str:
        return self.get_text(self.error_email)

    def get_address_error(self) -> str:
        return self.get_text(self.error_address)

    def get_city_error(self) -> str:
        return self.get_text(self.error_city)

    def get_country_error(self) -> str:
        return self.get_text_if_exists(self.error_country)

    def get_phone_error(self) -> str:
        return self.get_text_if_exists(self.error_phone)
 

    def get_form_alert(self) -> str:
        return self.get_text_if_exists(self.error_form_alert)
    
    def is_form_alert_visible(self) -> bool:
        return self.is_visible(self.error_form_alert)

    # ---------------------------
    # Pagination
    # ---------------------------
    def select_rows_per_page(self, value: str) -> None:
        self.select_option_by_text(self.pagination_rows_select, value)

    def go_to_first_page(self) -> None:
        self.click(self.pagination_first)

    def go_to_next_page(self) -> None:
        self.click(self.pagination_next)

    def go_to_prev_page(self) -> None:
        self.click(self.pagination_prev)

    def go_to_last_page(self) -> None:
        self.click(self.pagination_last)

    def get_pagination_info(self) -> str:
        return self.get_text(self.pagination_info)

    def get_pagination_page(self) -> str:
        return self.get_text(self.pagination_page)

   
    # ---------------------------
    # Form Actions
    # ---------------------------
    def fill_customer_form(
        self, name: str, email: str, address: str, city: str,
        country: Optional[str] = "", phone: Optional[str] = ""
    ) -> None:
        self.fill(self.input_name, name)
        self.fill(self.input_email, email)
        self.fill(self.input_address, address)
        self.fill(self.input_city, city)
        if country:
            self.fill(self.input_country, country)
        if phone:
            self.fill(self.input_phone, phone)

    def submit_customer_form(self) -> None:
        self.click(self.btn_submit_form)

    def cancel_customer_form(self) -> None:
        self.click(self.btn_cancel_form)

    def verify_customer_error_field(
    self,  
    field: str,
    expected_message: str,
) -> str:
        """
        Verifies a single field error after form submission.

        Args:
            name: Identifier for this check (e.g., "01_city_required")
            field: Which field to validate ("name", "email", "address", "city", "country", "phone")
            expected_message: The exact message you expect

        Returns:
            The actual observed error text (for logging or chaining)
        """
        # Ensure form is visible
        self.verify_element_visible(self.form_title)

        # Always submit to trigger errors
        self.submit_customer_form()

        # Map field → getter
        getters = {
            "name": self.get_name_error,
            "email": self.get_email_error,
            "address": self.get_address_error,
            "city": self.get_city_error,
            "country": self.get_country_error,
            "phone": self.get_phone_error,
        }

        if field not in getters:
            raise ValueError(f"[{field}] Unknown field '{field}'")

        actual = getters[field]() or ""

        if actual.strip() != expected_message.strip():
            raise AssertionError(
                f"[Error mismatch for field '{field}': "
                f"expected {expected_message!r}, got {actual!r}"
            )

        return actual

        