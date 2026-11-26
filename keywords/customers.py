from keycase_agent import keyword
from utils.test_storage import get_browser_config
from keywords.pre_condition import ensure_browser_session
from pages.customer.customer_page import CustomerPage

@keyword("AddCustomer")
def add_customer(name: str, email: str, address: str, city: str, country: str, phone: str) -> None:
    """
    Add a customer to the CRM Demo App.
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
    
    #return the customer id
    return {"customer_id": customer_page.get_customer_id_by_email(email)}

SEARCH_VERIFY_CHECKS = {
    "none": lambda _count: True,
    "zero": lambda count: count == 0,
    "exactlyOne": lambda count: count == 1,
    "atLeastOne": lambda count: count >= 1,
    "moreThanOne": lambda count: count > 1,
}

@keyword("SearchCustomer")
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
    print(f"SearchCustomer '{query}' matched {count} customer(s): {customer_ids}")

    if not SEARCH_VERIFY_CHECKS[verify](count):
        raise AssertionError(
            f"SearchCustomer verify={verify!r} failed for query {query!r}: "
            f"got {count} match(es) {customer_ids}"
        )

    return {"count": count, "customer_ids": customer_ids}


@keyword("DeleteCustomer")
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


@keyword("VerifyCustomerErrorFields")
def verify_customer_error_field(field: str, expected_message: str) -> None:	
    """
    Verify the required fields for a customer.
    """
    page = ensure_browser_session()
    config_browser = get_browser_config()
    customer_page = CustomerPage(page, config_browser['base_url'])
    customer_page.navigate()
    customer_page.verify_loaded()
    customer_page.verify_customer_error_field(field, expected_message)