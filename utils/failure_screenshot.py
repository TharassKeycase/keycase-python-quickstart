"""Screenshot on failure: attach what the browser showed when a step failed.

The hook runs on the execution thread right after a keyword raises, while the
browser is still open on the failing screen. The screenshot is attached to the
failed step and shows up with it in the Keycase run results (or is saved under
keycase-results/ when running locally).

Register it once from a run script, next to @BeforeRun / @AfterRun:

    from utils.failure_screenshot import install_failure_screenshots
    install_failure_screenshots()

It is not registered from keywords/ on purpose: hot reload re-imports those
modules, which would register the hook again on every reload.
"""
import re

from keycase_agent import OnStepFailure, attach
from keycase_agent.decorators import StepFailure, on_step_failure_hooks

from utils.test_storage import get_browser_config, get_browser_session

# The server accepts images up to 10 MB; very long pages can exceed that as a
# full-page PNG, so fall back to a JPEG of the visible area.
MAX_IMAGE_BYTES = 10 * 1024 * 1024
SCREENSHOT_TIMEOUT_MS = 5000


def screenshot_on_failure(failure: StepFailure) -> None:
    """Attach a screenshot of the current page to the failed step."""
    config = get_browser_config() or {}
    if not config.get("screenshot_on_failure", True):
        return

    page = get_browser_session()["page"]
    if page is None or page.is_closed():
        return  # the step failed before a browser was opened (or after it closed)

    name = f"step-{failure.step_order + 1}-{_slug(failure.keyword_name)}"
    try:
        image = page.screenshot(full_page=True, timeout=SCREENSHOT_TIMEOUT_MS)
        if len(image) > MAX_IMAGE_BYTES:
            image = page.screenshot(type="jpeg", quality=80, timeout=SCREENSHOT_TIMEOUT_MS)
            attach(image, name=f"{name}.jpg")
        else:
            attach(image, name=f"{name}.png")
    except Exception as e:  # never hide the real failure behind a screenshot problem
        print(f"Could not take a failure screenshot: {e}")


def install_failure_screenshots() -> None:
    """Register the hook (safe to call more than once)."""
    if any(getattr(h, "__name__", "") == screenshot_on_failure.__name__ for h in on_step_failure_hooks):
        return
    OnStepFailure(screenshot_on_failure)


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "step"
