#!/usr/bin/env python3
"""Run genuine UniMERNet tiny inference on synthetic formula crops, CPU only."""
import argparse
import json
import time
from pathlib import Path

import torch
from PIL import Image


def norm_latex(value):
    return "".join(value.split()).replace(r"\,", "").replace(r"\!", "")


def levenshtein(a, b):
    previous = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        current = [i]
        for j, cb in enumerate(b, 1):
            current.append(min(current[-1] + 1, previous[j] + 1, previous[j - 1] + (ca != cb)))
        previous = current
    return previous[-1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", default="phase4/testdata/manifest.json")
    parser.add_argument("--config", default="configs/demo_cpu.yaml")
    parser.add_argument("--out", default="phase4/reports/unimernet-tiny-cpu.json")
    args = parser.parse_args()

    torch.set_num_threads(2)
    torch.set_grad_enabled(False)
    device = torch.device("cpu")
    from unimernet.common.config import Config
    import unimernet.tasks as tasks
    from unimernet.processors import load_processor

    cfg_args = argparse.Namespace(cfg_path=args.config, options=None)
    cfg = Config(cfg_args)
    task = tasks.setup_task(cfg)
    model = task.build_model(cfg).to(device)
    model.eval()
    vis_processor = load_processor(
        "formula_image_eval",
        cfg.config.datasets.formula_rec_eval.vis_processor.eval,
    )

    manifest_path = Path(args.manifest)
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    rows = []
    for item in data["formulas"]:
        image_path = manifest_path.parent / item["crop_path"]
        with Image.open(image_path) as image:
            tensor = vis_processor(image.convert("RGB")).unsqueeze(0).to(device)
        started = time.perf_counter()
        with torch.inference_mode():
            output = model.generate({"image": tensor})
        elapsed = time.perf_counter() - started
        prediction = output["pred_str"][0]
        reference = item["latex"]
        distance = levenshtein(norm_latex(reference), norm_latex(prediction))
        denominator = max(len(norm_latex(reference)), len(norm_latex(prediction)), 1)
        rows.append({
            "formula_id": item["formula_id"],
            "question_id": item["question_id"],
            "formula_type": item["formula_type"],
            "reference_latex": reference,
            "predicted_latex": prediction,
            "exact_match_normalized": norm_latex(reference) == norm_latex(prediction),
            "normalized_edit_similarity": round(1 - distance / denominator, 6),
            "inference_seconds": round(elapsed, 4),
        })
        print(f'{item["formula_id"]}: {elapsed:.3f}s; exact={rows[-1]["exact_match_normalized"]}')

    by_type = {}
    for row in rows:
        bucket = by_type.setdefault(row["formula_type"], {"count": 0, "exact_match_count": 0, "mean_edit_similarity": 0.0})
        bucket["count"] += 1
        bucket["exact_match_count"] += int(row["exact_match_normalized"])
        bucket["mean_edit_similarity"] += row["normalized_edit_similarity"]
    for bucket in by_type.values():
        bucket["exact_match_rate"] = round(bucket["exact_match_count"] / bucket["count"], 6)
        bucket["mean_edit_similarity"] = round(bucket["mean_edit_similarity"] / bucket["count"], 6)

    report = {
        "status": "completed",
        "model": "UniMERNet tiny",
        "device": "cpu",
        "torch_version": torch.__version__,
        "sample_count": len(rows),
        "normalized_exact_match_count": sum(r["exact_match_normalized"] for r in rows),
        "normalized_exact_match_rate": round(sum(r["exact_match_normalized"] for r in rows) / max(len(rows), 1), 6),
        "mean_normalized_edit_similarity": round(sum(r["normalized_edit_similarity"] for r in rows) / max(len(rows), 1), 6),
        "mean_inference_seconds": round(sum(r["inference_seconds"] for r in rows) / max(len(rows), 1), 4),
        "by_formula_type": by_type,
        "dataset_kind": data["dataset_kind"],
        "synthetic_only": True,
        "handwriting_evaluated": False,
        "results": rows,
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "results"}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
