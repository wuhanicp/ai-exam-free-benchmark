#!/usr/bin/env python3
"""12-page, CPU-only zero-shot baseline for generic COCO-pretrained YOLO26s.
No training; source images stay in the ephemeral runner and are never uploaded."""
import io, json, time
from pathlib import Path

import pandas as pd
import requests
from PIL import Image
from ultralytics import YOLO

URL = "https://huggingface.co/datasets/ccace/chinese-exam-question-regions/resolve/main/test-00000-of-00001.parquet"
OUT = Path("phase5/reports/yolo26s-zeroshot-baseline.json")
SAMPLE_PAGES = 12
IMGSZ = 1280
CONF = 0.25

def iou(a, b):
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0, x2-x1) * max(0, y2-y1)
    aa = max(0, a[2]-a[0]) * max(0, a[3]-a[1])
    ab = max(0, b[2]-b[0]) * max(0, b[3]-b[1])
    return inter / max(aa + ab - inter, 1)

def unpack(v):
    if isinstance(v, dict):
        return v.get("bytes") or b""
    return v if isinstance(v, (bytes, bytearray)) else b""

def main():
    started = time.perf_counter()
    response = requests.get(URL, timeout=240)
    response.raise_for_status()
    parquet = Path("/tmp/ceqr-test.parquet")
    parquet.write_bytes(response.content)
    df = pd.read_parquet(parquet)
    indices = sorted(set(round(i * (len(df)-1) / (SAMPLE_PAGES-1)) for i in range(SAMPLE_PAGES)))

    model = YOLO("yolo26s.pt")  # generic COCO checkpoint, NOT author's exam-trained weights
    model_names = model.names
    rows, total_gt, total_pred, total_tp, matched_ious = [], 0, 0, 0, []

    for n, idx in enumerate(indices):
        row = df.iloc[idx]
        image_bytes = unpack(row["image"])
        if not image_bytes:
            raise RuntimeError(f"Missing image bytes at test row {idx}")
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        image_path = Path(f"/tmp/ceqr-yolo26s-{n}.jpg")
        image.save(image_path, quality=92)
        gt = [[float(x) for x in box] for box in row["bboxes"]]

        result = model.predict(
            source=str(image_path), imgsz=IMGSZ, conf=CONF,
            device="cpu", verbose=False
        )[0]
        pred = result.boxes.xyxy.cpu().tolist() if result.boxes is not None else []
        pred = [[float(x) for x in box] for box in pred]

        pairs = sorted(
            ((iou(g, p), gi, pi) for gi, g in enumerate(gt) for pi, p in enumerate(pred)),
            reverse=True
        )
        used_gt, used_pred, page_ious = set(), set(), []
        for score, gi, pi in pairs:
            if score < 0.5:
                break
            if gi not in used_gt and pi not in used_pred:
                used_gt.add(gi); used_pred.add(pi); page_ious.append(score)

        total_gt += len(gt); total_pred += len(pred); total_tp += len(page_ious)
        matched_ious.extend(page_ious)
        rows.append({
            "page_id": str(row["page_id"]),
            "subject": str(row["subject"]),
            "gt_question_boxes": len(gt),
            "coco_predictions": len(pred),
            "tp_iou50": len(page_ious),
            "predicted_classes": sorted(set(model_names[int(c)] for c in result.boxes.cls.cpu().tolist())) if result.boxes is not None else []
        })
        print(f"page {row['page_id']}: GT={len(gt)}, predictions={len(pred)}, TP@IoU0.5={len(page_ious)}")

    precision = total_tp / max(total_pred, 1)
    recall = total_tp / max(total_gt, 1)
    report = {
        "dataset": "ccace/chinese-exam-question-regions",
        "split": "test",
        "sample_pages": len(rows),
        "test_split_pages": len(df),
        "model": "Ultralytics YOLO26s COCO-pretrained yolo26s.pt",
        "model_role": "zero-shot generic-object baseline; not the dataset author's question-trained checkpoint",
        "device": "CPU",
        "imgsz": IMGSZ,
        "confidence": CONF,
        "ground_truth_question_boxes": total_gt,
        "generic_object_predictions": total_pred,
        "tp_iou50": total_tp,
        "precision_iou50": round(precision, 4),
        "recall_iou50": round(recall, 4),
        "f1_iou50": round(2*precision*recall/max(precision+recall, 1e-12), 4),
        "mean_matched_iou": round(sum(matched_ious)/len(matched_ious), 4) if matched_ious else 0,
        "elapsed_seconds": round(time.perf_counter()-started, 2),
        "pages": rows,
        "limitations": [
            "No training or fine-tuning was performed.",
            "The public yolo26s.pt checkpoint is pretrained on COCO's 80 generic object classes, not exam-question regions.",
            "This is a zero-shot baseline only; it is not a test of the dataset author's trained model.",
            "Only 12 test pages were sampled. Source images remained in the ephemeral runner and were not uploaded."
        ]
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(json.dumps({k:v for k,v in report.items() if k != "pages"}, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()

# Baseline run trigger revision: 2026-12-30.
