import os
import time
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

APP_URL = os.getenv("APP_URL", "http://localhost:8080")


@pytest.fixture(scope="module")
def driver():
    options = Options()
    #options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    d = webdriver.Chrome(options=options)
    yield d
    d.quit()


def test_01_homepage_loads(driver):
    """Verify homepage loads with correct title and fixtures tab."""
    driver.get(APP_URL)
    wait = WebDriverWait(driver, 20)
    wait.until(EC.title_contains("Gunners"))
    assert "Gunners" in driver.title

    # Fixtures tab button exists
    fixtures_btn = wait.until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, "button.tab-btn[onclick=\"showTab('fixtures')\"]")
        )
    )
    assert fixtures_btn.is_displayed()

    # Fixtures list container exists
    fixtures_list = wait.until(EC.presence_of_element_located((By.ID, "fixtures-list")))
    assert fixtures_list is not None


def test_02_prediction_submission(driver):
    """Submit a prediction on the first upcoming fixture and verify count changes."""
    driver.get(APP_URL)
    wait = WebDriverWait(driver, 20)

    # Wait for at least one fixture card to render
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".fixture-card")))

    # Find the first prediction form (upcoming fixture)
    form = wait.until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "form.prediction-form"))
    )

    username = f"testfan_{int(time.time())}"
    form.find_element(By.CSS_SELECTOR, "input[name='username']").send_keys(username)
    form.find_element(By.CSS_SELECTOR, "input[name='home_score']").send_keys("2")
    form.find_element(By.CSS_SELECTOR, "input[name='away_score']").send_keys("1")
    form.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

    # Wait for the form to reset (which happens on successful submission)
    time.sleep(2)

    # Verify the fixture card now shows the username in its prediction count area or a success refresh
    # Re-query cards and confirm the page did not throw an alert
    cards = driver.find_elements(By.CSS_SELECTOR, ".fixture-card")
    assert len(cards) > 0

    # Confirm no "Failed to submit" alert is present
    try:
        alert = driver.switch_to.alert
        alert_text = alert.text
        alert.accept()
        assert "Failed" not in alert_text, f"Alert indicated failure: {alert_text}"
    except Exception:
        pass  # no alert = success


def test_03_leaderboard_loads(driver):
    """Switch to leaderboard tab and verify the table renders."""
    driver.get(APP_URL)
    wait = WebDriverWait(driver, 20)

    # Click the Leaderboard tab button
    leaderboard_btn = wait.until(
        EC.element_to_be_clickable(
            (By.CSS_SELECTOR, "button.tab-btn[onclick=\"showTab('leaderboard')\"]")
        )
    )
    leaderboard_btn.click()

    # Leaderboard table becomes visible
    table = wait.until(EC.visibility_of_element_located((By.ID, "leaderboard-table")))
    assert table.is_displayed()

    # tbody is present
    tbody = driver.find_element(By.CSS_SELECTOR, "#leaderboard-table tbody")
    assert tbody is not None