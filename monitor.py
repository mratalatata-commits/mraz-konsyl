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
    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    response = requests.get(NEWS_URL, headers=headers, timeout=30)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    link = soup.select_one("a[href*='/news/']")

    if link is None:
        raise Exception("Не вдалося знайти новину.")

    title = link.get_text(" ", strip=True)
    href = urljoin(NEWS_URL, link["href"])

    return title, href


def main():
    title, url = get_latest_news()

    current = url

    previous = load_last()

    if previous == "":
        save_last(current)
        print("Перша перевірка. Новину збережено.")
        return

    if current == previous:
        print("Нових новин немає.")
        return

    save_last(current)

    title_lower = title.lower()

    if any(word in title_lower for word in KEYWORDS):
        message = (
            "🇺🇦 З'явилась нова консульська новина!\n\n"
            f"{title}\n\n"
            f"{url}"
        )

        send_telegram(message)
        print("Повідомлення відправлено.")
    else:
        print("Нова новина не містить потрібних ключових слів.")


if __name__ == "__main__":
    main()
