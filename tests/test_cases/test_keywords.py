"""
Keyword Tests for Keycase Demo Automation.

These tests validate that keywords work correctly before deploying to Keycase.
Each test exercises keywords the same way Keycase would execute them.
"""
import pytest

from keywords.pre_condition import (
    config_browser,
    login,
    log_out,
    reset_data,
    close_browser,
    get_current_page,
)
from keywords.customers import (
    add_customer,
    delete_customer,
)


class TestConfigBrowserKeyword:
    """Tests for the Open Browser keyword."""

    @pytest.mark.smoke
    def test_config_browser_with_valid_url(self, base_url: str) -> None:
        """Open Browser should accept a valid URL."""
        config_browser(url=base_url, browser="chromium")

    @pytest.mark.regression
    def test_config_browser_with_invalid_url(self) -> None:
        """Open Browser should reject invalid URLs."""
        with pytest.raises(ValueError, match="Invalid URL"):
            config_browser(url="not-a-valid-url", browser="chromium")

    @pytest.mark.regression
    def test_config_browser_with_invalid_browser(self, base_url: str) -> None:
        """Open Browser should reject invalid browser types."""
        with pytest.raises(ValueError, match="Invalid browser type"):
            config_browser(url=base_url, browser="invalid_browser")

    @pytest.mark.regression
    @pytest.mark.parametrize("browser", ["chromium", "firefox", "webkit"])
    def test_config_browser_supported_browsers(self, base_url: str, browser: str) -> None:
        """Open Browser should accept all supported browser types."""
        config_browser(url=base_url, browser=browser)


class TestLoginKeyword:
    """Tests for the Log In keyword."""

    @pytest.mark.smoke
    def test_login_with_valid_credentials(self, base_url: str, test_credentials: dict) -> None:
        """Log In should succeed with valid credentials."""
        config_browser(url=base_url)
        login(
            username=test_credentials["username"],
            password=test_credentials["password"],
            strategy="ui"
        )

    @pytest.mark.regression
    def test_login_with_invalid_credentials(self, base_url: str) -> None:
        """Log In should fail with invalid credentials."""
        config_browser(url=base_url)
        with pytest.raises(AssertionError):
            login(username="invalid_user", password="invalid_password", strategy="ui")

    @pytest.mark.regression
    def test_login_with_invalid_strategy(self, base_url: str, test_credentials: dict) -> None:
        """Log In should reject invalid strategy."""
        config_browser(url=base_url)
        with pytest.raises(ValueError, match="Invalid strategy"):
            login(
                username=test_credentials["username"],
                password=test_credentials["password"],
                strategy="invalid_strategy"
            )


class TestLogOutKeyword:
    """Tests for the Log Out keyword."""

    @pytest.mark.smoke
    def test_logout_after_login(self, base_url: str, test_credentials: dict) -> None:
        """Log Out should successfully log out after login."""
        config_browser(url=base_url)
        login(
            username=test_credentials["username"],
            password=test_credentials["password"]
        )
        log_out()


class TestResetDataKeyword:
    """Tests for the Reset Test Data keyword."""

    @pytest.mark.regression
    def test_reset_data(self, base_url: str, test_credentials: dict) -> None:
        """Reset Test Data should reset application data."""
        config_browser(url=base_url)
        login(
            username=test_credentials["username"],
            password=test_credentials["password"]
        )
        reset_data()


class TestCustomerKeywords:
    """Tests for Customer keywords (Add Customer, Delete Customer)."""

    @pytest.mark.smoke
    def test_add_customer(self, base_url: str, test_credentials: dict) -> None:
        """Add Customer should create a new customer."""
        config_browser(url=base_url)
        login(
            username=test_credentials["username"],
            password=test_credentials["password"]
        )

        result = add_customer(
            name="John Doe",
            email="john.doe@example.com",
            address="123 Main Street",
            city="Amsterdam",
            country="Netherlands",
            phone="+31612345678"
        )

        assert result is not None
        assert "customer_id" in result

    @pytest.mark.regression
    def test_add_and_delete_customer(self, base_url: str, test_credentials: dict) -> None:
        """Add Customer and Delete Customer should work together."""
        config_browser(url=base_url)
        login(
            username=test_credentials["username"],
            password=test_credentials["password"]
        )

        # Add customer
        result = add_customer(
            name="Jane Smith",
            email="jane.smith@example.com",
            address="456 Oak Avenue",
            city="Rotterdam",
            country="Netherlands",
            phone="+31687654321"
        )

        customer_id = result["customer_id"]
        assert customer_id is not None

        # Delete the customer we just created
        delete_customer(id=str(customer_id))

    @pytest.mark.regression
    def test_delete_customer_requires_id(self, base_url: str, test_credentials: dict) -> None:
        """Delete Customer should require a customer ID."""
        config_browser(url=base_url)
        login(
            username=test_credentials["username"],
            password=test_credentials["password"]
        )

        with pytest.raises(ValueError, match="Customer id must be provided"):
            delete_customer(id="")


class TestKeywordWorkflow:
    """Tests for complete keyword workflows."""

    @pytest.mark.smoke
    def test_full_workflow(self, base_url: str, test_credentials: dict) -> None:
        """
        Test a complete workflow:
        Open Browser -> Log In -> Add Customer -> Delete Customer -> Log Out
        """
        # Setup browser
        config_browser(url=base_url, browser="chromium")

        # Log In
        login(
            username=test_credentials["username"],
            password=test_credentials["password"]
        )

        # Add a customer
        result = add_customer(
            name="Workflow Test User",
            email="workflow.test@example.com",
            address="789 Test Lane",
            city="Utrecht",
            country="Netherlands",
            phone="+31698765432"
        )

        # Delete the customer
        delete_customer(id=str(result["customer_id"]))

        # Logout
        log_out()

    @pytest.mark.regression
    def test_get_current_page_returns_page(self, base_url: str, test_credentials: dict) -> None:
        """Get Current Page should return the active page instance."""
        config_browser(url=base_url)
        login(
            username=test_credentials["username"],
            password=test_credentials["password"]
        )

        page = get_current_page()
        assert page is not None
