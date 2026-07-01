import argparse
from utils import scrape_queries, scrape_urls, region_base
from storage import write_csv


def main():
    ap = argparse.ArgumentParser(description="Парсер товаров magbo.ru")
    ap.add_argument("--query",  action="append", default=[], help="Поисковый запрос (можно несколько раз)")
    ap.add_argument("--url",    action="append", default=[], help="Прямая ссылка на карточку (можно несколько раз)")
    ap.add_argument("--region", action="append", default=[], help="Город-поддомен: sevastopol, yalta, kerch... (по умолч. Симферополь)")
    ap.add_argument("--out",    default="results.csv", help="Куда сохранить CSV")
    
    args = ap.parse_args()

    if not args.query and not args.url:
        ap.error("Укажи хотя бы --query или --url")

    regions = args.region or [""]        # ничего не задано -> один прогон по Симферополю

    def all_products():
        for region in regions:
            base = region_base(region)
            label = region or "simferopol"
            yield from scrape_queries(args.query, base, label)
        yield from scrape_urls(args.url) 

    n = write_csv(all_products(), args.out)
    print(f"Готово: {n} товаров -> {args.out}")


if __name__ == "__main__":
    main()