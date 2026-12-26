import pytest

from receipt_reader.parsing import Word, group_lines, parse_date, parse_item, parse_lines, parse_price


@pytest.mark.parametrize(
    "text, value",
    [
        ("1,99", 1.99),
        ("12.35", 12.35),
        ("1.234,56", 1234.56),
        ("12,35€", 12.35),
        ("1,29 B", 1.29),
        ("2,95A", 2.95),
        ("-0,25", -0.25),
        ("0,25-", -0.25),
        ("$38.68", 38.68),
        ("0.25*B", 0.25),
        ("3,5%", None),
        ("12.09.2025", None),
        ("500", None),
    ],
)
def test_parse_price(text, value):
    assert parse_price(text) == value


def test_item_with_tax_code_and_quantity():
    assert parse_item(["Cola", "2x", "3,58", "A"]) == {
        "description": "Cola",
        "quantity": 2,
        "unit_price": 1.79,
        "line_total": 3.58,
    }


def test_a_percentage_is_not_a_quantity():
    item = parse_item(["Vollmilch", "3,5%", "1,29 B"])
    assert (item["description"], item["quantity"]) == ("Vollmilch 3,5%", 1)


def test_line_without_words_is_not_an_item():
    assert parse_item(["2", "1,29"]) is None


def test_receipt_stops_at_total_and_balances():
    receipt = parse_lines(
        [
            ["REWE Markt GmbH"],
            ["Brot", "2,49 B"],
            ["Joghurt", "2,58 B"],
            ["2 Stk x 1,29"],
            ["Zwischensumme", "5,07"],
            ["Pfand", "-0,25"],
            ["SUMME", "EUR", "4,82"],
            ["Geg. EC-Karte", "4,82"],
            ["12.09.2025", "18:42"],
        ]
    )
    assert [i["description"] for i in receipt.items] == ["Brot", "Joghurt", "Pfand"]
    assert receipt.items[1]["quantity"] == 2
    assert receipt.items[1]["unit_price"] == 1.29
    assert (receipt.total, receipt.date, receipt.shop) == (4.82, "2025-09-12", "REWE Markt GmbH")
    assert receipt.balanced


def test_us_receipt():
    receipt = parse_lines(
        [
            ["TRADER JOE'S"],
            ["GROCERY NON TAXABLE", "0.98"],
            ["2@0.49"],
            ["BANANAS ORGANIC", "0.87"],
            ["3EA", "@ 0.29/EA"],
            ["SUBTOTAL", "$1.85"],
            ["TAX 1", "7.000 %", "0.13"],
            ["TOTAL", "$1.98"],
            ["CASH", "$2.00"],
        ]
    )
    assert [i["quantity"] for i in receipt.items] == [2, 3]
    assert (receipt.subtotal, receipt.total) == (1.85, 1.98)
    assert receipt.balanced


def test_name_on_the_line_above_its_quantity_and_price():
    receipt = parse_lines(
        [["Kaufland"], ["Preis EUR"], ["Hähnchen-Kebab"], ["3 * 3,29", "9,87 B"], ["Salat", "0,89 B"], ["Summe", "10,76"]]
    )
    assert receipt.items[0] == {
        "description": "Hähnchen-Kebab",
        "quantity": 3,
        "unit_price": 3.29,
        "line_total": 9.87,
    }
    assert receipt.balanced


def test_unbalanced_receipt_is_flagged():
    assert parse_lines([["Brot", "2,49"], ["Summe", "3,49"]]).balanced is False
    assert parse_lines([["Brot", "2,49"]]).balanced is None


@pytest.mark.parametrize(
    "text, value",
    [("Datum 01.02.25", "2025-02-01"), ("2025-02-01", "2025-02-01"), ("31.02.2025", None), ("x", None)],
)
def test_parse_date(text, value):
    assert parse_date(text) == value


def word(text, x, y, height=20):
    return Word(text, [(x, y), (x + 50, y), (x + 50, y + height), (x, y + height)])


def test_group_lines_sorts_and_tolerates_a_slight_tilt():
    words = [word("1,29", 300, 8), word("Milch", 0, 0), word("Brot", 0, 40), word("2,49", 300, 47)]
    assert group_lines(words) == [["Milch", "1,29"], ["Brot", "2,49"]]
    assert group_lines([]) == []


def test_group_lines_follows_a_tilted_receipt():
    # rows 30 px apart, but the text drops 40 px between the two columns
    def tilted(text, x, y):
        return Word(text, [(x, y), (x + 100, y + 10), (x + 100, y + 30), (x, y + 20)])

    words = [tilted("Milch", 0, 0), tilted("1,29", 400, 40), tilted("Brot", 0, 30), tilted("2,49", 400, 70)]
    assert group_lines(words) == [["Milch", "1,29"], ["Brot", "2,49"]]
