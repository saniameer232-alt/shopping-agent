
import json
from .schema import Product, Query


def load_catalog(path: str = "data/catalog.json") -> list[Product]:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    return [Product(**product) for product in data]


def retrieve(catalog: list[Product], q: Query) -> list[Product]:
    candidates = list(catalog)

    # Category filtering
    if q.category:
        candidates = [
            p for p in candidates
            if p.category == q.category
        ]

    # Strict budget filtering
    if q.max_price is not None:
        candidates = [
            p for p in candidates
            if p.price <= q.max_price
        ]

    return candidates
