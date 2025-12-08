
#import all libraries 
import requests 
import bs4 
import urllib.parse
import random 
import pandas as pd 
import time
import csv
from bs4 import BeautifulSoup

from utils import get_random_headers, parse_card

# List of User-Agents
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:109.0) Gecko/20100101 Firefox/119.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (Linux; Android 10; SM-A205U) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.6099.144 Mobile Safari/537.36",
]

cities = ['tf.ld75']
page_range = range(1,5)
all_html_content = []

# Template for the URL, only needing the city and the page number
base_url = "https://www.etreproprio.com/annonces/{city}.odd.g{page}#list"

#get a random user agent 
def get_random_headers():
    random_user_agent = random.choice(USER_AGENTS)
    headers = {
        "User-Agent": random_user_agent,
        "Accept-Language": "fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7" 
    }
    return headers

for city in cities: 
  print(f"--- Starting scraping for {city} ---")
  for page in page_range: 
    
# generate the URL dynamically
    target_url = base_url.format(city=city, page=page)
    
    headers = get_random_headers()
    print(f"  Requesting Page {page}: {target_url}")
    
    try:
        # 3. Make the request
        response = requests.get(target_url, headers=headers)
        
        # 4. Check status code
        if response.status_code == 200:
            # Note: We're only storing a snippet of the text for verification here.
            # In a real run, you'd store the full `response.text`.
            preview = response.text[:500].replace('\n', ' ')
            print(f"  ✅ Success! Status code: 200. HTML snippet: {preview}...")
            
            # Store the content for later parsing
            all_html_content.append({
                "city": city,
                "page": page,
                "html": response.text
            })
        else:
            print(f"  Failed! Status code: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"  An error occurred: {e}")
        
    # 5. Crucial: Add a delay (Throttle)
    time.sleep(random.uniform(2, 5)) # Wait between 2 and 5 seconds randomly
    

print(f"Total pages successfully stored for parsing: {len(all_html_content)}")
