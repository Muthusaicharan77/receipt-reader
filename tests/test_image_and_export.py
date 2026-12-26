from pathlib import Path

import cv2
import numpy as np
import pandas as pd

from receipt_reader.export import save_workbook
from receipt_reader.image import enhance, find_receipt, rectify

SAMPLE = Path(__file__).parents[1] / "samples" / "synthetic_receipt.jpg"


def test_sample_receipt_corners_are_found():
    corners = find_receipt(cv2.imread(str(SAMPLE)))
    expected = np.array([[210, 90], [930, 150], [985, 1120], [130, 1060]])
    assert np.abs(corners - expected).max() < 12


def test_small_rectangles_are_not_mistaken_for_the_receipt():
    image = np.zeros((400, 400, 3), np.uint8)
    cv2.rectangle(image, (20, 20), (90, 60), (255, 255, 255), -1)
    assert find_receipt(image) is None
    assert rectify(image) is image


def test_enhance_keeps_the_shape():
    image = np.full((60, 40, 3), 128, np.uint8)
    assert enhance(image).shape == image.shape


def test_history_grows_across_receipts(tmp_path):
    item = {"description": "Brot", "quantity": 1, "unit_price": 2.49, "line_total": 2.49}
    items = [{**item, "category": "Bread & Bakery"}]
    path = tmp_path / "e.xlsx"
    assert save_workbook(items, "A", "2025-01-01", path) == 1
    assert save_workbook(items, "B", "2025-01-02", path) == 2
    assert pd.read_excel(path, sheet_name="Items")["Shop"].tolist() == ["B"]
    assert pd.read_excel(path, sheet_name="Historical")["Shop"].tolist() == ["A", "B"]
