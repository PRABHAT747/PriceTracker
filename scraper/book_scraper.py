import requests
from bs4 import BeautifulSoup

BASE_URL = "http://books.toscrape.com/"

def get_product_details(url):
    try:
        response = requests.get(url, timeout=10)

        if response.status_code != 200:
            print("Bad status:", response.status_code)
            return None

        soup = BeautifulSoup(response.text, "lxml")

        title = soup.select_one("div.product_main h1").text.strip()

        price_text = soup.select_one(".price_color").text.strip()
        price_text = price_text.encode("latin1").decode("utf-8")
        price = float(price_text.replace("£", "").replace("Â", "").strip())
        return price, title

    except Exception as e:
        print("Error:", e)
        return None