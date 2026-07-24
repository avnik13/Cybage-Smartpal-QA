import os
import pytest
from playwright.sync_api import sync_playwright


def pytest_addoption(parser):
    parser.addoption(
        "--browser",
        action="store",
        default="chromium",
        help="Browser: chromium|firefox|webkit",
    )
    parser.addoption(
        "--env",
        action="store",
        default="qa",
        help="Environment: qa|prod",
    )


@pytest.fixture(scope="session")
def playwright_instance():
    with sync_playwright() as p:
        yield p


# Environment configuration (can be overridden with environment variables)
QA_URL = os.getenv("QA_URL", "https://qa-smartpal.cybage.com")
PROD_URL = os.getenv("PROD_URL", "https://smartpal.cybage.com")
QA_USER = os.getenv("QA_USER", "avnik@cybage.com")
QA_PASSWORD = os.getenv("QA_PASSWORD", "Cybage@202607")


@pytest.fixture(scope="session")
def env(request):
    return request.config.getoption("--env")


@pytest.fixture(scope="session")
def qa_config(env):
    urls = {"qa": QA_URL, "prod": PROD_URL}
    return {"env": env, "url": urls.get(env, QA_URL), "username": QA_USER, "password": QA_PASSWORD}


@pytest.fixture(scope="session")
def browser(playwright_instance, request):
    browser_name = request.config.getoption("--browser")
    headless_env = os.getenv("HEADLESS", "true").lower()
    headless = headless_env not in ("0", "false", "no")
    browser = getattr(playwright_instance, browser_name).launch(headless=headless)
    yield browser
    browser.close()


@pytest.fixture
def page(browser):
    context = browser.new_context()
    page = context.new_page()
    yield page
    context.close()
