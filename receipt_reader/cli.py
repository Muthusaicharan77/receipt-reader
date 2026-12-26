"""Command line entry point: photo in, workbook out."""

import argparse
import sys
from datetime import date

import cv2

from receipt_reader.categorizer import Categorizer
from receipt_reader.export import save_workbook
from receipt_reader.image import capture_frame, enhance, rectify
from receipt_reader.ocr import read_words
from receipt_reader.parsing import group_lines, parse_lines
from receipt_reader.review import review, show


def read_receipt(image, min_confidence=0.5):
    """Full pipeline from a BGR photo to a parsed, categorised Receipt."""
    words = read_words(enhance(rectify(image)), min_confidence)
    receipt = parse_lines(group_lines(words))
    receipt.items = Categorizer().apply(receipt.items)
    return receipt


def main(argv=None):
    parser = argparse.ArgumentParser(prog="receipt_reader", description=__doc__)
    parser.add_argument("--image", help="photo of a receipt (default: use the camera)")
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--excel", default="expenses.xlsx", help="workbook to create or extend")
    parser.add_argument("--min-conf", type=float, default=0.5, help="OCR confidence floor")
    parser.add_argument("--no-review", action="store_true", help="save without asking")
    args = parser.parse_args(argv)

    image = cv2.imread(args.image) if args.image else capture_frame(args.camera)
    if image is None:
        sys.exit(f"could not read {args.image}" if args.image else "no photo taken")

    receipt = read_receipt(image, args.min_conf)
    if not receipt.items:
        sys.exit("no items found, try a sharper or better lit photo")

    if receipt.balanced is None:
        print("no printed total was read, so the items could not be checked against it")
    elif receipt.balanced:
        print(f"items add up to the printed total of {receipt.total:.2f}")
    else:
        print(f"CHECK: items add up to {receipt.items_sum:.2f}, receipt says {receipt.total:.2f}")

    items = receipt.items
    shop = receipt.shop or "Unknown"
    day = receipt.date or date.today().isoformat()
    if args.no_review:
        show(items)
    else:
        items, shop, day = review(items, shop, day, Categorizer())
    if not items:
        sys.exit("nothing left to save")
    count = save_workbook(items, shop, day, args.excel)
    print(f"saved {len(items)} items to {args.excel} ({count} in the history)")
