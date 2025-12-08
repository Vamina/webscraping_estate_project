#import all libraries 
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import urllib.parse
import random 
import pandas as pd 
import time
import csv
from bs4 import BeautifulSoup

from utils import get_random_headers, parse_card

cities = ['paris-all-cp', 
        #   'marseille-all-cp', 
        #   'lyon-all-cp', 
        #   'bordeaux-33000',
        #   'lille-59000', 
        #   'toulouse-31000', 
        #   'rennes-35000', 
        #   'strasbourg-67000',
        #   'nantes-44000', 
        #   'nice-06000', 
        #  'montpellier-34000'
        ]

page_range = range(1, 5)
all_html_content = []

# Template for the URL
base_url = "https://www.safti.fr/recherche?project=achat&properties=appartement&localities={city}&page={page_num}&hasRendered=1"

# --- NEW SELENIUM SETUP ---
print("--- Initializing Headless Chrome Browser (Selenium) ---")
# 1. Initialize the WebDriver Service (auto-downloads/manages the driver)
service = ChromeService(ChromeDriverManager().install()) 

# 2. Configure options for bot-detection evasion
options = webdriver.ChromeOptions()
options.binary_location = "/opt/google/chrome/google-chrome"
#options.add_argument("--headless")
options.add_argument("--disable-gpu")
options.add_argument("--no-sandbox")             # CRUCIAL: Disables the Chrome sandbox, often required on Linux servers/VMs.
options.add_argument("--disable-dev-shm-usage") # CRUCIAL: Fixes crashes in limited memory environments (like Docker or some Linux setups).
options.add_argument(f"user-agent={get_random_headers()['User-Agent']}")
options.add_argument("--window-size=1920,1080")
# 3. Start the browser
driver = webdriver.Chrome(service=service, options=options)
print("--- Selenium Driver Ready ---")

# --- REVISED SCRAPING LOOP ---
for city in cities: 
    print(f"--- Starting scraping for {city} ---")
    for page in page_range: 
        
        # Generate the URL dynamically
        target_url = base_url.format(city=city, page_num=page)
        
        # Headers are now set via the browser options, so no need for headers = get_random_headers() here.
        print(f"  Requesting Page {page}: {target_url}")
        
        try:
            # 1. Use Selenium to visit the URL
            driver.get(target_url)
            
            # 2. CRUCIAL: Wait for JavaScript to execute and load the listings.
            # We use a randomized time.sleep here, but for better reliability,
            # you could use Selenium's explicit waits (e.g., waiting for the property container tag).
            wait_time = random.uniform(5, 12)
            print(f"  Waiting {wait_time:.1f} seconds for content to load...")
            time.sleep(wait_time) 

            # 3. Get the page source *after* it has fully loaded
            rendered_html = driver.page_source

            # 4. Check if we still got the '0 annonces' empty page
            if "0 annonces" not in rendered_html[:5000]:
                print(f"  ✅ Success! Content appears loaded.")
                
                # Store the content for later parsing
                all_html_content.append({
                    "city": city,
                    "page": page,
                    "html": rendered_html
                })
            else:
                # If we still get '0 annonces', it means the bot detection is still active
                print("  ❌ WARNING: '0 annonces' found. Bot detection may still be active.")
            
        except Exception as e:
            print(f"  ❌ An error occurred during page load: {e}")
            
        # Add a longer, randomized delay between page loads (crucial for politeness)
        time.sleep(random.uniform(7, 15)) 
        
# 5. Clean up and close the browser
driver.quit()
print("--- Selenium Driver Closed ---")

print(f"Total pages successfully stored for parsing: {len(all_html_content)}")

for city in cities: 
    # ... (loop setup)
    for page in page_range: 
        # ... (Selenium requests the URL, waits, and gets rendered_html)

        # 4. Immediate Content Check (Insert this code here)
        rendered_html = driver.page_source
        
        # Check if the "0 annonces" text is still present
        if "0 annonces" not in rendered_html[:5000]:
            
            # **--- NEW VERIFICATION STEP ---**
            temp_soup = BeautifulSoup(rendered_html, 'html.parser')
            
            # Use the most robust selector for a single listing container:
            property_containers = temp_soup.find_all("div", {"role": "article"})
            
            if property_containers:
                print(f"  ✨ CONFIRMED: Found {len(property_containers)} listings on this page!")
                # Store the content only if listings are confirmed
                all_html_content.append({
                    "city": city,
                    "page": page,
                    "html": rendered_html
                })
            else:
                # This means "0 annonces" wasn't found, but neither were the listings.
                # The page might still be rendering or the selector is wrong.
                print("  ⚠️ WARNING: '0 annonces' not found, but NO property containers were detected.")
            # **--- END VERIFICATION STEP ---**
            
        else:
            print("  ❌ WARNING: '0 annonces' found even after JavaScript execution.")


all_results = []

for entry in all_html_content:
    soup = BeautifulSoup(entry["html"], "html.parser")
    cards = soup.find_all("div", class_="property-card")
    for card in cards:
        item = parse_card(card, entry["city"], entry["page"])
        all_results.append(item)
import pandas as pd

if all_results:
    df = pd.DataFrame(all_results)
    df.to_csv("safti_appartements_data.csv", index=False, encoding="utf-8")
    print(f"CSV créé avec {len(all_results)} annonces : safti_appartements_data.csv")