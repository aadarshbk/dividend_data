"""
Sharesansar.com — Full Dividend History Scraper (Production Version)
"""

import time
import pandas as pd
from datetime import datetime

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager

# ── Configuration ─────────────────────────────────────────────────────────────

BASE_URL = "https://www.sharesansar.com/company/{symbol}"
HEADLESS = False

SYMBOLS = [
    "BNL", "SONA", "OMPL", "SYPNL", "RSML",
    "BNT", "GCIL", "UNL", "SARBTM", "SAIL",
    "SAGAR", "HDL", "SHIVAM"
]

DIVIDEND_BTN_XPATH = '//*[@id="btn_cdividend"]'

OUTPUT_FILE = f"mf_dividend_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

# ── Browser setup ─────────────────────────────────────────────────────────────

def build_driver():
    opts = Options()

    if HEADLESS:
        opts.add_argument("--headless=new")

    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--disable-blink-features=AutomationControlled")
    opts.add_argument("--window-size=1400,900")

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=opts)

    driver.execute_script(
        "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
    )

    return driver


# ── Scrape single symbol ──────────────────────────────────────────────────────

def scrape_symbol(driver, symbol):
    url = BASE_URL.format(symbol=symbol.lower())
    print(f"\n→ {symbol}")

    driver.get(url)
    wait = WebDriverWait(driver, 20)

    time.sleep(3)

    # Click dividend tab
    try:
        btn = wait.until(
            EC.element_to_be_clickable((By.XPATH, DIVIDEND_BTN_XPATH))
        )
        driver.execute_script("arguments[0].click();", btn)

    except:
        print(f"[!] Dividend tab not found for {symbol}")
        return pd.DataFrame()

    time.sleep(3)

    # Set entries to 50
    try:
        Select(
            wait.until(
                EC.element_to_be_clickable((By.NAME, "myTableC_length"))
            )
        ).select_by_visible_text("50")

        print("[✓] Set entries to 50")
        time.sleep(2)

    except:
        print("[!] Could not set entries")

    # Locate table
    try:
        table = wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "#cdividend table"))
        )
    except:
        print(f"[!] Table not found for {symbol}")
        return pd.DataFrame()

    headers = [th.text.strip() for th in table.find_elements(By.TAG_NAME, "th")]

    all_rows = []

    while True:
        table = driver.find_element(By.CSS_SELECTOR, "#cdividend table")

        rows = table.find_elements(By.CSS_SELECTOR, "tbody tr")

        for tr in rows:
            cells = [td.text.strip() for td in tr.find_elements(By.TAG_NAME, "td")]

            if not cells:
                continue

            if len(cells) == 1 and "No data available" in cells[0]:
                print(f"[!] No dividend data for {symbol}")
                return pd.DataFrame()

            while len(cells) < len(headers):
                cells.append("")

            all_rows.append(cells[:len(headers)])

        # Next page logic
        try:
            next_btn = driver.find_element(By.ID, "myTableC_next")

            if "disabled" in next_btn.get_attribute("class"):
                break

            driver.execute_script("arguments[0].click();", next_btn)
            time.sleep(2)

        except:
            break

    if not all_rows:
        return pd.DataFrame()

    df = pd.DataFrame(all_rows, columns=headers)

    df = df.drop_duplicates()
    df.insert(0, "Symbol", symbol)

    print(f"[✓] {len(df)} rows collected")

    return df


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("=" * 60)
    print("Sharesansar Full Dividend Scraper")
    print("=" * 60)

    driver = build_driver()
    all_frames = []

    try:
        for symbol in SYMBOLS:
            df = scrape_symbol(driver, symbol)

            if not df.empty:
                all_frames.append(df)

            time.sleep(2)

    finally:
        driver.quit()

    if all_frames:
        final_df = pd.concat(all_frames, ignore_index=True)

        final_df.to_csv(
            OUTPUT_FILE,
            index=False,
            encoding="utf-8-sig"
        )

        print(f"\n✅ Saved {len(final_df)} rows → {OUTPUT_FILE}")

    else:
        print("\nNo data collected")


if __name__ == "__main__":
    main()