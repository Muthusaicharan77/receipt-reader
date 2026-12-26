"""Writing the expense workbook."""

from pathlib import Path

import pandas as pd
from openpyxl.styles import Font, PatternFill

from receipt_reader.categorizer import summarise


def save_workbook(items, shop, date, path):
    """Write this receipt, its category summary, and append to the running history."""
    path = Path(path)
    rows = pd.DataFrame(
        {
            "Date": date,
            "Shop": shop,
            "Item": item["description"],
            "Quantity": item["quantity"],
            "Unit Price": item["unit_price"],
            "Total Price": item["line_total"],
            "Category": item["category"],
        }
        for item in items
    )
    summary = pd.DataFrame(
        {"Category": c, "Items": s["items"], "Quantity": s["quantity"], "Spent": s["spent"]}
        for c, s in summarise(items).items()
    )
    history = rows
    if path.exists():
        history = pd.concat([pd.read_excel(path, sheet_name="Historical"), rows], ignore_index=True)

    sheets = {"Items": rows, "Category Summary": summary, "Historical": history}
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        for name, frame in sheets.items():
            frame.to_excel(writer, sheet_name=name, index=False)
            sheet = writer.sheets[name]
            sheet.freeze_panes = "A2"
            for cell in sheet[1]:
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = PatternFill("solid", start_color="366092")
            for column in sheet.columns:
                longest = max(len(str(cell.value)) for cell in column)
                sheet.column_dimensions[column[0].column_letter].width = min(longest + 2, 50)
    return len(history)
