import os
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
    assert config is not None, "Browser config not set. Add an 'Open Browser' step before this one."
    
    # Create new browser session
    p = sync_playwright().start()
    browser_type = getattr(p, config['browser_type'])
    browser = browser_type.launch(
        headless=config['headless'],
        slow_mo=config['slow_mo'],
        # Containers often have a tiny /dev/shm (cloud platforms do not let you raise
        # it like `docker run --shm-size`); Chromium then crashes on larger pages.
        # This makes it use /tmp instead. Harmless elsewhere; Chromium only.
        args=["--disable-dev-shm-usage"] if config['browser_type'] == "chromium" else None,
    )
    
    context = browser.new_context(
        viewport=config['viewport'],
        ignore_https_errors=config['ignore_https_errors']
    )
    
    page = context.new_page()
    
    # Store session for reuse
    set_browser_session(p, browser, context, page)
    
    return page

def open_login_page(page, base_url: str) -> LoginPage:
    """
    Open the login page and make sure the login form shows.

    If the app redirects away from it, the browser is still logged in although
    the session could not be read (see LoginPage.get_logged_in_username): log
    out first, instead of failing on a login form that never appears.
    """
    login_page = LoginPage(page, base_url)
    navbar_page = NavBarPage(page, base_url)
    login_page.navigate_to(login_page.build_url(login_page.path))
    login_page.wait_for_login_form_or_app(navbar_page.navbar_logout_btn)
    if navbar_page.is_logged_in():
        print("The app is still logged in (its session could not be read); logging out first")
        navbar_page.logout()
        login_page.navigate_to(login_page.build_url(login_page.path))
    login_page.verify_login_page_loaded()
    return login_page

MAX_DELAY_MS = 5000


def headless_from_env() -> bool:
    """
    HEADLESS=true runs the browser without a window, e.g. in CI (GitHub Actions
    has no screen). Default: a visible browser, so you can watch it locally and in
    the live-view Docker image.
    """
    return os.getenv("HEADLESS", "false").strip().lower() in ("1", "true", "yes")
MAX_TYPING_DELAY_MS = 100


@keyword("Open Browser")
def config_browser(url: str, browser: str = "chromium", delay_ms: int = 0) -> None:
    """
    Set the target URL and browser for the steps that follow.

    `delay_ms` slows the run down for demos: Playwright pauses that many
    milliseconds before each action (click, typing, navigation), and text is
    typed one character at a time. 0 = full speed; 500-1000 works well for a
    live demo. The delay applies when the browser launches, so put it on the
    first Open Browser step of a run.
    """
    # Validate browser type
    if browser not in ["chromium", "firefox", "webkit"]:
        raise ValueError(f"Invalid browser type: {browser}, can only be of type:  chromium, firefox, webkit")

    # Validate URL
    result = urlparse(url)
    if not all([result.scheme, result.netloc]):
        raise ValueError(f"Invalid URL: {url}")

    # Validate delay (plans may send it as text)
    try:
        delay_ms = int(str(delay_ms).strip() or 0)
    except ValueError:
        raise ValueError(f"delay_ms must be a whole number of milliseconds, got {delay_ms!r}") from None
    if not 0 <= delay_ms <= MAX_DELAY_MS:
        raise ValueError(f"delay_ms must be between 0 and {MAX_DELAY_MS}, got {delay_ms}")

    session = get_browser_session()
    if session['browser'] and delay_ms != (get_browser_config() or {}).get("slow_mo", 0):
        print(f"Browser already running; delay_ms={delay_ms} takes effect when the browser next launches")

    # Build config
    config = {
        "base_url": url,
        "browser_type": browser,
        "timeout": 30000,
        "headless": headless_from_env(),
        "slow_mo": delay_ms,
        "typing_delay_ms": min(MAX_TYPING_DELAY_MS, delay_ms // 10),
        "viewport": {"width": 1920, "height": 1080},
        "ignore_https_errors": False,
        "video_recording": False,
        "screenshot_on_failure": True,
    }

    set_browser_config(config)

@keyword("Log In")
def login(username: str = None, password: str = None, persist: bool = False, strategy: str = "ui") -> None:
    """
    Login to the application.
    Uses stored credentials if username/password not provided.

    Works whatever state the browser is in:
      - nobody logged in          -> log in
      - same user already active  -> keep the session, no new login
      - another user is active    -> log out first, then log in as `username`
    """

    if strategy == "ui":
        # Ensure browser session exists (creates if needed)
        page = ensure_browser_session()

        config_browser = get_browser_config()
        base_url = config_browser['base_url']
        login_page = LoginPage(page, base_url)
        dashboard_page = DashboardPage(page, base_url)

        current_user = login_page.get_logged_in_username()
        if current_user and username and current_user == username:
            print(f"Already logged in as {current_user!r}, keeping the session")
            dashboard_page.navigate()
            dashboard_page.verify_loaded()
            set_test_user(username, password)
            return
        if current_user:
            print(f"Logged in as {current_user!r}; logging out to log in as {username!r}")
            navbar_page = NavBarPage(page, base_url)
            navbar_page.navigate()  # any app page shows the navbar
            navbar_page.logout()

        login_page = open_login_page(page, base_url)
        login_page.login(username, password)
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

@keyword("Verify Login Fails")
def verify_login_fails(username: str, password: str, expected_message: str = "") -> dict:
    """
    Try to log in and expect it to be rejected (e.g. wrong password or unknown user).

    Passes when no session is created and the app shows why: the error alert
    ("Invalid credentials...") or a field message ("Password must be at least
    6 characters"). If `expected_message` is given, the message must contain it.
    Logs out first if a session is active, so the attempt starts clean.

    Returns the error message shown.
    """
    page = ensure_browser_session()
    base_url = get_browser_config()['base_url']
    login_page = LoginPage(page, base_url)

    current_user = login_page.get_logged_in_username()
    if current_user:
        print(f"Logged in as {current_user!r}; logging out before the login attempt")
        navbar_page = NavBarPage(page, base_url)
        navbar_page.navigate()
        navbar_page.logout()

    # Load the login page fresh, so no message from an earlier attempt is left
    login_page = open_login_page(page, base_url)
    login_page.login(username, password)

    message = login_page.get_rejection_message()
    if not message:
        if login_page.get_logged_in_username():
            raise AssertionError(f"Login as {username!r} was expected to fail, but it succeeded")
        raise AssertionError("Login was not accepted, but no error message was shown")
    if expected_message and expected_message.strip().lower() not in message.lower():
        raise AssertionError(
            f"Login was rejected, but the message was {message!r} (expected it to contain {expected_message!r})"
        )
    if login_page.get_logged_in_username():
        raise AssertionError("An error was shown, but a session was still created")

    print(f"Login as {username!r} rejected as expected: {message!r}")
    return {"message": message}

@keyword("Reset Test Data")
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

@keyword("Log Out")
def log_out():
    """
    Log out of the application.
    """
    page = ensure_browser_session()
    config = get_browser_config()
    navbar_page = NavBarPage(page, config['base_url'])
    navbar_page.logout()

@keyword("Get Current Page")
def get_current_page():
    """Get the current page instance for use in other keywords."""
    return ensure_browser_session()

@keyword("Close Browser")
def close_browser():
    """Close the browser and cleanup session."""
    from utils.test_storage import close_browser_session
    close_browser_session()
