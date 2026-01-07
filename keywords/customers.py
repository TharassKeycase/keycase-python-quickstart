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