"""Receipt regions annotated in CVAT, exported as 'CVAT for images 1.1' XML."""

import xml.etree.ElementTree as ET
from pathlib import Path

import torch
from PIL import Image
from torch.utils.data import Dataset
from torchvision.transforms.functional import to_tensor

LABELS = ["shop", "item", "date_time", "total", "receipt"]  # class 0 is background


class ReceiptRegions(Dataset):
    def __init__(self, root, size=512):
        self.root = Path(root)
        self.size = size
        self.samples = []
        for image in ET.parse(self.root / "annotations.xml").getroot().iter("image"):
            boxes = [[float(b.get(k)) for k in ("xtl", "ytl", "xbr", "ybr")] for b in image.iter("box")]
            labels = [LABELS.index(b.get("label")) + 1 for b in image.iter("box")]
            if boxes:
                self.samples.append((image.get("name"), boxes, labels))

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, index):
        name, boxes, labels = self.samples[index]
        image = Image.open(self.root / name).convert("RGB")
        scale = torch.tensor([self.size / image.width, self.size / image.height] * 2)
        target = {
            "boxes": torch.tensor(boxes, dtype=torch.float32) * scale,
            "labels": torch.tensor(labels, dtype=torch.int64),
        }
        return to_tensor(image.resize((self.size, self.size))), target
