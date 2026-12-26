"""Terminal review step: fix what OCR got wrong before anything is saved."""

from receipt_reader.categorizer import summarise


def show(items):
    print(f"\n{'#':<3} {'Item':<32} {'Qty':>3} {'Price':>8}  Category")
    print("-" * 72)
    for number, item in enumerate(items, 1):
        print(
            f"{number:<3} {item['description'][:32]:<32} {item['quantity']:>3} "
            f"{item['line_total']:>8.2f}  {item['category']}"
        )
    print("-" * 72)
    for category, row in summarise(items).items():
        print(f"    {category:<36} {row['spent']:>8.2f}")
    print()


def _ask(prompt, default, convert=str):
    answer = input(f"{prompt} [{default}]: ").strip()
    return convert(answer.replace(",", ".")) if answer and convert is float else (
        convert(answer) if answer else default
    )


def _pick(items):
    index = int(input("item number: ")) - 1
    if not 0 <= index < len(items):
        raise ValueError("no such item")
    return index


def _fill(item, categorizer):
    old_name = item.get("description", "")
    name = _ask("description", old_name)
    quantity = _ask("quantity", item.get("quantity", 1), int)
    price = _ask("price", item.get("line_total", 0.0), float)
    if not name or quantity < 1:
        raise ValueError("an item needs a description and a quantity of at least 1")
    item.update(
        description=name, quantity=quantity, line_total=price, unit_price=round(price / quantity, 2)
    )
    if name != old_name:
        item["category"] = categorizer.categorize(name)
    return item


def review(items, shop, date, categorizer):
    """Let the user correct the receipt. Returns (items, shop, date)."""
    show(items)
    shop = _ask("shop", shop)
    date = _ask("date", date)
    while True:
        choice = input("\n[enter] save  [e]dit  [d]elete  [c]ategory  [a]dd: ").strip().lower()
        if not choice:
            return items, shop, date
        try:
            if choice == "e":
                _fill(items[_pick(items)], categorizer)
            elif choice == "d":
                items.pop(_pick(items))
            elif choice == "a":
                items.append(_fill({}, categorizer))
            elif choice == "c":
                item = items[_pick(items)]
                for number, name in enumerate(categorizer.categories, 1):
                    print(f"  {number}. {name}")
                number = int(input("category number: "))
                if not 1 <= number <= len(categorizer.categories):
                    raise ValueError("no such category")
                item["category"] = categorizer.categories[number - 1]
            else:
                print("unknown choice")
                continue
        except ValueError as error:
            print(f"not changed: {error}")
            continue
        show(items)
