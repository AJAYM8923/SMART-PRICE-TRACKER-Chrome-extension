import requests
from bs4 import BeautifulSoup
import re
from decimal import Decimal

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Accept-Language': 'en-US,en;q=0.9',
}

def get_price_amazon(soup):
    try:
        price = soup.find(id="priceblock_ourprice")
        if not price:
            price = soup.find(id="priceblock_dealprice")
        if not price:
             # Try searching for other common price classes
            price_spans = soup.find_all("span", class_="a-price-whole")
            if price_spans:
                price = price_spans[0]
        
        if price:
            return clean_price(price.get_text())
    except Exception as e:
        print(f"Error extracting Amazon price: {e}")
    return None

def get_price_flipkart(soup):
    try:
        price = soup.find("div", {"class": "_30jeq3 _16Jk6d"})
        if price:
            return clean_price(price.get_text())
    except Exception as e:
        print(f"Error extracting Flipkart price: {e}")
    return None

def clean_price(price_str):
    if not price_str:
        return None
    # Remove currency symbols and commas
    clean_str = re.sub(r'[^\d.]', '', price_str)
    try:
        return Decimal(clean_str)
    except:
        return None

def scrape_product(url):
    try:
        response = requests.get(url, headers=HEADERS)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        title = ""
        price = None

        if "amazon" in url:
            title_tag = soup.find(id="productTitle")
            if title_tag:
                 title = title_tag.get_text().strip()
            price = get_price_amazon(soup)
        elif "flipkart" in url:
            title_tag = soup.find("span", {"class": "B_NuCI"})
            if title_tag:
                title = title_tag.get_text().strip()
            price = get_price_flipkart(soup)
            
        return {
            'title': title,
            'price': price
        }
    except Exception as e:
        print(f"Scraping failed for {url}: {e}")
        return None
