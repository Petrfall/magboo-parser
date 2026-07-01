from pydantic import BaseModel
"""
Тут описаны структуры данных, которые возвращает парсер. Они используются в тестах и в основном коде,
потому что это удобно
"""

class Product(BaseModel):
    region: str | None = None
    name: str
    price_discount: int | None
    price_full: int | None
    article: str | None
    manufacturer: str | None
    availability: str | None
    url: str | None