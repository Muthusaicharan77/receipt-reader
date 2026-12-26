"""Keyword based spend categories for German and English item names."""

import re

from receipt_reader.categories import CATEGORY_KEYWORDS, CATEGORY_PRIORITY

# "eis" must not match "Reis", nor "tea" "Steak". Short keywords have to be
# whole words. Longer ones may sit inside a compound such as "Vollkornbrot".
MIN_COMPOUND_LENGTH = 4
UMLAUTS = str.maketrans({"ä": "a", "ö": "o", "ü": "u", "ß": "ss"})


def normalise(text):
    """Lower case, no punctuation, umlauts folded so 'Äpfel' matches 'apfel'."""
    text = re.sub(r"[^\w\s]", " ", text.lower().translate(UMLAUTS))
    return " ".join(text.split())


class Categorizer:
    def __init__(self, keywords=None, priority=None):
        keywords = keywords or CATEGORY_KEYWORDS
        self.categories = list(priority or CATEGORY_PRIORITY)
        self._keywords = {c: [normalise(k) for k in keywords[c]] for c in self.categories}

    def categorize(self, description):
        """Whole word matches win over compounds. Ties go to category priority."""
        text = normalise(description)
        for category in self.categories:
            if any(re.search(rf"\b{re.escape(k)}\b", text) for k in self._keywords[category]):
                return category
        for category in self.categories:
            if any(len(k) >= MIN_COMPOUND_LENGTH and k in text for k in self._keywords[category]):
                return category
        return "Other"

    def apply(self, items):
        return [{**item, "category": self.categorize(item["description"])} for item in items]


def summarise(items):
    """Spend, item count and quantity per category, highest spend first."""
    summary = {}
    for item in items:
        row = summary.setdefault(item["category"], {"items": 0, "quantity": 0, "spent": 0.0})
        row["items"] += 1
        row["quantity"] += item["quantity"]
        row["spent"] = round(row["spent"] + item["line_total"], 2)
    return dict(sorted(summary.items(), key=lambda pair: -pair[1]["spent"]))
