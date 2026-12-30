#!/usr/bin/env python3
"""Generate synthetic printed-math formula/page fixtures; no OCR is performed."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

SAMPLES = [
    ("F001","Q1",r"x^2+3x+2=0","quadratic"),
    ("F002","Q1",r"x^2-5x+6=0","quadratic"),
    ("F003","Q1",r"x^2=16","quadratic"),
    ("F004","Q1",r"(x-3)^2=0","quadratic"),
    ("F005","Q2",r"(x+1)(x+2)=0","factorization"),
    ("F006","Q2",r"x^2-9=(x-3)(x+3)","factorization"),
    ("F007","Q2",r"2x+6=2(x+3)","factorization"),
    ("F008","Q2",r"x^2+5x+6=(x+2)(x+3)","factorization"),
    ("F009","Q3",r"\frac{3}{4}+\frac{1}{2}=\frac{5}{4}","fraction"),
    ("F010","Q3",r"\frac{2}{3}+\frac{1}{6}=\frac{5}{6}","fraction"),
    ("F011","Q3",r"\frac{5}{8}-\frac{1}{4}=\frac{3}{8}","fraction"),
    ("F012","Q3",r"\frac{2}{5}\times\frac{15}{4}=\frac{3}{2}","fraction"),
    ("F013","Q4",r"\sqrt{49}=7","radical"),
    ("F014","Q4",r"\sqrt{81}=9","radical"),
    ("F015","Q4",r"\sqrt{50}=5\sqrt{2}","radical"),
    ("F016","Q4",r"\sqrt{2}\times\sqrt{8}=4","radical"),
    ("F017","Q5",r"2^3\times 2^2=2^5","exponent"),
    ("F018","Q5",r"3^2\times 3^3=3^5","exponent"),
    ("F019","Q5",r"(2^3)^2=2^6","exponent"),
    ("F020","Q5",r"\frac{2^4}{2^2}=2^2","exponent"),
    ("F021","Q6",r"y=2x-1","linear_equation"),
    ("F022","Q6",r"y=3x+2","linear_equation"),
    ("F023","Q6",r"4x-7=9","linear_equation"),
    ("F024","Q6",r"3x+5=2x+11","linear_equation"),
    ("F025","Q7",r"x+y=7,\quad x-y=1","system"),
    ("F026","Q7",r"2x+y=8,\quad x-y=1","system"),
    ("F027","Q7",r"x+2y=8,\quad 2x-y=1","system"),
    ("F028","Q7",r"3x+y=10,\quad x+y=4","system"),
    ("F029","Q8",r"2x+3<9","inequality"),
    ("F030","Q8",r"-3x\geq 6","inequality"),
    ("F031","Q8",r"a^2+b^2=c^2","geometry"),
    ("F032","Q8",r"S=\frac{1}{2}bh","geometry"),
]

def render_formula(latex, out):
    fig = plt.figure(figsize=(7.0, 1.15), dpi=160)
    fig.patch.set_facecolor("white")
    fig.text(0.04, 0.5, "$" + latex + "$", fontsize=25, va="center", ha="left", color="black")
    fig.savefig(out, bbox_inches="tight", pad_inches=0.16, facecolor="white")
    plt.close(fig)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="phase4/testdata")
    root = Path(parser.parse_args().out)
    crops = root / "formula_crops"
    crops.mkdir(parents=True, exist_ok=True)

    records = []
    rendered = []
    y = 120
    for fid, qid, latex, kind in SAMPLES:
        path = crops / (fid + ".png")
        render_formula(latex, path)
        crop = Image.open(path).convert("RGB")
        bbox = [40, y, 40 + crop.width, y + crop.height]
        records.append({
            "formula_id": fid,
            "question_id": qid,
            "formula_type": kind,
            "latex": latex,
            "crop_path": "formula_crops/" + fid + ".png",
            "page_id": "SYNTH-PAGE-001",
            "bbox_xyxy": bbox,
            "source_kind": "synthetic_printed",
        })
        rendered.append((crop, (40, y)))
        y += crop.height + 105

    page_width = 1200
    page_height = y + 80
    page = Image.new("RGB", (page_width, page_height), "white")
    for crop, position in rendered:
        page.paste(crop, position)
    page_path = root / "synthetic_answer_page.png"
    page.save(page_path)

    question_regions = []
    for qid in dict.fromkeys(item["question_id"] for item in records):
        group = [item["bbox_xyxy"] for item in records if item["question_id"] == qid]
        question_regions.append({
            "question_id": qid,
            "page_id": "SYNTH-PAGE-001",
            "bbox_xyxy": [20, min(box[1] for box in group) - 20,
                          1180, max(box[3] for box in group) + 20],
        })

    manifest = {
        "schema_version": "1.1",
        "dataset_kind": "synthetic_printed_formula_fixture",
        "page": {
            "page_id": "SYNTH-PAGE-001",
            "image_path": page_path.name,
            "width": page.width,
            "height": page.height,
        },
        "question_regions": question_regions,
        "formulas": records,
        "limitations": [
            "Synthetic printed formulas only; no handwriting.",
            "Ground-truth boxes are generated from the same rendering pipeline.",
            "No formula OCR model predictions are produced by this generator.",
        ],
    }
    (root / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Generated {len(records)} synthetic formula crops, {len(question_regions)} question regions, and one page ({page.width}x{page.height}).")

if __name__ == "__main__":
    main()
