#!/usr/bin/env python3
"""Run genuine UniMERNet tiny inference on synthetic formula crops, CPU only."""
import argparse
import json
import re
import time
from pathlib import Path

import torch
from PIL import Image


def norm_latex(value):
    value = value.replace(r"\ ", "")
    return "".join(value.split()).replace(r"\,", "").replace(r"\!", "")


def strip_outer_braces(value):
    while value.startswith("{") and value.endswith("}"):
        depth = 0
        closes_at_end = False
        for index, char in enumerate(value):
            if char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
                if depth == 0:
                    closes_at_end = index == len(value) - 1
                    break
        if not closes_at_end:
            break
        value = value[1:-1]
    return value


def format_norm_latex(value):
    """Conservative formatting normalization; not mathematical equivalence."""
    value = norm_latex(value)
    for command in (r"\textstyle", r"\displaystyle", r"\,", r"\!", r"\:", r"\;", r"\quad", r"\qquad", r"\enspace", r"\ "):
        value = value.replace(command, "")
    value = re.sub(r"\\begin\{array\}\{[lcr]+\}(.*?)\\end\{array\}", r"\1", value)
    # Drop only redundant grouping braces around a complete fraction or radical atom.
    fraction = re.compile(r"\{(\\frac\{(?:[^{}]|\{[^{}]*\})*\}\{(?:[^{}]|\{[^{}]*\})*\})\}")
    radical = re.compile(r"\{(\\sqrt\{(?:[^{}]|\{[^{}]*\})*\})\}")
    previous = None
    while previous != value:
        previous = value
        value = fraction.sub(r"\1", value)
        value = radical.sub(r"\1", value)
    value = strip_outer_braces(value)
    # LaTeX treats a single unbraced exponent token and its braced form alike.
    value = re.sub(r"\^([A-Za-z0-9])", r"^{\1}", value)
    return value


def validate_normalizer():
    cases = [
        (r"x ^ { 2 }", r"x^2"),
        (r"\textstyle { {\frac { 3 } { 4 } } }", r"\frac{3}{4}"),
        (r"\begin{array} { r } { S = \frac { 1 } { 2 } b h } \end{array}", r"S=\frac{1}{2}bh"),
        (r"\, a ^ { 2 } + b ^ { 2 } = c ^ { 2 }", r"a^2+b^2=c^2"),
        (r"{ \sqrt { 49 } }", r"\sqrt{49}"),
        (r"{ \frac { 2 ^ { 4 } } { 2 ^ { 2 } } }", r"\frac{2^4}{2^2}"),
        (r"{ \sqrt { 2 \  } }", r"\sqrt{2}"),
    ]
    for actual, expected in cases:
        if format_norm_latex(actual) != format_norm_latex(expected):
            raise AssertionError(f"format normalizer regression: {actual!r} != {expected!r}")


def levenshtein(a, b):
    previous = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        current = [i]
        for j, cb in enumerate(b, 1):
            current.append(min(current[-1] + 1, previous[j] + 1, previous[j - 1] + (ca != cb)))
        previous = current
    return previous[-1]


def similarity(a, b):
    denominator = max(len(a), len(b), 1)
    return round(1 - levenshtein(a, b) / denominator, 6)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", default="phase4/testdata/manifest.json")
    parser.add_argument("--config", default="configs/demo_cpu.yaml")
    parser.add_argument("--out", default="phase4/reports/unimernet-tiny-cpu.json")
    args = parser.parse_args()

    validate_normalizer()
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
        strict_reference, strict_prediction = norm_latex(reference), norm_latex(prediction)
        format_reference, format_prediction = format_norm_latex(reference), format_norm_latex(prediction)
        rows.append({
            "formula_id": item["formula_id"],
            "question_id": item["question_id"],
            "formula_type": item["formula_type"],
            "reference_latex": reference,
            "predicted_latex": prediction,
            "strict_exact_match": strict_reference == strict_prediction,
            "strict_edit_similarity": similarity(strict_reference, strict_prediction),
            "format_normalized_exact_match": format_reference == format_prediction,
            "format_normalized_edit_similarity": similarity(format_reference, format_prediction),
            "inference_seconds": round(elapsed, 4),
        })
        print(f'{item["formula_id"]}: {elapsed:.3f}s; format_exact={rows[-1]["format_normalized_exact_match"]}')

    by_type = {}
    for row in rows:
        bucket = by_type.setdefault(row["formula_type"], {
            "count": 0,
            "strict_exact_match_count": 0,
            "format_normalized_exact_match_count": 0,
            "mean_format_normalized_edit_similarity": 0.0,
        })
        bucket["count"] += 1
        bucket["strict_exact_match_count"] += int(row["strict_exact_match"])
        bucket["format_normalized_exact_match_count"] += int(row["format_normalized_exact_match"])
        bucket["mean_format_normalized_edit_similarity"] += row["format_normalized_edit_similarity"]
    for bucket in by_type.values():
        bucket["strict_exact_match_rate"] = round(bucket["strict_exact_match_count"] / bucket["count"], 6)
        bucket["format_normalized_exact_match_rate"] = round(bucket["format_normalized_exact_match_count"] / bucket["count"], 6)
        bucket["mean_format_normalized_edit_similarity"] = round(bucket["mean_format_normalized_edit_similarity"] / bucket["count"], 6)

    report = {
        "status": "completed",
        "model": "UniMERNet tiny",
        "device": "cpu",
        "torch_version": torch.__version__,
        "sample_count": len(rows),
        "strict_exact_match_count": sum(r["strict_exact_match"] for r in rows),
        "strict_exact_match_rate": round(sum(r["strict_exact_match"] for r in rows) / max(len(rows), 1), 6),
        "format_normalized_exact_match_count": sum(r["format_normalized_exact_match"] for r in rows),
        "format_normalized_exact_match_rate": round(sum(r["format_normalized_exact_match"] for r in rows) / max(len(rows), 1), 6),
        "mean_strict_edit_similarity": round(sum(r["strict_edit_similarity"] for r in rows) / max(len(rows), 1), 6),
        "mean_format_normalized_edit_similarity": round(sum(r["format_normalized_edit_similarity"] for r in rows) / max(len(rows), 1), 6),
        "mean_inference_seconds": round(sum(r["inference_seconds"] for r in rows) / max(len(rows), 1), 4),
        "by_formula_type": by_type,
        "normalization_note": "Formatting-tolerant string comparison only; not mathematical equivalence and not official CDM.",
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
