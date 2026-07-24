import pytest
from pages.login_page import LoginPage


def test_sso_login_qa_only(page, qa_config):
    target_url = qa_config["url"]
    username = qa_config["username"]
    password = qa_config["password"]

    login = LoginPage(page)
    assert login.login(target_url, username, password, mfa_wait=60000)

    # Final assertion: landed on #/home and greeting present
    page.wait_for_url("**/#/home", timeout=20000)
    h1 = page.inner_text("//h1[contains(text(),'Hello')]")
    assert "Hello" in h1
