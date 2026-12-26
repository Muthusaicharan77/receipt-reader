"""PaddleOCR behind one small function."""

from functools import lru_cache

from receipt_reader.parsing import Word


@lru_cache(maxsize=1)
def _engine():
    from paddleocr import PaddleOCR

    return PaddleOCR(
        lang="de",
        use_doc_orientation_classify=False,
        use_doc_unwarping=False,
        use_textline_orientation=False,
        # the oneDNN path crashes on CPU with paddlepaddle 3.3
        enable_mkldnn=False,
    )


def read_words(image, min_confidence=0.5):
    """Run OCR on a BGR image and return the words above the confidence floor."""
    words = []
    for page in _engine().predict(image):
        for text, confidence, box in zip(page["rec_texts"], page["rec_scores"], page["rec_polys"]):
            if confidence >= min_confidence and text.strip():
                words.append(Word(text.strip(), [(float(x), float(y)) for x, y in box]))
    return words
