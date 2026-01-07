from __future__ import annotations

import os
from dataclasses import dataclass
from enum import Enum
from typing import Any, Optional

from dotenv import load_dotenv

load_dotenv()


class Environment(Enum):
    DEV = "dev"
    QA = "qa"
    STAGING = "staging"
    PRODUCTION = "production"


class BrowserType(Enum):
    CHROMIUM = "chromium"
    FIREFOX = "firefox"
    WEBKIT = "webkit"


@dataclass
class BrowserConfig:
    browser_type: BrowserType
    headless: bool
    slow_mo: int
    timeout: int
    viewport_width: int
    viewport_height: int
    ignore_https_errors: bool
    video_recording: bool
    screenshot_on_failure: bool
    trace_recording: bool

@dataclass
class TestConfig:
    base_url: str
    environment: Environment
    retry_count: int
    parallel_workers: int
    test_timeout: int


class Config:
    def __init__(self) -> None:
        self.environment: Environment = self._get_environment()
        self.base_url: str = self._get_base_url()
        self.browser_config: BrowserConfig = self._get_browser_config()
        self.test_config: TestConfig = self._get_test_config()

    def _get_environment(self) -> Environment:
        env_str: str = os.getenv("TEST_ENV", "dev").lower()
        return Environment(env_str)

    def _get_base_url(self) -> str:
        urls: dict[Environment, str] = {
            Environment.DEV: os.getenv("DEV_URL", "https://dev.example.com"),
            Environment.QA: os.getenv("QA_URL", "https://qa.example.com"),
            Environment.STAGING: os.getenv("STAGING_URL", "https://staging.example.com"),
            Environment.PRODUCTION: os.getenv("PROD_URL", "https://example.com"),
        }
        return urls.get(self.environment, urls[Environment.DEV])

    def _get_browser_config(self) -> BrowserConfig:
        browser_str: str = os.getenv("BROWSER", "chromium").lower()
        browser_type: BrowserType = BrowserType(browser_str)
        
        return BrowserConfig(
            browser_type=browser_type,
            headless=os.getenv("HEADLESS", "false").lower() == "true",
            slow_mo=int(os.getenv("SLOW_MO", "0")),
            timeout=int(os.getenv("DEFAULT_TIMEOUT", "30000")),
            viewport_width=int(os.getenv("VIEWPORT_WIDTH", "1920")),
            viewport_height=int(os.getenv("VIEWPORT_HEIGHT", "1080")),
            ignore_https_errors=os.getenv("IGNORE_HTTPS_ERRORS", "false").lower() == "true",
            video_recording=os.getenv("VIDEO_RECORDING", "false").lower() == "true",
            screenshot_on_failure=os.getenv("SCREENSHOT_ON_FAILURE", "true").lower() == "true",
            trace_recording=os.getenv("TRACE_RECORDING", "false").lower() == "true",
        )

    def _get_test_config(self) -> TestConfig:
        return TestConfig(
            base_url=self.base_url,
            environment=self.environment,
            retry_count=int(os.getenv("RETRY_COUNT", "2")),
            parallel_workers=int(os.getenv("PARALLEL_WORKERS", "4")),
            test_timeout=int(os.getenv("TEST_TIMEOUT", "60000")),
        )

    def get_browser_launch_options(self) -> dict[str, Any]:
        return {
            "headless": self.browser_config.headless,
            "slow_mo": self.browser_config.slow_mo,
        }

    def get_context_options(self) -> dict[str, Any]:
        options: dict[str, Any] = {
            "viewport": {
                "width": self.browser_config.viewport_width,
                "height": self.browser_config.viewport_height,
            },
            "ignore_https_errors": self.browser_config.ignore_https_errors,
            "base_url": self.base_url,
        }
        
        if self.browser_config.video_recording:
            options["record_video_dir"] = "reports/videos"
            options["record_video_size"] = {
                "width": self.browser_config.viewport_width,
                "height": self.browser_config.viewport_height,
            }
        
        return options


config: Config = Config()