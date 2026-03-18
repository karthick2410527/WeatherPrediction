# from selenium import webdriver
# from selenium.webdriver.edge.options import Options
# from selenium.webdriver.common.by import By
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC

# # --- Chrome options to use existing profile ---
# options = Options()
# options.add_argument(r"C:\Users\ASUS\ChromeAutomationProfile")
# options.add_argument(r"--profile-directory=Default")  # main profile

# driver = webdriver.Edge(options=options)
# wait = WebDriverWait(driver, 20)
# driver.maximize_window()

# input("Let Me sign in")

# for year in range(2007,2026):

#     driver.get("https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels?tab=download")

#     try:
#         # Example: select a year from a dropdown
#         wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="Popular_10m_u_component_of_wind"]'))).click() #10m u component
#         wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="Popular_10m_v_component_of_wind"]'))).click() #10m v component
#         wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="Popular_2m_dewpoint_temperature"]'))).click() #2m dew point temperature
#         wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="Popular_2m_temperature"]'))).click() #2m temperature
#         wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="Popular_surface_pressure"]'))).click()
#         wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="Popular_total_precipitation"]'))).click()
#         wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="radix-:rb:"]'))).click()
#         wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="radix-:rl:"]'))).click()

#         wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="Clouds_total_cloud_cover"]'))).click()
#         wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="Soil_soil_type"]'))).click()

#         wait.until(EC.element_to_be_clickable((By.XPATH, f'//*[@id="year_{year}"]'))).click()
#         wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="month"]/div[1]/div/div/div/button'))).click()
#         wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="day"]/div[1]/div/div/div/button'))).click()


#         wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="time_00:00"]'))).click()
#         wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="time_06:00"]'))).click()
#         wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="time_12:00"]'))).click()
#         wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="time_18:00"]'))).click()

#         wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="area"]'))).click()

#         wait.until(EC.presence_of_element_located((By.XPATH, '//*[@id="area_n"]'))).clear()
#         driver.find_element(By.XPATH, '//*[@id="area_n"]').send_keys("12.27")

#         wait.until(EC.presence_of_element_located((By.XPATH, '//*[@id="area_w"]'))).clear()
#         driver.find_element(By.XPATH, '//*[@id="area_w"]').send_keys("78")

#         wait.until(EC.presence_of_element_located((By.XPATH, '//*[@id="area_s"]'))).clear()
#         driver.find_element(By.XPATH, '//*[@id="area_s"]').send_keys("11")

#         wait.until(EC.presence_of_element_located((By.XPATH, '//*[@id="area_e"]'))).clear()
#         driver.find_element(By.XPATH, '//*[@id="area_e"]').send_keys("79.89")

#         wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="netcdf"]'))).click()
#         wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="zip"]'))).click()

#         input("👉 Last Check")

#         wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="radix-:Ra5m:-content-download"]/form/div[3]/div[1]/div/button'))).click()

#         print("Download started!")

#     except Exception as e:
#             print("Error:", e)
#             try:
#                 driver.quit()
#             except:
#                 pass


# from selenium import webdriver
# from selenium.webdriver.edge.options import Options
# from selenium.webdriver.common.by import By
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC
# import time

# # --- Edge options to use existing profile ---
# options = Options()
# options.add_argument(r"C:\Users\ASUS\ChromeAutomationProfile")
# options.add_argument(r"--profile-directory=Default")  # main profile
# options.add_argument("--ignore-certificate-errors")
# options.add_argument("--allow-insecure-localhost")

# driver = webdriver.Edge(options=options)
# wait = WebDriverWait(driver, 20)
# driver.maximize_window()

# input("Let Me sign in and ensure page is loaded...")

# def js_click(xpath):
#     """Scrolls element into view and clicks using JS to avoid interception."""
#     element = wait.until(EC.presence_of_element_located((By.XPATH, xpath)))
#     driver.execute_script("arguments[0].scrollIntoView(true);", element)
#     driver.execute_script("arguments[0].click();", element)
#     time.sleep(0.5)  # small delay to avoid timing issues

# for year in range(2007, 2026):
#     driver.get("https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels?tab=download")
#     time.sleep(5)  # allow page to fully load

#     try:
#         # Click checkboxes via JS
#         js_click('//*[@id="Popular_10m_u_component_of_wind"]')
#         js_click('//*[@id="Popular_10m_v_component_of_wind"]')
#         js_click('//*[@id="Popular_2m_dewpoint_temperature"]')
#         js_click('//*[@id="Popular_2m_temperature"]')
#         js_click('//*[@id="Popular_surface_pressure"]')
#         js_click('//*[@id="Popular_total_precipitation"]')
#         js_click('//*[@id="Clouds_total_cloud_cover"]')
#         js_click('//*[@id="Soil_soil_type"]')

#         # Select year
#         js_click(f'//*[@id="year_{year}"]')

#         # Open month and day dropdowns
#         js_click('//*[@id="month"]/div[1]/div/div/div/button')
#         js_click('//*[@id="day"]/div[1]/div/div/div/button')

#         # Select times
#         js_click('//*[@id="time_00:00"]')
#         js_click('//*[@id="time_06:00"]')
#         js_click('//*[@id="time_12:00"]')
#         js_click('//*[@id="time_18:00"]')

#         # Set area coordinates
#         driver.find_element(By.XPATH, '//*[@id="area"]').click()
#         for coord, value in zip(['n','w','s','e'], ['12.27','78','11','79.89']):
#             el = driver.find_element(By.XPATH, f'//*[@id="area_{coord}"]')
#             el.clear()
#             el.send_keys(value)

#         # Select file format
#         js_click('//*[@id="netcdf"]')
#         js_click('//*[@id="zip"]')

#         # Start download
#         js_click('//*[@id="radix-:Ra5m:-content-download"]/form/div[3]/div[1]/div/button')
#         print(f"Download started for year {year}!")

#         time.sleep(2)  # small pause before next iteration

#     except Exception as e:
#         print("Error:", e)
#         try:
#             pass
#         except:
#             pass
#         break

# driver.quit()


from selenium import webdriver
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

# --- Edge options to use existing profile ---
options = Options()
options.add_argument(r"C:\Users\ASUS\ChromeAutomationProfile")
options.add_argument(r"--profile-directory=Default")  # main profile

driver = webdriver.Edge(options=options)
wait = WebDriverWait(driver, 20)
driver.maximize_window()

def scroll_and_click(xpath):
    """Scrolls element into view and clicks it."""
    elem = wait.until(EC.presence_of_element_located((By.XPATH, xpath)))
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", elem)
    time.sleep(0.3)  # small delay for animations
    wait.until(EC.element_to_be_clickable((By.XPATH, xpath))).click()

input("Let Me sign in and ensure page is fully loaded...")

for year in range(2000, 2026):
    driver.get("https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels?tab=download")
    time.sleep(3)  # wait for page to fully load

    try:
        # Select popular variables
        scroll_and_click('//*[@id="Popular_10m_u_component_of_wind"]')
        scroll_and_click('//*[@id="Popular_10m_v_component_of_wind"]')
        scroll_and_click('//*[@id="Popular_2m_dewpoint_temperature"]')
        scroll_and_click('//*[@id="Popular_2m_temperature"]')
        scroll_and_click('//*[@id="Popular_surface_pressure"]')
        scroll_and_click('//*[@id="Popular_total_precipitation"]')

        # Extra selections if needed
        scroll_and_click('//*[@id="radix-:rb:"]')
        scroll_and_click('//*[@id="radix-:rl:"]')
        scroll_and_click('//*[@id="Clouds_total_cloud_cover"]')
        scroll_and_click('//*[@id="Soil_soil_type"]')

        # Select year, month, day
        scroll_and_click(f'//*[@id="year_{year}"]')
        scroll_and_click('//*[@id="month"]/div[1]/div/div/div/button')
        scroll_and_click('//*[@id="day"]/div[1]/div/div/div/button')

        # Select times
        scroll_and_click('//*[@id="time_00:00"]')
        scroll_and_click('//*[@id="time_06:00"]')
        scroll_and_click('//*[@id="time_12:00"]')
        scroll_and_click('//*[@id="time_18:00"]')

        # Area selection
        scroll_and_click('//*[@id="area"]')
        driver.find_element(By.XPATH, '//*[@id="area_n"]').clear()
        driver.find_element(By.XPATH, '//*[@id="area_n"]').send_keys("12.27")
        driver.find_element(By.XPATH, '//*[@id="area_w"]').clear()
        driver.find_element(By.XPATH, '//*[@id="area_w"]').send_keys("78")
        driver.find_element(By.XPATH, '//*[@id="area_s"]').clear()
        driver.find_element(By.XPATH, '//*[@id="area_s"]').send_keys("11")
        driver.find_element(By.XPATH, '//*[@id="area_e"]').clear()
        driver.find_element(By.XPATH, '//*[@id="area_e"]').send_keys("79.89")

        # Format selection
        scroll_and_click('//*[@id="netcdf"]')
        scroll_and_click('//*[@id="zip"]')

        # Start download
        scroll_and_click('//*[@id="radix-:Ra5m:-content-download"]/form/div[3]/div[1]/div/button')
        print(f"Download started for year {year}!")

        time.sleep(5)  # wait a bit before next iteration

    except Exception as e:
        print(f"Error for year {year}: {e}")

driver.quit()
