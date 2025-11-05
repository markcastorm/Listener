"""
Auto-generated Selenium script
Generated: 2025-11-05 13:20:28
Source: recorder_output\run_20251105_131449\interaction_log.json
"""

import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import undetected_chromedriver as uc


def setup_driver():
    """Initialize WebDriver"""
    driver = uc.Chrome()
    driver.implicitly_wait(10)
    return driver


def main():
    """Auto-generated from recorded session"""
    driver = setup_driver()
    wait = WebDriverWait(driver, 20)

    try:
        # Step 1: Navigate to page
        print("Navigating to https://www.bancaditalia.it/compiti/operazioni-mef/risultati-aste/index.html...")
        driver.get("https://www.bancaditalia.it/compiti/operazioni-mef/risultati-aste/index.html")
        time.sleep(2)  # Wait for page to load

        # Step 2: Click element
        print("Clicking: ...")
        # Using parent element with ID: cb-AcceptAll
        element = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "#cb-AcceptAll")))
        element.click()
        time.sleep(2)  # Wait for action to complete

        # Step 3: Click element
        print("Clicking: Aste dell'anno corrente al 31.10.2025ZIP 40 KB...")
        element = wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Aste dell'anno corrente al 31.10.2025ZIP 40 KB")))
        element.click()
        time.sleep(2)  # Wait for action to complete


        print("Script completed successfully!")

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

    finally:
        print("Closing browser...")
        driver.quit()


if __name__ == "__main__":
    main()
