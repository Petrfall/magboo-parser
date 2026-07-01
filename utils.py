import time
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from parser import BASE, HEADERS, parse_card, parse_search


def region_base(region: str) -> str:
    return f"https://{region}.magbo.ru" if region else BASE   # пусто -> Симферополь по дефолту стоит


def search_all_links(query: str, base: str, max_pages: int = 50) -> list[str]:
    seen, seen_set = [], set()
    for page in range(1, max_pages + 1):
        params = {"q": query}
        if page > 1:
            params["PAGEN_2"] = page
        html = fetch(f"{base}/catalog/", params=params)
        new = [l for l in parse_search(html, base) if l not in seen_set]
        if not new:
            break
        seen.extend(new); seen_set.update(new)
    return seen


def scrape_queries(queries, base, region):
    for query in queries:
        for link in search_all_links(query, base):
            p = parse_card(fetch(link), link)
            p.region = region                
            yield p


def scrape_urls(urls):
    for url in urls:
        yield parse_card(fetch(url), url)


@retry(
    retry=retry_if_exception_type(httpx.RequestError),  
    stop=stop_after_attempt(3),                        
    wait=wait_exponential(multiplier=1, min=1, max=10),  
    reraise=True,                                      
)
def fetch(url: str, **kwargs) -> str:
    resp = httpx.get(url, headers=HEADERS, timeout=20, follow_redirects=True, **kwargs)
    resp.raise_for_status()
    time.sleep(0.5)
    return resp.text