"""Draw the synthetic receipt photo used in the README. No real receipt is shipped."""

from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

LINES = [
    ("MUSTERMARKT FILIALE 12", None),
    ("Beispielstr. 1, 12345 Musterstadt", None),
    ("", None),
    ("Vollmilch 3,5%", "1,29 B"),
    ("Vollkornbrot", "2,49 B"),
    ("Milka Schokolade", "2,58 B"),
    ("  2 Stk x 1,29", None),
    ("Basmati Reis 1kg", "2,99 B"),
    ("Äpfel Gala", "3,15 B"),
    ("Rindersteak", "7,99 B"),
    ("Chips Paprika", "1,79 B"),
    ("Shampoo", "2,95 A"),
    ("Pfandrückgabe", "-0,50 A"),
    ("", None),
    ("SUMME EUR", "24,73"),
    ("Gegeben EC-Karte", "24,73"),
    ("Datum 12.09.2025  18:42", None),
]


def main():
    font = ImageFont.truetype("DejaVuSansMono.ttf", 30)
    page = Image.new("RGB", (720, 60 + 52 * len(LINES)), (250, 249, 244))
    draw = ImageDraw.Draw(page)
    for row, (left, right) in enumerate(LINES):
        y = 34 + 52 * row
        draw.text((40, y), left, font=font, fill=(35, 35, 35))
        if right:
            draw.text((680, y), right, font=font, fill=(35, 35, 35), anchor="ra")
    receipt = cv2.cvtColor(np.array(page), cv2.COLOR_RGB2BGR)

    # lay it on a dark table at an angle, with uneven light and sensor noise
    height, width = receipt.shape[:2]
    source = np.array([[0, 0], [width, 0], [width, height], [0, height]], dtype="float32")
    target = np.array([[210, 90], [930, 150], [985, 1120], [130, 1060]], dtype="float32")
    size = (1100, 1220)
    matrix = cv2.getPerspectiveTransform(source, target)
    photo = np.full((size[1], size[0], 3), (52, 66, 84), dtype=np.uint8)
    mask = cv2.warpPerspective(np.full((height, width), 255, np.uint8), matrix, size)
    photo[mask > 127] = cv2.warpPerspective(receipt, matrix, size)[mask > 127]
    light = np.linspace(1.0, 0.72, size[0])[None, :, None]
    noise = np.random.default_rng(0).normal(0, 5, photo.shape)
    photo = np.clip(photo * light + noise, 0, 255).astype(np.uint8)
    cv2.imwrite(str(Path(__file__).with_name("synthetic_receipt.jpg")), photo)


if __name__ == "__main__":
    main()
