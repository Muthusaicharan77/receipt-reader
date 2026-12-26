# Receipt Reader

Takes a photo of a supermarket receipt, reads the items and prices, sorts them into spending categories, and adds
them to an Excel workbook.

![A receipt photo is outlined, flattened, read, and summed up per spending category](docs/pipeline.png)

*The receipt in this picture is synthetic. Real receipts are personal, so none are included here.*

## Use it

```bash
pip install -r requirements.txt
python -m receipt_reader --image samples/synthetic_receipt.jpg
```

Leave out `--image` to take the photo with a webcam. PaddleOCR downloads its models on the first run. Everything
runs locally on a CPU, and no image leaves the computer.

Before saving, you can correct, delete, recategorise or add items in the terminal (`--no-review` skips this). The
workbook gets three sheets: the items of this receipt, a summary per category, and the history of all receipts.

```text
items add up to the printed total of 24.73
#   Item                             Qty    Price  Category
------------------------------------------------------------------------
1   Vollmilch 3,5%                     1     1.29  Milk & Dairy
2   Vollkornbrot                       1     2.49  Bread & Bakery
3   Milka Schokolade                   2     2.58  Chocolates
4   Basmati Reis 1kg                   1     2.99  Pasta & Rice
...
```

## How it works

1. **Find and flatten.** OpenCV looks for the largest four sided outline in the photo and warps it flat. If there
   is no clear outline, the photo is used as it is.
2. **Clean up.** Local contrast equalisation evens out shadows, and denoising removes grain.
3. **Read.** [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) returns words with positions, which are
   grouped into lines relative to the text height.
4. **Parse.** Rules handle German and US price formats, VAT letters (`1,29 B`), quantity lines (`2 Stk x 1,29`),
   deposit refunds and subtotals. Everything after the total is payment detail and is ignored.
5. **Check.** The items are added up and compared with the printed total, so a misread price is noticed.
6. **Categorise.** 17 categories with German and English keywords. Short words have to match as a whole word, so
   `Eis` (ice cream) is not found inside `Reis` (rice).

## How well it works on real photos

Checked on 43 receipt photos, a mix of German and US shops, some of them blurred, cropped or card slips without
any items:

| | Photos |
|---|---|
| At least one item read | 38 of 43 |
| Printed total read | 35 of 43 |
| Items add up exactly to the printed total or subtotal | 20 of 43 |

The last row is strict, because a single missed or misread price fails the whole receipt. The parsing rules were
improved while looking at these photos, so expect lower numbers on shops with other layouts. This is why the review
step exists.

Known gaps: item names and prices that OCR splits onto different lines, long US receipts with product codes, and
US dates, which are read as day first.

## Region detector (experiment)

`detector/` fine-tunes a Faster R-CNN (ResNet-50 FPN) to find the shop name, items, date, total and outline of a
receipt. It is separate from the pipeline above, which does not use it.

Trained on 33 photos that I annotated myself and scored once on 10 others
([numbers](results/detector_metrics.json)), average precision at IoU 0.5:

| Outline | Shop | Total | Item | Date | Mean |
|---|---|---|---|---|---|
| 0.93 | 0.52 | 0.47 | 0.39 | 0.05 | 0.47 |

It finds the receipt itself, but small text regions such as the date are mostly missed. The photos are shrunk to
512 × 512 pixels, where a date is only a few pixels high, and 33 photos is very little. With 10 test photos the
numbers are rough.

To train it on your own photos, annotate them in [CVAT](https://www.cvat.ai/), export as "CVAT for images 1.1"
into `data/`, and run:

```bash
pip install -r requirements-detector.txt
python -m detector.train --data data
```

## Tests

`pip install -r requirements-dev.txt && pytest` covers price, date and quantity parsing, categories, outline
detection and the workbook. The tests do not run OCR.

## Credits

Started in 2025 as a joint project,
[iReadYourBills](https://github.com/ChandrikaSethumadhavan/iReadYourBills). Code under the
[MIT licence](LICENSE).
