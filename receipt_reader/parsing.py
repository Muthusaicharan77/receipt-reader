"""Turning OCR words into items, prices, a total, a date and a shop name."""

import re
from dataclasses import dataclass, field
from datetime import datetime
from statistics import mean, median

# 1,99  12.35  1.234,56  -0,25  $3.99  with an optional currency sign and VAT letter
PRICE = re.compile(
    r"^(-?)[$€]?\s?(\d{1,3}(?:[.,]\d{3})+|\d{1,5})[.,](\d{2})(-?)\s*(?:€|EUR)?[\s*]*[A-Z]{0,2}\*?$", re.IGNORECASE
)
QUANTITY = re.compile(r"^(?:(\d{1,2})\s*x?|x\s*(\d{1,2}))$", re.IGNORECASE)
# "2 Stk x 1,29" or "2 @ 0.49" printed on its own line under the item it belongs to
UNIT_LINE = re.compile(r"^(\d{1,2})\s*(?:stk|st|stück|ea)?\.?\s*[x*@]\s*(\d{1,4}[.,]\d{2})\b", re.IGNORECASE)
SUBTOTAL = re.compile(r"\b(zwischensumme|sub\s?-?total)\b", re.IGNORECASE)
TAX = re.compile(r"\btax\b", re.IGNORECASE)
TOTAL = re.compile(r"\b(summe|gesamt|gesamtbetrag|total|betrag|endbetrag|zu zahlen)\b", re.IGNORECASE)
DATE = re.compile(r"\b(\d{1,2}[./-]\d{1,2}[./-](?:\d{4}|\d{2})|\d{4}-\d{2}-\d{2})\b")
DATE_FORMATS = ("%d.%m.%Y", "%d.%m.%y", "%d-%m-%Y", "%d-%m-%y", "%d/%m/%Y", "%d/%m/%y", "%Y-%m-%d")


@dataclass
class Word:
    text: str
    box: list  # four (x, y) corners

    @property
    def x(self):
        return mean(p[0] for p in self.box)

    @property
    def y(self):
        return mean(p[1] for p in self.box)

    @property
    def height(self):
        ys = [p[1] for p in self.box]
        return max(ys) - min(ys)


@dataclass
class Receipt:
    items: list = field(default_factory=list)
    subtotal: float | None = None
    total: float | None = None
    date: str | None = None
    shop: str | None = None

    @property
    def items_sum(self):
        return round(sum(item["line_total"] for item in self.items), 2)

    @property
    def balanced(self):
        """True if the items add up to the printed total, None if no amount was read.

        US receipts add tax after the subtotal, so matching the subtotal counts too.
        """
        printed = [amount for amount in (self.total, self.subtotal) if amount is not None]
        return any(abs(self.items_sum - amount) < 0.005 for amount in printed) if printed else None


def text_slope(words):
    """Rise of the text over its width, from the top edges of the wider words."""
    slopes = []
    for word in words:
        (x0, y0), (x1, y1) = word.box[:2]
        if x1 - x0 > 2 * word.height:
            slopes.append((y1 - y0) / (x1 - x0))
    return median(slopes) if slopes else 0.0


def group_lines(words):
    """Group words into text lines, top to bottom, each sorted left to right."""
    if not words:
        return []
    slope = text_slope(words)

    def level(word):
        return word.y - slope * word.x

    tolerance = 0.5 * median(w.height for w in words)
    lines = []
    for word in sorted(words, key=level):
        if lines and abs(level(word) - mean(map(level, lines[-1]))) <= tolerance:
            lines[-1].append(word)
        else:
            lines.append([word])
    return [[w.text for w in sorted(line, key=lambda w: w.x)] for line in lines]


def parse_price(text):
    """German or English formatted amount as a float, or None."""
    match = PRICE.match(text.strip())
    if not match:
        return None
    sign_before, whole, cents, sign_after = match.groups()
    value = float(re.sub(r"[.,]", "", whole) + "." + cents)
    return -value if sign_before or sign_after else value


def parse_quantity(text):
    match = QUANTITY.match(text.strip())
    return int(match.group(1) or match.group(2)) if match else None


def parse_date(text):
    for candidate in DATE.findall(text):
        for fmt in DATE_FORMATS:
            try:
                return datetime.strptime(candidate, fmt).strftime("%Y-%m-%d")
            except ValueError:
                continue
    return None


def parse_item(tokens):
    """One 'description [quantity] price' line as a dict, or None."""
    index = next((i for i in reversed(range(len(tokens))) if parse_price(tokens[i]) is not None), None)
    if index is None:
        return None
    price = parse_price(tokens[index])
    before = tokens[:index]
    quantity = parse_quantity(before[-1]) if len(before) > 1 else None
    if quantity:
        before = before[:-1]
    quantity = quantity or 1
    description = " ".join(before).strip()
    if not re.search(r"[^\W\d_]{2}", description):
        return None
    return {
        "description": description,
        "quantity": quantity,
        "unit_price": round(price / quantity, 2),
        "line_total": price,
    }


def parse_lines(lines):
    """Parse token lines into a Receipt.

    Everything after the total is payment and tax, so items stop there.
    """
    receipt = Receipt()
    unpriced = ""  # a name whose price may follow on the next line
    for number, tokens in enumerate(lines):
        text = " ".join(tokens)
        receipt.date = receipt.date or parse_date(text)
        if receipt.total is not None:
            continue
        prices = [p for p in map(parse_price, tokens) if p is not None]
        if SUBTOTAL.search(text):
            receipt.subtotal = prices[-1] if prices else None
            continue
        if TAX.search(text):
            continue
        if TOTAL.search(text):
            if prices:
                receipt.total = prices[-1]
            continue
        unit = UNIT_LINE.match(text)
        if unit and unpriced and len(tokens) > 1 and parse_price(tokens[-1]) is not None:
            # "Hähnchen-Kebab" and then "3 * 3,29   9,87 B"
            receipt.items.append(
                {
                    "description": unpriced,
                    "quantity": int(unit.group(1)),
                    "unit_price": parse_price(unit.group(2)),
                    "line_total": prices[-1],
                }
            )
            unpriced = ""
            continue
        if unit and receipt.items:
            receipt.items[-1]["quantity"] = int(unit.group(1))
            receipt.items[-1]["unit_price"] = parse_price(unit.group(2))
            continue
        item = parse_item(tokens)
        unpriced = "" if item else text
        if item:
            receipt.items.append(item)
        elif number < 4 and len(text) > len(receipt.shop or "") and len(text) > 2 and not receipt.items:
            # the longest of the first few lines is usually the shop
            receipt.shop = text
    return receipt
