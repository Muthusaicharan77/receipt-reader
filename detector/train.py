"""Fine-tune Faster R-CNN on receipt regions and score it on held-out photos."""

import argparse
import json
import random
import time
from pathlib import Path

import torch
from torch.utils.data import DataLoader, Subset
from torchvision.models.detection import fasterrcnn_resnet50_fpn
from torchvision.models.detection.faster_rcnn import FastRCNNPredictor
from torchvision.ops import box_iou

from detector.dataset import LABELS, ReceiptRegions


def build_model():
    model = fasterrcnn_resnet50_fpn(weights="DEFAULT", min_size=512, max_size=512)
    features = model.roi_heads.box_predictor.cls_score.in_features
    model.roi_heads.box_predictor = FastRCNNPredictor(features, len(LABELS) + 1)
    return model


def average_precision(detections, truths, iou_threshold=0.5):
    """AP for one class. detections: (image, score, box). truths: {image: boxes}."""
    total = sum(len(boxes) for boxes in truths.values())
    if not total:
        return None
    used = {image: set() for image in truths}
    hits = []
    for image, _, box in sorted(detections, key=lambda d: -d[1]):
        hit = False
        if len(truths.get(image, [])):
            overlap, index = box_iou(box[None], truths[image])[0].max(0)
            if overlap >= iou_threshold and int(index) not in used[image]:
                used[image].add(int(index))
                hit = True
        hits.append(hit)
    if not hits:
        return 0.0
    hits = torch.tensor(hits, dtype=torch.float64)
    true_positives = hits.cumsum(0)
    precision = true_positives / torch.arange(1, len(hits) + 1)
    # precision envelope: best precision at this recall or any higher one
    precision = precision.flip(0).cummax(0).values.flip(0)
    return float((precision * hits).sum() / total)


@torch.no_grad()
def evaluate(model, dataset, device):
    model.eval()
    detections = {label: [] for label in range(1, len(LABELS) + 1)}
    truths = {label: {} for label in detections}
    for index in range(len(dataset)):
        image, target = dataset[index]
        output = model([image.to(device)])[0]
        for label in detections:
            truths[label][index] = target["boxes"][target["labels"] == label]
            keep = output["labels"] == label
            detections[label] += [
                (index, float(s), b.cpu()) for s, b in zip(output["scores"][keep], output["boxes"][keep])
            ]
    ap = {LABELS[k - 1]: average_precision(detections[k], truths[k]) for k in detections}
    counts = {LABELS[k - 1]: sum(len(b) for b in truths[k].values()) for k in truths}
    scored = [v for v in ap.values() if v is not None]
    return {"mAP50": sum(scored) / len(scored), "AP50": ap, "held_out_boxes": counts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data"))
    parser.add_argument("--epochs", type=int, default=12)
    parser.add_argument("--batch-size", type=int, default=2)
    parser.add_argument("--lr", type=float, default=1e-4)
    parser.add_argument("--held-out", type=int, default=10, help="photos never trained on")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--out", type=Path, default=Path("output"))
    args = parser.parse_args()

    torch.manual_seed(args.seed)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    dataset = ReceiptRegions(args.data)
    order = list(range(len(dataset)))
    random.Random(args.seed).shuffle(order)
    held_out, train = Subset(dataset, order[: args.held_out]), Subset(dataset, order[args.held_out :])
    print(f"{len(train)} training photos, {len(held_out)} held out, on {device}", flush=True)

    loader = DataLoader(train, args.batch_size, shuffle=True, collate_fn=lambda b: tuple(zip(*b)))
    model = build_model().to(device)
    optimizer = torch.optim.Adam([p for p in model.parameters() if p.requires_grad], lr=args.lr)
    for epoch in range(args.epochs):
        model.train()
        started, losses = time.time(), []
        for images, targets in loader:
            targets = [{k: v.to(device) for k, v in t.items()} for t in targets]
            loss = sum(model([i.to(device) for i in images], targets).values())
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            losses.append(loss.item())
        mean_loss = sum(losses) / len(losses)
        print(f"epoch {epoch + 1}: loss {mean_loss:.3f}, {time.time() - started:.0f} s", flush=True)

    # the epoch count is fixed up front, so the held-out photos are scored once
    result = {
        "train_photos": len(train),
        "held_out_photos": len(held_out),
        "epochs": args.epochs,
        "seed": args.seed,
        **evaluate(model, held_out, device),
    }
    args.out.mkdir(parents=True, exist_ok=True)
    torch.save(model.state_dict(), args.out / "detector.pth")
    (args.out / "detector_metrics.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
