#!/usr/bin/env python3
"""Run CPU OCR/layout inference and evaluate question grouping against synthetic truth."""
import argparse
import json
import re
import time
from pathlib import Path

from paddleocr import PaddleOCR, LayoutDetection

QUESTION_START = re.compile(r"^\s*[(（]?\s*(\d{1,3})\s*[)）.、．]")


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


def extract_ocr(result):
    data = as_dict(result)
    texts = data.get("rec_texts", []) or []
    boxes = data.get("rec_boxes", []) or data.get("dt_polys", [])
    rows = []
    for text, box in zip(texts, boxes):
        try:
            if len(box) > 0 and isinstance(box[0], (list, tuple)):
                points = [[float(point[0]), float(point[1])] for point in box]
                bbox = [
                    min(point[0] for point in points),
                    min(point[1] for point in points),
                    max(point[0] for point in points),
                    max(point[1] for point in points),
                ]
            else:
                values = [float(value) for value in box]
                bbox = values[:4]
            rows.append({"text": str(text), "bbox": bbox})
        except Exception:
            continue
    return rows


def extract_layout(result):
    data = as_dict(result)
    output = []
    for box in data.get("boxes", []) or []:
        if isinstance(box, dict) and len(box.get("coordinate", [])) >= 4:
            output.append({
                "label": box.get("label", "unknown"),
                "score": float(box.get("score", 0)),
                "bbox": box["coordinate"][:4],
            })
    return output


def intersection_over_union(first, second):
    x1, y1 = max(first[0], second[0]), max(first[1], second[1])
    x2, y2 = min(first[2], second[2]), min(first[3], second[3])
    intersection = max(0, x2 - x1) * max(0, y2 - y1)
    area_first = max(0, first[2] - first[0]) * max(0, first[3] - first[1])
    area_second = max(0, second[2] - second[0]) * max(0, second[3] - second[1])
    return intersection / max(area_first + area_second - intersection, 1)


def infer_columns(lines, width):
    """Infer column gutters from OCR geometry; never read ground-truth layout."""
    centers = []
    for line in lines:
        x1, y1, x2, y2 = line["bbox"]
        if x2 - x1 < width * 0.72 and y1 > 70:
            centers.append((x1 + x2) / 2)
    centers.sort()
    if len(centers) < 6:
        return [(0.0, float(width))]
    gaps = [(centers[i + 1] - centers[i], i) for i in range(len(centers) - 1)]
    gap, index = max(gaps, default=(0.0, 0))
    if gap < width * 0.18:
        return [(0.0, float(width))]
    split = (centers[index] + centers[index + 1]) / 2
    return [(0.0, split), (split, float(width))]


def build_question_groups(lines, page, expected_number):
    """Group OCR lines by inferred columns and parent markers, independent of GT layout."""
    columns = infer_columns(lines, page["width"])
    predictions = []
    all_candidates = []

    for column, (left, right) in enumerate(columns):
        column_lines = [
            line for line in lines
            if left <= (line["bbox"][0] + line["bbox"][2]) / 2 <= right
            and line["bbox"][1] > 70
        ]
        column_lines.sort(key=lambda line: (line["bbox"][1], line["bbox"][0]))
        active = None
        for line in column_lines:
            match = QUESTION_START.match(line["text"])
            number = int(match.group(1)) if match else None
            if number is not None:
                all_candidates.append(number)
            if number is not None and expected_number <= number <= expected_number + 5:
                active = {"number": number, "lines": [line], "column": column,
                          "bounds": [left, right]}
                predictions.append(active)
                expected_number = number + 1
            elif active is not None:
                active["lines"].append(line)

    for group in predictions:
        boxes = [line["bbox"] for line in group["lines"]]
        left, right = group["bounds"]
        group["bbox"] = [
            max(0.0, left),
            max(0.0, min(box[1] for box in boxes) - 8),
            min(float(page["width"]), right),
            min(float(page["height"]), max(box[3] for box in boxes) + 24),
        ]
        group["line_count"] = len(boxes)

    predictions.sort(key=lambda item: item["number"])
    return predictions, expected_number, all_candidates


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", default="phase5/testdata/manifest.json")
    parser.add_argument("--out", default="phase5/reports/question-segmentation.json")
    args = parser.parse_args()

    manifest_path = Path(args.manifest)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    ocr = PaddleOCR(lang="ch")
    layout = LayoutDetection(model_name="PP-DocLayoutV3")

    report = {
        "status": "running",
        "model": {
            "ocr": "PaddleOCR 3.8.0 lang=ch",
            "layout": "PP-DocLayoutV3",
            "device": "CPU",
        },
        "synthetic_only": True,
        "pages": [],
    }
    started = time.perf_counter()
    expected_number = 1
    total_candidates = 0
    accepted_predictions = 0

    for page in manifest["pages"]:
        image_path = manifest_path.parent / page["image"]
        ocr_lines = []
        layout_boxes = []

        for result in ocr.predict(input=str(image_path)):
            ocr_lines.extend(extract_ocr(result))
        for result in layout.predict(str(image_path), batch_size=1, layout_nms=True):
            layout_boxes.extend(extract_layout(result))

        predictions, expected_number, candidates = build_question_groups(
            ocr_lines, page, expected_number
        )
        total_candidates += len(candidates)
        accepted_predictions += len(predictions)

        prediction_by_number = {item["number"]: item for item in predictions}
        matches = []
        for truth in page["questions"]:
            prediction = prediction_by_number.get(truth["number"])
            if prediction is None:
                matches.append({
                    "question_id": truth["question_id"],
                    "question_number": truth["number"],
                    "iou": 0.0,
                    "predicted_number": None,
                    "line_count": 0,
                })
            else:
                matches.append({
                    "question_id": truth["question_id"],
                    "question_number": truth["number"],
                    "iou": round(intersection_over_union(truth["bbox"], prediction["bbox"]), 4),
                    "predicted_number": prediction["number"],
                    "line_count": prediction["line_count"],
                    "predicted_bbox": [round(value, 1) for value in prediction["bbox"]],
                })

        report["pages"].append({
            "page_id": page["page_id"],
            "inferred_column_count": len(infer_columns(ocr_lines, page["width"])),
            "gt_question_count": len(page["questions"]),
            "ocr_line_count": len(ocr_lines),
            "layout_element_count": len(layout_boxes),
            "candidate_number_count": len(candidates),
            "predicted_question_count": len(predictions),
            "matches": matches,
            "layout_labels": sorted(set(item["label"] for item in layout_boxes)),
        })
        print(
            f'{page["page_id"]}: OCR={len(ocr_lines)} lines, '
            f'layout={len(layout_boxes)} elements, '
            f'candidate markers={len(candidates)}, '
            f'accepted question starts={len(predictions)}/{len(page["questions"])}'
        )

    all_matches = [
        match for page in report["pages"] for match in page["matches"]
    ]
    true_positives = sum(match["predicted_number"] is not None for match in all_matches)
    precision = true_positives / max(accepted_predictions, 1)
    recall = true_positives / max(len(all_matches), 1)
    f1 = 2 * precision * recall / max(precision + recall, 1e-9)

    report.update({
        "status": "completed",
        "page_count": len(report["pages"]),
        "ground_truth_question_count": len(all_matches),
        "candidate_marker_count": total_candidates,
        "accepted_prediction_count": accepted_predictions,
        "question_marker_precision": round(precision, 4),
        "question_marker_recall": round(recall, 4),
        "question_marker_f1": round(f1, 4),
        "mean_question_crop_iou": round(
            sum(match["iou"] for match in all_matches) / max(len(all_matches), 1), 4
        ),
        "iou_at_0_5_rate": round(
            sum(match["iou"] >= 0.5 for match in all_matches) / max(len(all_matches), 1), 4
        ),
        "elapsed_seconds": round(time.perf_counter() - started, 2),
        "limitations": [
            "Synthetic printed pages only; no handwriting or camera-captured pages.",
            "Parent question numbering is evaluated on a synthetic continuous sequence; section resets and hierarchy require dedicated tests.",
            "PP-DocLayoutV3 detects generic document elements, not logical question IDs.",
            "Synthetic generator labels are not independent real-world annotations.",
            "Cross-page question stitching is not tested; current predictions are page-local.",
        ],
    })

    output_path = Path(args.out)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(
        {key: value for key, value in report.items() if key != "pages"},
        ensure_ascii=False,
        indent=2,
    ))


if __name__ == "__main__":
    main()
