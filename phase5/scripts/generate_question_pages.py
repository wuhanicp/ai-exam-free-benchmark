#!/usr/bin/env python3
"""Generate synthetic Chinese exam pages with question-level ground truth."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path("phase5/testdata")
W, H = 1600, 2600
FONT_PATH = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    font = ImageFont.truetype(FONT_PATH, 34)
    title = ImageFont.truetype(FONT_PATH, 46)
    small = ImageFont.truetype(FONT_PATH, 28)
    manifest = {
        "dataset_kind": "synthetic_chinese_exam_pages",
        "synthetic_only": True,
        "pages": [],
    }
    specs = [
        ("single", 5, "mixed"),
        ("double", 6, "choice"),
        ("single", 4, "long"),
        ("double", 6, "mixed"),
        ("single", 5, "subquestions"),
        ("double", 6, "mixed"),
        ("single", 4, "crosspage"),
        ("double", 6, "choice"),
        ("single", 5, "mixed"),
        ("double", 6, "subquestions"),
        ("single", 4, "geometry"),
        ("double", 6, "mixed"),
    ]
    prompts = [
        "解方程：2x+5=17。",
        "计算：3/4+2/5，并写出计算过程。",
        "已知函数 y=2x-3，求当 x=4 时 y 的值。",
        "某班有 40 名学生，数学测试平均分为 82 分。",
        "如图，已知 AB∥CD，求角度 x 的大小。",
        "将多项式 x²-5x+6 因式分解。",
    ]

    next_question_number = 1
    for page_index, (layout, count, kind) in enumerate(specs, 1):
        image = Image.new("RGB", (W, H), "white")
        draw = ImageDraw.Draw(image)
        draw.text((90, 55), f"初中数学综合练习卷  第{page_index}页", font=title, fill="black")
        draw.line((80, 130, W - 80, 130), fill="black", width=3)

        columns = 1 if layout == "single" else 2
        column_width = (W - 220) // columns
        rows = (count + columns - 1) // columns
        row_height = (H - 260) // rows
        slots = [(column, row) for column in range(columns) for row in range(rows)]
        slots = slots[:count]
        questions = []

        for slot_index, (column, row) in enumerate(slots):
            x = 90 + column * (column_width + 40)
            y = 180 + row * row_height
            top = y
            question_number = next_question_number + slot_index

            draw.text((x, y), f"({question_number})", font=font, fill="black")
            y += 55
            draw.text(
                (x + 85, y),
                prompts[(question_number - 1) % len(prompts)],
                font=font,
                fill="black",
            )
            y += 65

            if kind in ("choice", "mixed") and slot_index % 2 == 0:
                draw.text(
                    (x + 85, y),
                    "A. 3      B. 4      C. 5      D. 6",
                    font=small,
                    fill="black",
                )
                y += 55
            elif kind in ("subquestions", "long", "geometry") or slot_index % 3 == 0:
                draw.text(
                    (x + 85, y),
                    "（1）写出依据；（2）说明推理过程。",
                    font=small,
                    fill="black",
                )
                y += 60
                draw.line((x + 85, y + 30, x + column_width - 30, y + 30), fill="#777", width=2)
                y += 85
            else:
                draw.text(
                    (x + 85, y),
                    "答：____________________________",
                    font=small,
                    fill="black",
                )
                y += 55

            questions.append({
                "question_id": f"P{page_index:02d}Q{slot_index + 1:02d}",
                "number": question_number,
                "bbox": [x - 8, top, min(x + column_width - 15, W - 40), y + 20],
                "column": column,
            })

        filename = f"page_{page_index:02d}.png"
        image.save(OUT / filename)
        manifest["pages"].append({
            "page_id": f"P{page_index:02d}",
            "image": filename,
            "width": W,
            "height": H,
            "layout": layout,
            "questions": questions,
        })
        next_question_number += count

    (OUT / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    total = sum(len(page["questions"]) for page in manifest["pages"])
    print(f"Generated {len(specs)} pages and {total} question regions.")


if __name__ == "__main__":
    main()
