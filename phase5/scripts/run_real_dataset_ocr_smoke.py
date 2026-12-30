#!/usr/bin/env python3
"""CPU-only OCR smoke test on real Chinese exam pages.

Uses the public test split, runs PaddleOCR on full pages, and maps recognized
text lines into the dataset's question boxes. No source images or OCR text are
written to artifacts. The dataset has no transcription ground truth, so this
reports coverage/confidence proxies rather than CER/WER accuracy.
"""
import io
import json
import time
from pathlib import Path

import pandas as pd
from PIL import Image
from paddleocr import PaddleOCR

URL = "https://huggingface.co/datasets/ccace/chinese-exam-question-regions/resolve/main/test-00000-of-00001.parquet"
OUT = Path("phase5/reports/real-dataset-ocr-smoke.json")


def unpack(value):
    if isinstance(value, dict):
        return value.get("bytes") or b""
    return value if isinstance(value, (bytes, bytearray)) else b""


def as_dict(value):
    if hasattr(value, "json"):
        value = value.json
        if callable(value):
            value = value()
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except Exception:
            return {}
    if isinstance(value, dict) and isinstance(value.get("res"), dict):
        return value["res"]
    return value if isinstance(value, dict) else {}


def box_from(value):
    try:
        if len(value) and isinstance(value[0], (list, tuple)):
            points = [[float(p[0]), float(p[1])] for p in value]
            return [
                min(p[0] for p in points), min(p[1] for p in points),
                max(p[0] for p in points), max(p[1] for p in points),
            ]
        values = [float(v) for v in value]
        return values[:4] if len(values) >= 4 else None
    except Exception:
        return None


def extract_lines(result):
    data = as_dict(result)
    texts = data.get("rec_texts", []) or []
    boxes = data.get("rec_boxes", []) or data.get("dt_polys", []) or []
    scores = data.get("rec_scores", []) or []
    lines = []
    for index, (text, raw_box) in enumerate(zip(texts, boxes)):
        bbox = box_from(raw_box)
        if not bbox:
            continue
        try:
            score = float(scores[index]) if index < len(scores) else None
        except Exception:
            score = None
        text = str(text).strip()
        if text:
            lines.append({"text": text, "bbox": bbox, "score": score})
    return lines


def main():
    import requests

    started = time.perf_counter()
    response = requests.get(URL, timeout=180)
    response.raise_for_status()
    parquet_path = Path("/tmp/ceqr-ocr-test.parquet")
    parquet_path.write_bytes(response.content)
    frame = pd.read_parquet(parquet_path)

    # Same deterministic 12-page spread as the earlier layout smoke test.
    indices = sorted(set(round(i * (len(frame) - 1) / 11) for i in range(12)))
    ocr = PaddleOCR(lang="ch")
    page_reports = []
    total_questions = total_covered = total_lines = total_chars = 0
    confidence_values = []

    for sample_index, row_index in enumerate(indices):
        row = frame.iloc[row_index]
        image_bytes = unpack(row["image"])
        if not image_bytes:
            raise RuntimeError(f"missing image bytes at row {row_index}")
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        image_path = Path(f"/tmp/ceqr-ocr-{sample_index}.jpg")
        image.save(image_path, quality=95)

        lines = []
        for result in ocr.predict(input=str(image_path)):
            lines.extend(extract_lines(result))

        question_reports = []
        for q_index, raw_bbox in enumerate(row["bboxes"]):
            x1, y1, x2, y2 = [float(v) for v in raw_bbox]
            assigned = []
            for line in lines:
                bx1, by1, bx2, by2 = line["bbox"]
                cx, cy = (bx1 + bx2) / 2, (by1 + by2) / 2
                if x1 <= cx <= x2 and y1 <= cy <= y2:
                    assigned.append(line)
            chars = sum(len(item["text"]) for item in assigned)
            scores = [item["score"] for item in assigned if item["score"] is not None]
            question_reports.append({
                "question_id": str(row["question_ids"][q_index]) if q_index < len(row["question_ids"]) else str(q_index + 1),
                "kind": str(row["kinds"][q_index]) if q_index < len(row["kinds"]) else "unknown",
                "ocr_line_count": len(assigned),
                "recognized_characters": chars,
                "mean_recognition_score": round(sum(scores) / len(scores), 4) if scores else None,
            })

        covered = sum(item["ocr_line_count"] > 0 for item in question_reports)
        page_chars = sum(item["recognized_characters"] for item in question_reports)
        page_lines = sum(item["ocr_line_count"] for item in question_reports)
        page_scores = [item["mean_recognition_score"] for item in question_reports if item["mean_recognition_score"] is not None]
        total_questions += len(question_reports)
        total_covered += covered
        total_lines += page_lines
        total_chars += page_chars
        confidence_values.extend(page_scores)

        page_reports.append({
            "page_id": str(row["page_id"]),
            "subject": str(row["subject"]),
            "question_count": len(question_reports),
            "questions_with_ocr_text": covered,
            "ocr_question_coverage": round(covered / max(len(question_reports), 1), 4),
            "recognized_lines_in_question_boxes": page_lines,
            "recognized_characters_in_question_boxes": page_chars,
            "mean_recognition_score": round(sum(page_scores) / len(page_scores), 4) if page_scores else None,
            "questions": question_reports,
        })
        print(
            f'{row["page_id"]}: {row["subject"]}, '
            f'questions={len(question_reports)}, OCR-covered={covered}, '
            f'lines={page_lines}, chars={page_chars}'
        )

    report = {
        "dataset": "ccace/chinese-exam-question-regions",
        "split": "test",
        "sample_pages": len(page_reports),
        "test_split_pages": len(frame),
        "ocr_model": "PaddleOCR 3.8.0 lang=ch",
        "device": "CPU",
        "ground_truth_question_boxes": total_questions,
        "questions_with_nonempty_ocr": total_covered,
        "question_ocr_coverage": round(total_covered / max(total_questions, 1), 4),
        "recognized_lines_inside_question_boxes": total_lines,
        "recognized_characters_inside_question_boxes": total_chars,
        "mean_recognition_score": round(sum(confidence_values) / len(confidence_values), 4) if confidence_values else None,
        "elapsed_seconds": round(time.perf_counter() - started, 2),
        "pages": page_reports,
        "limitations": [
            "The dataset provides question bounding boxes and question IDs, but no ground-truth transcription text.",
            "Character error rate (CER), word error rate (WER), and semantic correctness cannot be calculated.",
            "Question OCR coverage means at least one recognized line center falls inside a ground-truth question box; it is not a text accuracy metric.",
            "This uses ground-truth question boxes to isolate OCR behavior; it does not measure end-to-end automatic question detection plus OCR.",
            "Only 12 of 136 test pages are sampled; no images or recognized text are uploaded as artifacts.",
        ],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({key: value for key, value in report.items() if key != "pages"}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
