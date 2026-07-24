import os
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

NEWS_URL = "https://gdansk.mfa.gov.ua/news"

KEYWORDS = [
    "виїзне",
    "виїзний",
    "консульське",
    "консульський",
    "обслуговування",
    "bydgoszcz",
    "gdynia",
    "słupsk",
    "slupsk",
    "elbląg",
    "elblag",
    "olsztyn",
    "koszalin",
    "toruń",
    "torun",
]

LAST_FILE = "last_news.txt"


def load_last():
    if os.path.exists(LAST_FILE):
        with open(LAST_FILE, "r", encoding="utf-8") as f:
            return f.read().strip()
    return ""


def save_last(value):
    with open(LAST_FILE, "w", encoding="utf-8") as f:
        f.write(value)


def send_telegram(text):
    token = os.environ["TELEGRAM_TOKEN"]
    chat_id = os.environ["TELEGRAM_CHAT_ID"]

    url = f"https://api.telegram.org/bot{token}/sendMessage"

    requests.post(
        url,
        data={
            "chat_id": chat_id,
            "text": text,
            "disable_web_page_preview": False,
        },
        timeout=30,
    )


def get_latest_news():
    session = requests.Session()

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/138.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "uk-UA,uk;q=0.9,en-US;q=0.8,en;q=0.7",
        "Referer": "https://www.google.com/",
        "Cache-Control": "no-cache",
        "Pragma": "no-cache",
    }

    response = session.get(
        NEWS_URL,
        headers=headers,
        timeout=30,
        allow_redirects=True,
    )

    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    link = soup.select_one("a[href*='/news/']")

    if not link:
        raise Exception("Не вдалося знайти новину.")

    title = link.get_text(strip=True)
    href = urljoin(NEWS_URL, link["href"])

    return title, href
