from keycase_agent import keyword

from utils.test_storage import get_browser_config
from keywords.pre_condition import ensure_browser_session
from pages.customer.customer_page import CustomerPage

@keyword("Add Customer")
def add_customer(name: str, email: str, address: str, city: str, country: str, phone: str) -> dict:
    """
    Add a customer to the CRM Demo App.

    Any field can use generated test data, e.g. email = {{$randomEmail}},
    name = {{$randomName}}, or email = jane.{{$uniqueId}}@acme.com.

    Returns the new customer's id plus the name and email actually used, so
    later steps can work with generated values.
    """
    page = ensure_browser_session()
    config_browser = get_browser_config()
    customer_page = CustomerPage(page, config_browser['base_url'])
    customer_page.navigate()
    customer_page.verify_loaded()
    customer_page.click_add_customer()
    customer_page.fill_customer_form(name, email, address, city, country, phone)
    customer_page.submit_customer_form()
    assert not customer_page.is_form_alert_visible(), "Form alert is visible, showing errors" + \
        customer_page.get_form_alert()
    customer_page.search(email)
    print(f"Customer added successfully: {email}")
    
    # return the customer id, and the values used (they may have been generated)
    return {
        "customer_id": customer_page.get_customer_id_by_email(email),
        "name_output": name,
        "email_output": email,
    }

SEARCH_VERIFY_CHECKS = {
    "none": lambda _count: True,
    "zero": lambda count: count == 0,
    "exactlyOne": lambda count: count == 1,
    "atLeastOne": lambda count: count >= 1,
    "moreThanOne": lambda count: count > 1,
}

@keyword("Search Customers")
def search_customer(query: str, verify: str = "none") -> dict:
    """
    Search customers in the CRM Demo App by name, email, city, or address.

    `verify` optionally asserts on the number of matches:
      - "none"        : no assertion (default)
      - "zero"        : expect no matches
      - "exactlyOne"  : expect exactly one match
      - "atLeastOne"  : expect one or more matches
      - "moreThanOne" : expect more than one match

    Returns the matching customer ids and count.
    """
    if verify not in SEARCH_VERIFY_CHECKS:
        raise ValueError(
            f"Invalid verify option: {verify!r}, can only be of type: {', '.join(SEARCH_VERIFY_CHECKS)}"
        )

    page = ensure_browser_session()
    config_browser = get_browser_config()
    customer_page = CustomerPage(page, config_browser['base_url'])
    customer_page.navigate()
    customer_page.verify_loaded()
    customer_page.search(query)
    customer_page.page.wait_for_timeout(2000)  # allow client-side filter to apply
    customer_ids = customer_page.get_customer_ids()
    count = len(customer_ids)
    print(f"Search Customers '{query}' matched {count} customer(s): {customer_ids}")

    if not SEARCH_VERIFY_CHECKS[verify](count):
        raise AssertionError(
            f"Search Customers verify={verify!r} failed for query {query!r}: "
            f"got {count} match(es) {customer_ids}"
        )

    return {"count": count, "customer_ids": customer_ids}


@keyword("Delete Customer")
def delete_customer(id: str) -> None:
    """
    Delete a customer in the CRM Demo App.
    """
    if not id:
        raise ValueError("Customer id must be provided to delete a customer")
 
    page = ensure_browser_session()
    config_browser = get_browser_config()
    customer_page = CustomerPage(page, config_browser['base_url'])
    customer_page.navigate()
    customer_page.verify_loaded()
    customer_page.delete_customer(id)


@keyword("Verify Customer Field Error")
def verify_customer_error_field(field: str, expected_message: str, value: str = "") -> dict:
    """
    Verify the validation message of one field on the Add Customer form.

    Opens a fresh Add Customer form, types `value` into `field` (leave empty
    to test a required field), submits, and checks the message under the field.

    `field` is one of: name, email, address, city, country, phone.
    Messages in the demo app: "This field is required", "Email is required",
    "Invalid email address".
    """
    inputs = {
        "name": "input_name", "email": "input_email", "address": "input_address",
        "city": "input_city", "country": "input_country", "phone": "input_phone",
    }
    field = (field or "").strip().lower()
    if field not in inputs:
        raise ValueError(f"Unknown field {field!r}, can only be one of: {', '.join(inputs)}")

    page = ensure_browser_session()
    config_browser = get_browser_config()
    customer_page = CustomerPage(page, config_browser['base_url'])
    # Load the page fresh so the form starts closed and empty
    customer_page.navigate_to(customer_page.build_url(customer_page.path))
    customer_page.verify_loaded()
    customer_page.click_add_customer()
    if value:
        customer_page.fill(getattr(customer_page, inputs[field]), value)
    actual = customer_page.verify_customer_error_field(field, expected_message)
    print(f"Field {field!r} shows the expected message: {actual!r}")
    return {"message": actual}