import json
from pathlib import Path

CATALOG_FILE = Path("data/shl_catalog.json")


def load_catalog():
    if not CATALOG_FILE.exists():
        return []

    with open(CATALOG_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def search_assessments(query: str, limit: int = 5):
    catalog = load_catalog()
    query_words = query.lower().split()

    results = []

    for item in catalog:
        text = f"{item.get('name', '')} {item.get('url', '')}".lower()
        score = sum(1 for word in query_words if word in text)

        if score > 0:
            results.append((score, item))

    results.sort(key=lambda x: x[0], reverse=True)

    return [item for score, item in results[:limit]]