"""Driver and host resolution for the e2e layer.

Since splent_framework 1.7.1 the framework itself can drive a Selenium Grid:
``initialize_driver`` attaches to ``SELENIUM_GRID_URL`` over
``webdriver.Remote``, and ``get_host_for_selenium_testing`` honours
``SELENIUM_TARGET_URL``. This module is now a thin product-level wrapper that
supplies uvlhub's defaults and its deterministic viewport, so the eight e2e
files keep a single import point.

What it adds on top of the framework helpers:

* Defaults for the grid and target URLs matching the container names that
  ``docker/docker-compose.dev.yml`` fixes, applied only under Docker and only
  when the variables are not already set.
* A pinned 1920x1080 window. Chrome nodes open at about 945px and firefox at
  about 1280px, and below the responsive breakpoint the sidebar collapses
  off-canvas, so an unpinned viewport makes the same test pass on one browser
  and fail on the other.
"""

import os

from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from splent_framework.environment.host import get_host_for_selenium_testing
from splent_framework.selenium.common import close_driver
from splent_framework.selenium.common import initialize_driver as _framework_driver

__all__ = ["close_driver", "get_host_for_selenium_testing", "initialize_driver"]

# Explicit container_name entries in the compose file, so these hold whatever
# project name the stack is brought up under. Only defaulted in Docker: a
# local run without a grid should keep launching a local browser.
if os.getenv("WORKING_DIR", "") == "/workspace/":
    os.environ.setdefault("SELENIUM_GRID_URL", "http://selenium_hub_container:4444")
    os.environ.setdefault("SELENIUM_TARGET_URL", "http://nginx_web_server_container")


def _headless_chrome_driver():
    """Launch headless Chrome with flags required on CI runners (e.g. ubuntu-24.04)."""
    options = ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    return webdriver.Chrome(options=options)


def initialize_driver(browser: str | None = None):
    selected_browser = (browser or os.getenv("SELENIUM_BROWSER", "chrome")).lower()
    use_headless_ci = (
        not os.getenv("SELENIUM_GRID_URL")
        and selected_browser == "chrome"
        and (os.getenv("CI", "").lower() == "true" or os.getenv("SELENIUM_HEADLESS") == "1")
    )
    driver = _headless_chrome_driver() if use_headless_ci else _framework_driver(browser)
    driver.set_window_size(1920, 1080)
    return driver
