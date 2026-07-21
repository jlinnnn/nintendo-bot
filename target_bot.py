"""
Target Nintendo Switch add-to-cart automation.

Searches Target.com for a configured product, opens the product page,
adds it to the cart, and dismisses the protection-plan modal.

Usage:
    python target_bot.py
    python target_bot.py --product "Neon Blue and Neon Red" --headless
    python target_bot.py --watch --interval 30
"""

from __future__ import annotations

import argparse
import pathlib
import sys
import time

from selenium import webdriver
from selenium.common.exceptions import (
    StaleElementReferenceException,
    TimeoutException,
    WebDriverException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

# === Defaults ===
DEFAULT_PRODUCT = "Neon Blue and Neon Red"
DEFAULT_URL = (
    "https://www.target.com/s?searchTerm=nintendo+switch+2"
    "&category=0%7CAll%7Cmatchallpartial%7Call+categories&searchTermRaw=nintendo"
)

# Offline demo storefront bundled with the repo (same selectors as the live site).
DEMO_URL = (pathlib.Path(__file__).parent / "demo" / "store" / "search.html").as_uri()

ADD_TO_CART_XPATH = "//button[contains(., 'Add to cart')]"
DECLINE_COVERAGE_XPATH = "//button[contains(., 'Decline coverage')]"
PRODUCT_LINK_XPATH = "//a[contains(@href, '/p/')]"


def build_driver(headless: bool = False) -> webdriver.Chrome:
    """Create a configured Chrome WebDriver."""
    options = webdriver.ChromeOptions()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1280,1024")
    # Reduce the most obvious automation fingerprint.
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)

    driver = webdriver.Chrome(options=options)
    if not headless:
        driver.maximize_window()
    return driver


def find_product(driver: webdriver.Chrome, name: str, max_scrolls: int = 10):
    """Scroll the search results looking for a product whose text contains `name`."""
    for _ in range(max_scrolls):
        for link in driver.find_elements(By.XPATH, PRODUCT_LINK_XPATH):
            try:
                if name in link.text:
                    print(f"[+] Matched: {link.text}")
                    return link
            except StaleElementReferenceException:
                continue
        driver.execute_script("window.scrollBy(0, 1000);")
        time.sleep(0.5)
    return None


def click_when_ready(
    driver: webdriver.Chrome,
    xpath: str,
    timeout: int = 10,
    retries: int = 3,
) -> bool:
    """Locate an element fresh and JS-click it, retrying on stale references.

    Re-locating on every attempt is what fixes the original
    ``stale element reference`` crash: the button is fetched again
    immediately before each click instead of being reused after the
    DOM has re-rendered.
    """
    for attempt in range(1, retries + 1):
        try:
            element = WebDriverWait(driver, timeout).until(
                EC.element_to_be_clickable((By.XPATH, xpath))
            )
            driver.execute_script(
                "arguments[0].scrollIntoView({block: 'center'});", element
            )
            time.sleep(0.2)
            driver.execute_script("arguments[0].click();", element)
            return True
        except StaleElementReferenceException:
            print(f"[!] Stale element, retrying ({attempt}/{retries})...")
            time.sleep(0.5)
        except TimeoutException:
            return False
    return False


def add_to_cart(driver: webdriver.Chrome, url: str, product: str) -> bool:
    """Run one full attempt: search -> open product -> add to cart -> decline coverage.

    Returns True if the item was added to the cart.
    """
    driver.get(url)

    print(f"[*] Searching for: {product}")
    product_element = find_product(driver, product)
    if not product_element:
        print("[-] Product not found after scrolling.")
        return False

    driver.execute_script(
        "arguments[0].scrollIntoView({block: 'center'});", product_element
    )
    WebDriverWait(driver, 5).until(EC.element_to_be_clickable(product_element))
    driver.execute_script("arguments[0].click();", product_element)

    # Follow the product into a new tab if one opened.
    if len(driver.window_handles) > 1:
        driver.switch_to.window(driver.window_handles[-1])

    if not click_when_ready(driver, ADD_TO_CART_XPATH, timeout=10):
        print("[-] Could not add to cart (button never became clickable).")
        return False
    print("[+] Add to cart clicked.")

    # The protection-plan modal is optional; absence is not a failure.
    if click_when_ready(driver, DECLINE_COVERAGE_XPATH, timeout=6, retries=2):
        print("[+] Declined protection plan.")
    else:
        print("[*] No protection modal appeared.")

    return True


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--product", default=DEFAULT_PRODUCT, help="Product name to match.")
    parser.add_argument("--url", default=DEFAULT_URL, help="Target search results URL.")
    parser.add_argument("--headless", action="store_true", help="Run Chrome headless.")
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run against the bundled offline mock storefront instead of Target.",
    )
    parser.add_argument(
        "--watch",
        action="store_true",
        help="Keep retrying until the item is added to the cart.",
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=30,
        help="Seconds between attempts when using --watch.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    url = DEMO_URL if args.demo else args.url
    if args.demo:
        print("[*] Demo mode: using bundled offline storefront.")

    driver = build_driver(headless=args.headless)

    try:
        while True:
            try:
                if add_to_cart(driver, url, args.product):
                    print("[✓] Done. Item is in the cart — complete checkout manually.")
                    if not args.watch:
                        return 0
                    return 0
            except WebDriverException as exc:
                print(f"[-] Browser error: {exc.msg or exc}")

            if not args.watch:
                return 1

            print(f"[*] Retrying in {args.interval}s...")
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\n[*] Interrupted by user.")
        return 130
    finally:
        driver.quit()


if __name__ == "__main__":
    sys.exit(main())
