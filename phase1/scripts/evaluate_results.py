#!/usr/bin/env python3
"""Evaluate synthetic exam OCR output against expected-string ground truth."""
from __future__ import annotations
import argparse
import json
import re
import unicodedata
from pathlib import Path
from typing import Any

DASH_TRANSLATION = str.maketrans({
    "\u2010": "-", "\u2011": "-", "\u2012": "-", "\u2013": "-",
    "\u2014": "-", "\u2015": "-", "\u2212": "-",
})

def normalize(value: str) -> str:
    value = unicodedata.normalize("NFKC", value).translate(DASH_TRANSLATION)
    return re.sub(r"\s+", "", value).casefold()

def collect_strings(value: Any) -> list[str]:
    out: list[str] = []
    if isinstance(value, str):
        out.append(value)
    elif isinstance(value, dict):
        for child in value.values():
            out.extend(collect_strings(child))
    elif isinstance(value, list):
        for child in value:
            out.extend(collect_strings(child))
    return out

def load_ocr_text(path: Path) -> str:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return "\n".join(collect_strings(data))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return path.read_text(encoding="utf-8", errors="replace")

def evaluate_pages(gt: dict[str, Any], page_texts: dict[int, str], engine: str) -> dict[str, Any]:
    page_results = []
    total = hits = 0
    for page in gt["ground_truth"]:
        page_no = int(page["page"])
        normalized = normalize(page_texts.get(page_no, ""))
        checks = []
        for expected in page["expected_strings"]:
            ok = normalize(expected) in normalized
            total += 1
            hits += int(ok)
            checks.append({"expected": expected, "found": ok})
        matched = sum(x["found"] for x in checks)
        page_results.append({
            "page": page_no, "matched": matched, "expected": len(checks),
            "recall": round(matched / len(checks), 4) if checks else None,
            "checks": checks,
        })
    return {
        "engine": engine, "metric": "expected_string_recall",
        "warning": "Key-string recall only; NOT CER, full transcription accuracy, formula structure accuracy, or production acceptance.",
        "matched": hits, "expected": total,
        "recall": round(hits / total, 4) if total else None,
        "pages": page_results,
    }

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ground-truth", type=Path, required=True)
    ap.add_argument("--paddle-dir", type=Path)
    ap.add_argument("--mineru-file", type=Path)
    ap.add_argument("--out", type=Path, default=Path("evaluation.json"))
    args = ap.parse_args()
    gt = json.loads(args.ground_truth.read_text(encoding="utf-8"))
    reports = []
    if args.paddle_dir:
        pages = {}
        for path in sorted(args.paddle_dir.glob("*.json")):
            match = re.search(r"page[_-]?(\d+)", path.stem, re.I)
            if match:
                pages[int(match.group(1))] = load_ocr_text(path)
        reports.append(evaluate_pages(gt, pages, "PaddleOCR"))
    if args.mineru_file:
        text = args.mineru_file.read_text(encoding="utf-8", errors="replace")
        normalized = normalize(text)
        checks = [
            {"page": int(page["page"]), "expected": expected,
             "found": normalize(expected) in normalized}
            for page in gt["ground_truth"]
            for expected in page["expected_strings"]
        ]
        matched = sum(item["found"] for item in checks)
        reports.append({
            "engine": "MinerU",
            "metric": "document_level_expected_string_recall",
            "warning": "Whole-document key-string recall only; page boundaries are not evaluated. NOT CER, full transcription accuracy, formula structure accuracy, or production acceptance.",
            "matched": matched, "expected": len(checks),
            "recall": round(matched / len(checks), 4) if checks else None,
            "checks": checks,
        })
    if not reports:
        ap.error("Provide --paddle-dir and/or --mineru-file")
    payload = {"dataset": gt.get("dataset"), "reports": reports}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
