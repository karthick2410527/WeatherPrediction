from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support import expected_conditions as EC
from faker import Faker
import pyperclip
import time
import csv

import random
import string

def generate_password(length=12):
    password_chars = [
        random.choice(string.ascii_uppercase),
        random.choice(string.ascii_lowercase),
        random.choice(string.digits),
        random.choice("@$"),
    ]

    remaining_length = length - len(password_chars)
    all_chars = string.ascii_letters + string.digits + "@$"
    password_chars += [random.choice(all_chars) for _ in range(remaining_length)]

    random.shuffle(password_chars)
    return ''.join(password_chars)

fake = Faker()
accounts = []

NUM_ACCOUNTS = 5

for i in range(NUM_ACCOUNTS):
    try:
        print(f"\n--- Creating account {i+1} ---")

        # Step 1: Open temporary driver for 1secmail to get email

        chrome_options = Options()
        chrome_options.add_argument("--incognito")   # <-- incognito mode
        chrome_options.add_argument("--start-maximized")  # optional, to start maximized

        # Use options when creating driver
        temp_driver = webdriver.Chrome()
        wait_temp = WebDriverWait(temp_driver, 20)
        temp_driver.get("https://temp-mail.asia/")

        # Click Change → Random → Update → copy email
        try:
            # wait_temp.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="change_email_btn"]'))).click()
            # wait_temp.until(EC.element_to_be_clickable((By.XPATH, '/html/body/header/div[6]/div/div/div[2]/div[1]/div/button'))).click()
            # wait_temp.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="change_email"]'))).click()
            # wait_temp.until(EC.element_to_be_clickable((By.XPATH, '/html/body/header/div[4]/div/div/div/div[1]/div/button'))).click()

            # temp_email = pyperclip.paste()

            # input_utf = wait_temp.until(EC.presence_of_element_located((By.XPATH,'//*[@id="email_token"]')))
            # email_utf = input_utf.get_attribute("value")

            email_text_element = wait_temp.until(
                EC.presence_of_element_located((By.XPATH, "/html/body/div[1]/main/div/div/div[3]/div/section/div[2]/div[2]/div/div[1]/div/span"))
            )
            temp_email = email_text_element.text
            print("Email Text:", temp_email)

            wait_temp.until(EC.element_to_be_clickable((By.XPATH,'/html/body/div[1]/main/div/div/div[3]/div/section/div[2]/div[1]/section/ul/li[5]'))).click()
            wait_temp.until(EC.element_to_be_clickable((By.XPATH,'/html/body/div[1]/main/div/div/div[3]/div/section/div[2]/div[1]/section/div/div[2]/div/div[2]/div/button'))).click()

            email_token_url = pyperclip.paste()

            print("Temp email:", temp_email)
            print("Email token URL:", email_token_url)

        except:
            print("Failed to get temp email")
            temp_driver.quit()
            continue

        # Step 2: Open new driver for CDS registration
        temp_driver.get("https://cds.climate.copernicus.eu/")

        # Handle cookie popup
        try:
            consent_btn = WebDriverWait(temp_driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, '//*[@id="__next"]/div/div[3]/div[2]/div[3]/div/div/div[2]/button[2]'))
            )
            consent_btn.click()
            print("Accepted cookies")
        except:
            print("No cookie popup found")

        # Click Login/Register
        wait_temp.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="__next"]/div/div[1]/div[1]/header/div[2]/button'))).click()

        # Click Register
        wait_temp.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="kc-form-buttons"]/a'))).click()

        # Fill registration form with random names/password
        first_name = fake.first_name()
        last_name = fake.last_name()

        # Example usage
        password = generate_password()
        print(password)

        wait_temp.until(EC.presence_of_element_located((By.XPATH,'//*[@id="firstName"]'))).send_keys(first_name)
        wait_temp.until(EC.presence_of_element_located((By.XPATH,'//*[@id="lastName"]'))).send_keys(last_name)
        wait_temp.until(EC.presence_of_element_located((By.XPATH, '//*[@id="email"]'))).send_keys(temp_email)
        wait_temp.until(EC.presence_of_element_located((By.XPATH,'//*[@id="password"]'))).send_keys(password)
        wait_temp.until(EC.presence_of_element_located((By.XPATH,'//*[@id="password-confirm"]'))).send_keys(password)

        wait_temp.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="registration-submit-button"]'))).click()
        print("Registration submitted for", temp_email)

        # Store credentials
        accounts.append({
            "email": temp_email,
            "password": password,
            "first_name": first_name,
            "last_name": last_name,
            "email_token_url": email_token_url
        })

        if(i == 0):
            print(accounts)
        

        # Close CDS driver
        temp_driver.quit()

        # Optional delay between iterations
        time.sleep(3)

    except Exception as e:
        print("Error:", e)
        try:
            temp_driver.quit()
        except:
            pass
        continue

# Save all accounts to CSV
with open("accounts.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["email","password","first_name","last_name","email_token_url"])
    writer.writeheader()
    writer.writerows(accounts)

print("All accounts created and saved to accounts.csv")
