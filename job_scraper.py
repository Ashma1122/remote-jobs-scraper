import csv
import time
import logging
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


BASE_URL   = "https://weworkremotely.com/remote-jobs/search?term=python"
OUTPUT_CSV = "remote_jobs.csv"


def init_driver() -> webdriver.Chrome:
    options = Options()
    driver = webdriver.Chrome(options=options)
    driver.maximize_window()
    return driver


def scrape_jobs(driver: webdriver.Chrome) -> list[dict]:
    jobs = []
    driver.get(BASE_URL)
    time.sleep(5)

    # Scroll down slowly
    for _ in range(5):
        driver.execute_script("window.scrollBy(0, 400);")
        time.sleep(1)

    # Click View All
    try:
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, '//*[@id="category-18"]/article/ul/li[3]'))
        )
        view_all = driver.find_element(By.XPATH, '//*[@id="category-18"]/article/ul/li[3]')
        driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", view_all)
        time.sleep(2)
        view_all.click()
        time.sleep(5)
    except Exception as e:
        print(e)

    # Scroll down on new page
    for _ in range(3):
        driver.execute_script("window.scrollBy(0, 400);")
        time.sleep(1)

    # Wait for listings to load
    WebDriverWait(driver, 20).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "section.jobs li"))
    )

    listings = driver.find_elements(By.CSS_SELECTOR, "section.jobs li")

    i = 1
    for item in listings:
        try:
            title_el = item.find_element(By.XPATH, f"/html/body/div/div[2]/div[2]/section/article/ul/li[{i}]/a/div/div/h3")
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", title_el)
            time.sleep(1)

            title_el   = title_el.get_attribute("innerText")
            company_el = item.find_element(By.XPATH, f"/html/body/div/div[2]/div[2]/section/article/ul/li[{i}]/a/div/p[1]").get_attribute("innerText")
            region_el  = item.find_element(By.XPATH, f"/html/body/div/div[2]/div[2]/section/article/ul/li[{i}]/a/div/p[2]").get_attribute("innerText")

            try:
                link = item.find_element(By.TAG_NAME, "a").get_attribute("href")
            except Exception:
                link = "N/A"

            job = {
                "Title":      title_el.strip(),
                "Company":    company_el.strip(),
                "Location":   region_el.strip(),
                "Link":       link,
                "Scraped_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }

            if job["Title"]:
                jobs.append(job)

        except Exception as e:
            pass

        i += 1

    return jobs


def save_to_csv(jobs: list[dict], filename: str) -> None:
    if not jobs:
        return

    fieldnames = ["Title", "Company", "Location", "Link", "Scraped_at"]

    with open(filename, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if f.tell() == 0:
            writer.writeheader()
        writer.writerows(jobs)
        print("Data stored in csv")


def main():
    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
        pass
    driver = init_driver()
    try:
        jobs = scrape_jobs(driver)
        save_to_csv(jobs, OUTPUT_CSV)
    finally:
        driver.quit()


if __name__ == "__main__":
    main()