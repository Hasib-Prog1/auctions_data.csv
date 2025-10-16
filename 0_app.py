from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time, os, pandas as pd, json

# --- STEP 1: Browser setup ---
url = "https://www.namecheap.com/market/auctions/"
chrome_driver_path = r"C:\Users\Thinkpad\OneDrive\Desktop\suinm\chromedriver-win64\chromedriver.exe"
download_folder = r"C:\Users\Thinkpad\OneDrive\Desktop\suinm"

chrome_options = Options()
prefs = {
    "download.default_directory": download_folder,
    "download.prompt_for_download": False,
    "download.directory_upgrade": True,
    "safebrowsing.enabled": True
}
chrome_options.add_experimental_option("prefs", prefs)

service = Service(chrome_driver_path)
driver = webdriver.Chrome(service=service, options=chrome_options)
driver.get(url)
time.sleep(10)

# --- STEP 2: Find and download CSV ---
try:
    download_button = driver.find_element(By.XPATH, '//a[contains(@href, ".csv")]')
    csv_link = download_button.get_attribute("href")
    print("✅ CSV link found:", csv_link)
    download_button.click()
    print("📥 Downloading CSV file...")
except Exception as err:
    print(f"❌ Error finding download button: {err}")

# --- STEP 3: Wait for download completion ---
time.sleep(15)
driver.quit()

# --- STEP 4: Find downloaded .crdownload or .csv file ---
downloaded_file = None
for file in os.listdir(download_folder):
    if file.endswith(".csv"):
        downloaded_file = os.path.join(download_folder, file)
        break
    elif file.endswith(".crdownload"):
        downloaded_file = os.path.join(download_folder, file)
        break

if not downloaded_file:
    print("❌ No .csv or .crdownload file found in download folder.")
    exit()

# --- STEP 5: Convert CSV (.crdownload okay) → JSON ---
try:
    df = pd.read_csv(downloaded_file)
    json_path = os.path.splitext(downloaded_file)[0] + ".json"
    df.to_json(json_path, orient="records", indent=4)
    print(f"✅ Converted to JSON successfully: {json_path}")
except Exception as e:
    print(f"❌ Error reading or converting file: {e}")
    exit()

# --- STEP 6: Filter JSON data ---
try:
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    allowed_tlds = (".com", ".net", ".org", ".info", ".io")

    filtered_data = [
        item for item in data
        if item.get("bidCount", 0) == 0
        and item.get("price", 0) <= 10
        and isinstance(item.get("name"), str)
        and item["name"].endswith(allowed_tlds)
    ]

    filtered_path = os.path.join(download_folder, "filtered_data.json")
    with open(filtered_path, "w", encoding="utf-8") as f:
        json.dump(filtered_data, f, indent=4, ensure_ascii=False)

    print(f"✅ Filtered {len(filtered_data)} items saved to: {filtered_path}")
except Exception as e:
    print(f"❌ Error filtering data: {e}")
