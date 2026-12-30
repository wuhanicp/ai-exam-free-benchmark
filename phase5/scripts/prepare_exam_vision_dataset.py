#!/usr/bin/env python3
"""Prepare a deterministic 12-page sample from the public question-region dataset.

This step only downloads/extracts public page images and ground-truth boxes.
It does not run PaddleOCR or any local OCR model.
"""
import io
import json
from pathlib import Path

import pandas as pd
from PIL import Image
import requests

URL = "https://huggingface.co/datasets/ccace/chinese-exam-question-regions/resolve/main/test-00000-of-00001.parquet"
OUT = Path("phase5/tmp/exam-vision-dataset")
MANIFEST = OUT / "manifest.json"


def image_bytes(value):
    if isinstance(value, dict):
        return value.get("bytes") or b""
    if isinstance(value, (bytes, bytearray)):
        return bytes(value)
    return b""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    response = requests.get(URL, timeout=180)
    response.raise_for_status()
    parquet = Path("/tmp/chinese-exam-question-regions-test.parquet")
    parquet.write_bytes(response.content)
    frame = pd.read_parquet(parquet)
    if len(frame) < 1:
        raise RuntimeError("dataset_test_split_empty")

    indices = sorted(set(round(i * (len(frame) - 1) / 11) for i in range(min(12, len(frame)))))
    pages = []
    for sample_index, row_index in enumerate(indices):
        row = frame.iloc[row_index]
        raw = image_bytes(row["image"])
        if not raw:
            raise RuntimeError(f"dataset_image_missing_at_row_{row_index}")
        image = Image.open(io.BytesIO(raw))
        width, height = image.size
        fmt = (image.format or "JPEG").upper()
        suffix = {"JPEG": ".jpg", "JPG": ".jpg", "PNG": ".png", "WEBP": ".webp"}.get(fmt, ".jpg")
        mime = {"JPEG": "image/jpeg", "JPG": "image/jpeg", "PNG": "image/png", "WEBP": "image/webp"}.get(fmt, "image/jpeg")
        image_name = f"page-{sample_index + 1:02d}{suffix}"
        (OUT / image_name).write_bytes(raw)
        boxes = [[float(v) for v in box[:4]] for box in row["bboxes"]]
        if any(len(box) != 4 for box in boxes):
            raise RuntimeError(f"invalid_ground_truth_box_at_row_{row_index}")
        pages.append({
            "page_id": str(row["page_id"]),
            "subject": str(row["subject"]),
            "image_file": image_name,
            "mime_type": mime,
            "width": width,
            "height": height,
            "bboxes": boxes,
            "question_ids": [str(v) for v in row.get("question_ids", [])],
            "kinds": [str(v) for v in row.get("kinds", [])],
        })

    manifest = {
        "dataset": "ccace/chinese-exam-question-regions",
        "split": "test",
        "test_split_pages": len(frame),
        "sample_pages": len(pages),
        "pages": pages,
        "note": "Images are temporary workflow inputs; do not publish them as artifacts.",
    }
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "dataset": manifest["dataset"],
        "split": manifest["split"],
        "test_split_pages": len(frame),
        "sample_pages": len(pages),
        "ground_truth_question_boxes": sum(len(page["bboxes"]) for page in pages),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
