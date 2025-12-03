import requests 
import bs4 
import urllib.parse
import random 
import pandas as pd 




# List of User-Agents
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:109.0) Gecko/20100101 Firefox/119.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (Linux; Android 10; SM-A205U) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.6099.144 Mobile Safari/537.36",
]



city = 'paris-all'

#get a random user agent 
def get_random_headers():
    random_user_agent = random.choice(USER_AGENTS)
    headers = {
        "User-Agent": random_user_agent,
        "Accept-Language": "fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7" 
    }
    return headers

#url_safti = "https://www.safti.fr/recherche?project=achat&properties=appartement&localities=paris-all-cp&page=1&hasRendered=1"

# Template for the URL, only needing the page number
base_url = "https://www.safti.fr/recherche?project=achat&properties=appartement&localities={city}&page={page_num}&hasRendered=1"

# request 
request_safti = requests.get(url_safti, headers=get_random_headers())


print(request_safti)
response = request_safti.text[:500].replace('\n', ' ')
print(response)

