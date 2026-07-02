import json
import re
from pathlib import Path

CATALOG_FILE = Path("data/shl_catalog.json")


def load_catalog():
    if not CATALOG_FILE.exists():
        return []

    with open(CATALOG_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def search_assessments(query: str, limit: int = 5):
    catalog = load_catalog()
    query = query.lower()

    # Convert the user message into useful search keywords
    keyword_groups = {
        "coding": [
            "python", "java", "developer", "software", "programming",
            "coding", "technical", "engineer"
        ],
        "problem_solving": [
            "problem-solving", "problem solving", "logical",
            "reasoning", "aptitude", "cognitive"
        ],
        "personality": [
            "personality", "behaviour", "behavior", "culture",
            "leadership", "motivation"
        ],
        "customer_service": [
            "customer", "support", "call center", "service"
        ]
    }

    detected_groups = []

    for group, words in keyword_groups.items():
        if any(word in query for word in words):
            detected_groups.append(group)

    results = []

    for item in catalog:
        name = item.get("name", "")
        url = item.get("url", "")
        text = f"{name} {url}".lower()

        score = 0

        # Strong matches based on the user's requirement
        if "coding" in detected_groups:
            if "coding" in text:
                score += 10
            if "technical" in text:
                score += 8
            if "job-focused" in text or "job focused" in text:
                score += 6
            if "skills" in text:
                score += 4

        if "problem_solving" in detected_groups:
            if "cognitive" in text:
                score += 10
            if "assessment" in text:
                score += 3

        if "personality" in detected_groups:
            if "personality" in text:
                score += 10
            if "motivation" in text:
                score += 7
            if "behavioral" in text:
                score += 6

        if "customer_service" in detected_groups:
            if "call-center" in text or "call center" in text:
                score += 10
            if "customer" in text:
                score += 8

        # Small score for exact words from the user message
        query_words = re.findall(r"\b[a-z]+\b", query)

        for word in query_words:
            if len(word) > 2 and word in text:
                score += 1

        # Avoid irrelevant results for developer/coding requests
        if "coding" in detected_groups:
            if "call-center" in text or "call center" in text:
                score -= 8
            if "business-skills" in text or "business skills" in text:
                score -= 5

        if (
            score > 0
            and name.strip().lower() != "assessments"
            and "assess each candidate" not in name.lower()
        ):
            results.append((score, item))

    results.sort(key=lambda pair: pair[0], reverse=True)

    return [item for score, item in results[:limit]]