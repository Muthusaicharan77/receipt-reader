"""Rebuild docs/pipeline.png: the sample photo at each step of the pipeline."""

from pathlib import Path

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from receipt_reader.categorizer import Categorizer, summarise
from receipt_reader.image import enhance, find_receipt, rectify
from receipt_reader.ocr import read_words
from receipt_reader.parsing import group_lines, parse_lines

HERE = Path(__file__).parent


def main():
    photo = cv2.imread(str(HERE / "synthetic_receipt.jpg"))
    outlined = photo.copy()
    cv2.polylines(outlined, [find_receipt(photo).astype(int)], True, (60, 200, 60), 8)
    flat = enhance(rectify(photo))
    words = read_words(flat)
    boxed = flat.copy()
    for word in words:
        cv2.polylines(boxed, [np.array(word.box, int)], True, (200, 90, 20), 2)
    receipt = parse_lines(group_lines(words))
    spend = summarise(Categorizer().apply(receipt.items))

    fig, axes = plt.subplots(1, 3, figsize=(15, 6), width_ratios=[1, 0.85, 1], layout="constrained")
    for ax, image, title in ((axes[0], outlined, "1. Find the receipt"), (axes[1], boxed, "2. Flatten and read")):
        ax.imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
        ax.set_title(title, loc="left")
        ax.axis("off")
    names = list(spend)[::-1]
    values = [spend[n]["spent"] for n in names]
    bars = axes[2].barh(names, values, color="#366092")
    axes[2].bar_label(bars, fmt="%.2f", padding=4)
    axes[2].set_title(f"3. Parse and categorise (total {receipt.total:.2f} EUR)", loc="left")
    axes[2].spines[["top", "right", "bottom"]].set_visible(False)
    axes[2].set_xticks([])
    axes[2].margins(x=0.15)
    fig.savefig(HERE.parent / "docs" / "pipeline.png", dpi=90)


if __name__ == "__main__":
    main()
