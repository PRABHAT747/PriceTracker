from urllib.parse import urlparse
import re

def is_valid_url(url: str) -> bool:
    try:
        parsed = urlparse(url)


        if parsed.scheme not in ["http", "https"]:
            return False


        if "books.toscrape.com" not in parsed.netloc:
            return False

        pattern = r"^/catalogue/.+/index\.html$"
        if not re.match(pattern, parsed.path):
            return False

        return True

    except Exception:
        return False