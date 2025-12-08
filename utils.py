
#import all libraries 
import requests 
import bs4 
import urllib.parse
import random 
import pandas as pd 
import time
import csv
from bs4 import BeautifulSoup



def get_random_headers():
    """Returns a dictionary of headers with a random User-Agent and other common headers."""
    USER_AGENTS = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:109.0) Gecko/20100101 Firefox/119.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (Linux; Android 10; SM-A205U) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.6099.144 Mobile Safari/537.36",
]
    headers = {
        "User-Agent": random.choice(USER_AGENTS),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8", # Standard Accept header
        "Accept-Language": "fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7",
        "Accept-Encoding": "gzip, deflate, br", # Tell the server you can handle compressed data
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1"
    }
    return headers

def parse_card(card, city, page):
    # Initialisation
    data = {
        "Titre": None,
        "Description": None,
        "Prix": None,
        "Surface (m²)": None,
        "Nombre de pièces": None,
        "Adresse": None,
        "Ville": None,
        "Code Postal": None,
        "Type": "Appartement",  # déduit de l'URL
        "Source_Ville": city,
        "Source_Page": page
    }

    # Titre
    title_tag = card.find("h2", class_="card-title")
    if title_tag:
        data["Titre"] = title_tag.text.strip()

    # Prix
    price_tag = card.find("div", class_="price-card")
    if price_tag:
        data["Prix"] = price_tag.text.replace('\xa0','').replace('€','').strip()

    # Surface / Nombre de pièces
    details = card.find_all("li", class_="detail-item")
    for d in details:
        t = d.text.strip()
        if "m²" in t:
            data["Surface (m²)"] = t.replace("m²","").strip()
        if "pièce" in t:
            data["Nombre de pièces"] = t.replace("pièces","").replace("pièce","").strip()

    # Adresse / Ville / CP
    addr_tag = card.find("p", class_="card-address")
    if addr_tag:
        full_addr = addr_tag.text.strip()
        data["Adresse"] = full_addr
        parts = full_addr.split(", ")
        if len(parts) > 1:
            last = parts[-1]
            if len(last)>=5 and last[:5].isdigit():
                data["Code Postal"] = last[:5]
                data["Ville"] = last[5:].strip()
            else:
                data["Ville"] = last

    # Description (optionnel : sur la page détaillée si disponible)
    link_tag = card.find("a", href=True)
    if link_tag:
        detail_url = "https://www.safti.fr" + link_tag["href"]
        try:
            r = requests.get(detail_url, headers=get_random_headers(), timeout=10)
            if r.status_code == 200:
                soup = BeautifulSoup(r.text, "html.parser")
                desc_tag = soup.find("div", class_="description__content")
                if desc_tag:
                    data["Description"] = desc_tag.text.strip()
        except:
            pass

    return data
