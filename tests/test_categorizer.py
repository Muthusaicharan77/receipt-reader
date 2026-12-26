import pytest

from receipt_reader.categorizer import Categorizer, summarise


@pytest.mark.parametrize(
    "name, category",
    [
        ("Milka Schokolade 100g", "Chocolates"),
        ("Vollmilch 3,5%", "Milk & Dairy"),
        ("Funny Frisch Chips Paprika", "Chips & Snacks"),
        ("Coca Cola 1,5L", "Beverages"),
        ("Vollkornbrot", "Bread & Bakery"),
        ("Bananen", "Fruits & Vegetables"),
        ("Äpfel Gala", "Fruits & Vegetables"),
        ("Rindersteak", "Meat & Fish"),
        ("Eis Vanille", "Frozen Foods"),
        ("Basmati Reis", "Pasta & Rice"),
        ("Heinz Ketchup", "Condiments & Sauces"),
        ("Toilettenpapier 10er", "Household Items"),
        ("Shampoo", "Personal Care"),
        ("Pils Bier", "Alcohol"),
        ("unknown xyz", "Other"),
        ("", "Other"),
    ],
)
def test_categorize(name, category):
    assert Categorizer().categorize(name) == category


def test_summary_is_sorted_by_spend():
    items = [
        {"category": "A", "quantity": 1, "line_total": 1.1},
        {"category": "B", "quantity": 3, "line_total": 5.0},
        {"category": "A", "quantity": 2, "line_total": 2.2},
    ]
    summary = summarise(items)
    assert list(summary) == ["B", "A"]
    assert summary["A"] == {"items": 2, "quantity": 3, "spent": 3.3}
