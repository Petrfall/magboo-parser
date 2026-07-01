"""Парсинг magbo.ru - карточка товара и страница поиска

Функции разбора чистые - на вход HTML-строка, на выход сами данные
"""

import re
from models import Product
import httpx
from bs4 import BeautifulSoup
from urllib.parse import urljoin

BASE = "https://magbo.ru"
HEADERS = {"User-Agent": "magbo-parser/0.1"}


# --- помощники извлечения отдельных полей ------------------------------------

def prop(soup, title: str) -> str | None:
    """Значение характеристики по её подписи (Артикул, Производитель, и тд)
    маркер - подпись, поднимаемся к строке таблицы, потом берём значение в этой же строке
    """
    label = soup.find("span", class_="js-prop-title", string=title)
    if not label:
        return None
    value = label.find_parent("tr").find(attrs={"itemprop": "value"})
    return value.get_text(strip=True) if value else None


def price_to_int(el) -> int | None:
    """Элемент цены -> число, или None если элемента нет"""
    if not el:
        return None
    return int(re.sub(r"\D", "", el.get_text()))


def parse_prices(soup) -> tuple[int | None, int | None]:
    """(цена_со_скидкой, цена_без_скидки)
    Берём только отображённые цены. Есть зачёркнутая старая -> заполняем обе,
    иначе скидки на карточке нет -> только обычная цена (корзинные/кешбек не считаем)
    UPD: Ну вообще опытным путем выяснено, что в корзине скидка 10%, но я не стал придумывать цену, мало ли с выборкой так повезло
    а имитировать добавления в корзину это запись на их бек, что не очень хорошо))) 
    """
    current = price_to_int(soup.find("span", class_="price_value"))      # показана сейчас
    old = price_to_int(soup.find("div", class_="price discount"))        # зачёркнутая / None
    if old is not None:
        return current, old          # со скидкой = текущая (меньшая), без скидки = старая
    return None, current             # скидки нет: без скидки = обычная цена


# --- разбор целой карточки ---------------------------------------------------

def parse_card(html: str, url: str) -> Product:
    """HTML карточки -> экземпляр класса Product"""
    soup = BeautifulSoup(html, "lxml")

    title_el = soup.find("h1", id="pagetitle")
    av_el = soup.find(class_="value font_sxs")
    price_discount, price_full = parse_prices(soup)

    return Product (
        name=title_el.get_text(strip=True) if title_el else None,
        price_discount=price_discount,
        price_full=price_full,
        article=prop(soup, "Артикул"),
        manufacturer=prop(soup, "Производитель"),
        availability=av_el.get_text(strip=True) if av_el else None,
        url=url,
    )


def parse_search(html: str, base: str = BASE) -> list[str]:
    soup = BeautifulSoup(html, "lxml")
    links = [urljoin(base, a.get("href"))
             for a in soup.find_all("a", href=re.compile(r"/catalog/detail/"))]
    return list(dict.fromkeys(links))




# --- ручная проверка-------

if __name__ == "__main__":
    resp = httpx.get(f"{BASE}/catalog/", params={"q": "Биде Sole"}, headers=HEADERS)
    for link in parse_search(resp.text):
        print(link)