#!/usr/bin/env python3
"""Run explicit PP-OCRv5 server models on the Phase 1 synthetic pages.

This is a CPU/model smoke test on printed synthetic pages, not a handwriting benchmark.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from paddleocr import PaddleOCR
import paddleocr


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, default=Path("phase1/testdata"))
    parser.add_argument("--out-dir", type=Path, default=Path("phase2/reports/ppocrv5"))
    args = parser.parse_args()

    images = sorted(args.input_dir.glob("synthetic_page_*.png"))
    if not images:
        raise SystemExit(f"No synthetic_page_*.png found in {args.input_dir}")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    engine = PaddleOCR(
        text_detection_model_name="PP-OCRv5_server_det",
        text_recognition_model_name="PP-OCRv5_server_rec",
        use_doc_orientation_classify=False,
        use_doc_unwarping=False,
        use_textline_orientation=False,
        device="cpu",
    )
    init_seconds = time.perf_counter() - started

    results_meta = []
    inference_started = time.perf_counter()
    for image in images:
        page_started = time.perf_counter()
        predictions = engine.predict(input=str(image))
        saved = 0
        for index, result in enumerate(predictions):
            output = args.out_dir / f"{image.stem}_{index}.json"
            if hasattr(result, "save_to_json"):
                result.save_to_json(str(output))
            else:
                payload = result.json if hasattr(result, "json") else result
                if callable(payload):
                    payload = payload()
                output.write_text(
                    json.dumps(payload, ensure_ascii=False, default=str, indent=2),
                    encoding="utf-8",
                )
            saved += 1
        results_meta.append({
            "image": image.name,
            "result_files": saved,
            "wall_seconds": round(time.perf_counter() - page_started, 3),
        })

    inference_seconds = time.perf_counter() - inference_started
    metadata = {
        "engine": "PaddleOCR",
        "paddleocr_version": getattr(paddleocr, "__version__", "unknown"),
        "det_model": "PP-OCRv5_server_det",
        "rec_model": "PP-OCRv5_server_rec",
        "device": "cpu",
        "sample_type": "synthetic printed pages",
        "handwriting_benchmark": False,
        "init_seconds": round(init_seconds, 3),
        "inference_seconds_total": round(inference_seconds, 3),
        "pages": results_meta,
        "warning": (
            "This run validates model/API/CPU execution on printed synthetic pages only. "
            "It does not measure genuine handwriting recognition or grading accuracy."
        ),
    }
    (args.out_dir / "run-metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(metadata, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
