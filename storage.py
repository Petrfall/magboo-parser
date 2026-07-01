import csv


FIELDS = ["region", "name", "price_discount", "price_full", "article", "manufacturer", "availability", "url"]

def write_csv(products, path) -> int:
    n = 0
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        f.flush()
        for p in products:              
            writer.writerow(p.model_dump())
            f.flush()                   
            n += 1
    return n