import time

from selenium import webdriver
from selenium.webdriver.chrome.webdriver import WebDriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.chrome.options import Options

import pandas as pd
import logging

import traceback

from ..constants import MAX_SIZE

def get_data(driver):
    num_of_reviews_with_comment = 0
    num_of_reviews_without_comment = 0
    elements = driver.find_elements(By.CLASS_NAME,
        'jftiEf')
    lst_data = []
    for data in elements:
        name = data.find_element(
            By.XPATH,
            './/div[@class="d4r55 "]').text
        try:
            text = data.find_element(
                By.XPATH,
                './/div[@class="MyEned"]/span').text
        except NoSuchElementException:
            num_of_reviews_without_comment = num_of_reviews_without_comment + 1
            text = ""
        score = data.find_element(
            By.XPATH,
            './/span[@class="kvMYJc"]').get_attribute("aria-label")

        if text != "":
            num_of_reviews_with_comment = num_of_reviews_with_comment + 1
            lst_data.append(text)

    return lst_data


def counter(driver):
    result = driver.find_element(By.CLASS_NAME,'jANrlb ').find_element(By.CLASS_NAME, 'fontBodySmall').text
    result = result.replace('’', '')
    result = result.split(' ')
    result = result[0].replace(",", "")
    if int(result) > MAX_SIZE:
       result = MAX_SIZE
    return int(int(result)/10)+1

def scrolling(driver, counter):
    scrollable_div = driver.find_element(
        By.XPATH,
        '//div[@class="lXJj5c Hk4XGb "]')

    for _i in range(counter):
        scrolling = driver.execute_script(
            'document.getElementsByClassName("dS8AEf")[0].scrollTop = document.getElementsByClassName("dS8AEf")[0].scrollHeight',
            scrollable_div
        )
        time.sleep(1)

def get_google_maps_reviews(link):
    data_frame_reviews = []
    logger = logging.getLogger(__name__)
    try:
        chrome_options = Options()
        chrome_options.add_argument("--headless")  # Включаем headless режим
        chrome_options.add_argument("--lang=en")  # Устанавливаем английский язык
        driver = webdriver.Chrome(options=chrome_options)

        driver.get(link)
        time.sleep(1)
        driver.get( driver.current_url + '&hl=en')

        try:
            driver.find_element(By.XPATH,"//button[@aria-label='Accept']").click()
        except NoSuchElementException:
            print("Nothing to accept")

        time.sleep(1)

        driver.find_element(By.XPATH,'//button[contains(.,"Reviews")]').click()
        time.sleep(2)
        reviews_counter = counter(driver)
        scrolling(driver, reviews_counter)

        data = get_data(driver)
        driver.close()
        data_frame_reviews = pd.DataFrame({'Comment': data})

    except Exception as e:
        logger.error(f"exception={e}")
        traceback.print_exc()

    return data_frame_reviews