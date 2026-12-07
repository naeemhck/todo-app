"""Selenium tests for the todo-app (CSC336 Assignment 3).

Test 1: the home page loads and shows the todo list.
Test 2: adding a todo through the form makes it appear on the page.

The app URL comes from APP_URL (default http://localhost:8000). In the
Jenkins pipeline the tests run in the todo-app-selenium container on
the todo-net network, so APP_URL is http://todo-app:8000.
"""
import os
import time

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

APP_URL = os.environ.get("APP_URL", "http://localhost:8000").rstrip("/")


@pytest.fixture(scope="module")
def driver():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1280,800")
    chrome_bin = os.environ.get("CHROME_BIN", "/usr/bin/google-chrome")
    if os.path.exists(chrome_bin):
        options.binary_location = chrome_bin
    driver = webdriver.Chrome(options=options)
    driver.implicitly_wait(5)
    yield driver
    driver.quit()


def test_home_page_loads_and_shows_todo_list(driver):
    """Test 1: the home page loads and shows the todo list."""
    driver.get(APP_URL)
    wait = WebDriverWait(driver, 20)
    heading = wait.until(EC.presence_of_element_located((By.TAG_NAME, "h1")))
    assert "Todo App" in heading.text
    assert "Todo App" in driver.title or "Todo App" in driver.page_source
    # The todo list (<ul>) and the add-todo form must be present.
    driver.find_element(By.TAG_NAME, "ul")
    driver.find_element(By.NAME, "todo")
    driver.find_element(By.TAG_NAME, "button")


def test_add_todo_appears_on_page(driver):
    """Test 2: adding a todo through the form makes it appear on the page."""
    unique_todo = f"Selenium Test Todo {int(time.time())}"
    driver.get(APP_URL)
    wait = WebDriverWait(driver, 20)
    wait.until(EC.presence_of_element_located((By.NAME, "todo")))
    input_box = driver.find_element(By.NAME, "todo")
    input_box.clear()
    input_box.send_keys(unique_todo)
    driver.find_element(By.XPATH, "//button[text()='Add']").click()
    wait.until(EC.text_to_be_present_in_element((By.TAG_NAME, "body"), unique_todo))
    assert unique_todo in driver.page_source
