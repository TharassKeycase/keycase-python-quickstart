from urllib.parse import urlparse
from keycase_agent import keyword
from utils.test_storage import set_browser_config, get_base_url, set_test_user, get_browser_config, get_browser_session, set_browser_session, close_browser_session
from pages.base_page import BasePage
from pages.auth.login_page import LoginPage
from pages.dashboard.dashboard_page import DashboardPage
from playwright.sync_api import sync_playwright
from pages.settings.settings_page import SettingsPage
from pages.components.navbar import NavBarPage

def ensure_browser_session():
    """
    Ensure a browser session exists. Create one if not.
    Returns the current page instance.
    """
    session = get_browser_session()
    
    # Check if valid session exists
    if session['page'] and session['browser']:
        return session['page']
    
    # Get browser config
    config = get_browser_config()
    assert config is not None, "Browser config not set. Call ConfigBrowser first!"
    
    # Create new browser session
    p = sync_playwright().start()
    browser_type = getattr(p, config['browser_type'])
    browser = browser_type.launch(
        headless=config['headless'],
        slow_mo=config['slow_mo']
    )
    
    context = browser.new_context(
        viewport=config['viewport'],
        ignore_https_errors=config['ignore_https_errors']
    )
    
    page = context.new_page()
    
    # Store session for reuse
    set_browser_session(p, browser, context, page)
    
    return page

@keyword("ConfigBrowser")
def config_browser(url: str, browser: str = "chromium") -> None:
    # Validate browser type
    if browser not in ["chromium", "firefox", "webkit"]:
        raise ValueError(f"Invalid browser type: {browser}, can only be of type:  chromium, firefox, webkit")

    # Validate URL
    result = urlparse(url)
    if not all([result.scheme, result.netloc]):
        raise ValueError(f"Invalid URL: {url}")

    # Build config
    config = {
        "base_url": url,
        "browser_type": browser,
        "timeout": 30000,
        "headless": False,
        "slow_mo": 0,
        "viewport": {"width": 1920, "height": 1080},
        "ignore_https_errors": False,
        "video_recording": False,
        "screenshot_on_failure": True,
    }

    set_browser_config(config)

@keyword("Login")
def login(username: str = None, password: str = None, persist: bool = False, strategy: str = "ui") -> None:
    """
    Login to the application.
    Uses stored credentials if username/password not provided.
    """

    if strategy == "ui":
        # Ensure browser session exists (creates if needed)
        page = ensure_browser_session()
        
        config_browser = get_browser_config()
        login_page = LoginPage(page, config_browser['base_url'])
        login_page.navigate()  # Navigate to login page first
        login_page.verify_login_page_loaded()
        login_page.login(username, password)
        dashboard_page = DashboardPage(page, config_browser['base_url'])
        dashboard_page.verify_loaded()       

        #only persist if there are no assertion error 
        if(persist):
            set_test_user(username, password)
        else:
            set_test_user(username, password)   

    elif strategy == "api":
        #todo: implement api login
        pass
    else:
        raise ValueError(f"Invalid strategy: {strategy}")

@keyword("ResetData")
def reset_data():
    """
    Reset the data for the test run.
    """
    # Ensure browser session exists (creates if needed)
    page = ensure_browser_session()
    config = get_browser_config()
    settings_page = SettingsPage(page, config['base_url'])
    settings_page.navigate()
    settings_page.verify_loaded()
    settings_page.open_reset_modal()
    settings_page.confirm_reset()

@keyword("LogOut")
def log_out():
    """
    Log out of the application.
    """
    page = ensure_browser_session()
    config = get_browser_config()
    navbar_page = NavBarPage(page, config['base_url'])
    navbar_page.logout()

@keyword("GetCurrentPage")
def get_current_page():
    """Get the current page instance for use in other keywords."""
    return ensure_browser_session()

@keyword("CloseBrowser") 
def close_browser():
    """Close the browser and cleanup session."""
    from utils.test_storage import close_browser_session
    close_browser_session()
