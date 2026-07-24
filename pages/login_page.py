from .base_page import BasePage
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
import os
import datetime


class LoginPage(BasePage):
    SIGN_IN_BUTTON = "//button[@class='sign-in-button']"
    HELLO_H1 = "//h1[contains(text(),'Hello')]"

    def login(self, url: str, username: str, password: str, mfa_wait: int = 60000) -> bool:
        self.page.goto(url)
        self.page.wait_for_selector(self.SIGN_IN_BUTTON, timeout=10000)
        self.page.click(self.SIGN_IN_BUTTON)
        # FIX 2: Wait for page stabilization after click
        self.page.wait_for_load_state("networkidle", timeout=10000)

        # Try to fill Microsoft-style login (email -> password)
        try:
            # email/login field - FIX 1: Use wait_for_selector with proper error handling
            email_selectors = ["input#i0116", "input[name='loginfmt']", "input[type='email']"]
            email_to_use = username if "@" in username else f"{username}@cybage.com"
            for sel in email_selectors:
                try:
                    el = self.page.wait_for_selector(sel, timeout=3000)
                    if el:
                        el.fill(email_to_use)
                        self.page.keyboard.press("Enter")
                        break
                except PlaywrightTimeoutError:
                    continue
                except Exception as e:
                    print(f"Email selector {sel} failed: {e}, trying next selector")
                    continue

            # password field - FIX 4: Increase timeout and use wait_for_selector
            pwd_selectors = ["input#i0118", "input[name='passwd']", "input[type='password']"]
            try:
                self.page.wait_for_selector(
                    ",".join(pwd_selectors), timeout=15000
                )
            except PlaywrightTimeoutError:
                pass
            for sel in pwd_selectors:
                try:
                    el = self.page.wait_for_selector(sel, timeout=3000)
                    if el:
                        el.fill(password)
                        self.page.keyboard.press("Enter")
                        break
                except (PlaywrightTimeoutError, Exception):
                    continue

            # Dismiss 'Stay signed in' if present - FIX 1: Use wait_for_selector with error handling
            try:
                stay_btn = self.page.wait_for_selector("input#idSIButton9, button#idSIButton9", timeout=3000)
                if stay_btn:
                    stay_btn.click()
            except (PlaywrightTimeoutError, Exception):
                pass
        except PlaywrightTimeoutError:
            # Could be a different SSO flow; continue and wait for post-login
            pass

        # NOTE: removed automatic click/evaluate/form.submit fallbacks for idSIButton9
        # Intentionally left artifact capture and SAML/ADFS handling; manual click will be used.

        # Capture artifacts (screenshot + HTML) when landing on Microsoft login.srf for debugging
        if "login.microsoftonline.com/login.srf" in self.page.url:
            print("ARTIFACT CAPTURE: current URL:", self.page.url)
            art_dir = os.path.join(os.getcwd(), "artifacts", "ms_login")
            try:
                os.makedirs(art_dir, exist_ok=True)
            except Exception as e:
                print("Failed creating artifacts dir:", e)
            ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            screenshot_path = os.path.join(art_dir, f"login_srf_{ts}.png")
            html_path = os.path.join(art_dir, f"login_srf_{ts}.html")
            # Attempt screenshot (may fail on some cross-origin frames)
            try:
                self.page.screenshot(path=screenshot_path, full_page=True)
                print("Saved screenshot:", screenshot_path)
            except Exception as e:
                print("Screenshot failed:", e)
            # Always try to save page HTML for DOM inspection
            try:
                html = self.page.content()
                with open(html_path, "w", encoding="utf-8") as f:
                    f.write(html)
                print("Saved page HTML:", html_path)
            except Exception as e:
                print("Failed saving HTML artifact:", e)

        # Additional SAML-specific handling: some flows POST to Microsoft SAML endpoint first
        # FIX 3: Use wait_for_function for URL detection
        try:
            self.page.wait_for_function("() => location.href.includes('login.microsoftonline.com') && location.href.includes('SAMLRequest')", timeout=5000)
            current = self.page.url
            if "login.microsoftonline.com" in current and "SAMLRequest" in current:
                # Ensure username is provided on this SAML entry page
                saml_email_selectors = ["input#i0116", "input[name='loginfmt']", "input[type='email']", "input[name='username']"]
                # use full cybage email if plain username provided
                saml_email = username if "@" in username else f"{username}@cybage.com"
                for sel in saml_email_selectors:
                    try:
                        el = self.page.wait_for_selector(sel, timeout=3000)
                        if el:
                            el.fill(saml_email)
                            self.page.keyboard.press("Enter")
                            break
                    except PlaywrightTimeoutError:
                        continue
        except (PlaywrightTimeoutError, Exception):
            pass

        # Handle ADFS (cybsso) credential page which appears after SAML redirect
        # wait for possible redirect to cybsso ADFS and fill username/password there
        try:
            # wait for ADFS redirect (allow more time)
            self.page.wait_for_function("() => location.href.includes('cybsso.cybage.com/adfs')", timeout=15000)
            # Fill ADFS fields - FIX 1: Use wait_for_selector with proper error handling
            adfs_user_selectors = ["input[name='username']", "input[name='UserName']", "input[id='userName']", "input[id='UserName']", "input[type='email']", "input[type='text']"]
            adfs_pass_selectors = ["input[name='password']", "input[id='Password']", "input[type='password']"]
            filled_user = False
            for sel in adfs_user_selectors:
                try:
                    el = self.page.wait_for_selector(sel, timeout=3000)
                    if el:
                        el.fill(username + "@cybage.com" if "@" not in username else username)
                        filled_user = True
                        break
                except (PlaywrightTimeoutError, Exception):
                    continue
            pwd_el = None
            for sel in adfs_pass_selectors:
                try:
                    el = self.page.wait_for_selector(sel, timeout=3000)
                    if el:
                        el.fill(password)
                        pwd_el = el
                        break
                except (PlaywrightTimeoutError, Exception):
                    continue
            # submit if possible; prefer clicking submit button, else press Enter on password field
            try:
                submit_btn = self.page.wait_for_selector("button[type='submit'], input[type='submit'], button#submit, button[name='btnSubmit'], input#submit", timeout=3000)
                if submit_btn:
                    submit_btn.click()
            except (PlaywrightTimeoutError, Exception):
                pass
            if pwd_el:
                try:
                    pwd_el.press("Enter")
                except Exception:
                    self.page.keyboard.press("Enter")
        except PlaywrightTimeoutError:
            # no ADFS redirect detected within short window; continue
            pass

        # Wait for final app landing: either URL contains '#/home' or HELLO_H1 appears
        try:
            self.page.wait_for_url("**/#/home", timeout=30000)
        except PlaywrightTimeoutError:
            # URL didn't change yet, try waiting for the Hello h1 briefly
            try:
                self.page.wait_for_selector(self.HELLO_H1, timeout=30000)
            except PlaywrightTimeoutError:
                # Capture artifacts on failure to help debugging
                try:
                    art_dir = os.path.join(os.getcwd(), "artifacts", "failure")
                    os.makedirs(art_dir, exist_ok=True)
                    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                    s_path = os.path.join(art_dir, f"failure_login_{ts}.png")
                    h_path = os.path.join(art_dir, f"failure_login_{ts}.html")
                    try:
                        self.page.screenshot(path=s_path, full_page=True)
                        print("Saved failure screenshot:", s_path)
                    except Exception as e:
                        print("Failure screenshot failed:", e)
                    try:
                        with open(h_path, "w", encoding="utf-8") as f:
                            f.write(self.page.content())
                        print("Saved failure page HTML:", h_path)
                    except Exception as e:
                        print("Failed saving failure HTML:", e)
                except Exception as e:
                    print("Error creating failure artifact dir:", e)
                raise AssertionError("Login did not complete within expected time")

        # Final verification: ensure Hello is visible
        try:
            self.page.wait_for_selector(self.HELLO_H1, timeout=5000)
            return True
        except PlaywrightTimeoutError:
            raise AssertionError("Post-login verification element not found")
