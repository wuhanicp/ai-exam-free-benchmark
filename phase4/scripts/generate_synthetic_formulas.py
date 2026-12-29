#!/usr/bin/env python3
"""Generate synthetic printed-math formula/page fixtures; no OCR is performed."""
import argparse, json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

SAMPLES = [
 ("F001","Q1",r"x^2+3x+2=0","quadratic"),
 ("F002","Q1",r"(x+1)(x+2)=0","factorization"),
 ("F003","Q2",r"\frac{3}{4}+\frac{1}{2}=\frac{5}{4}","fraction"),
 ("F004","Q2",r"\frac{x}{3}=2","fraction_equation"),
 ("F005","Q3",r"\sqrt{49}=7","radical"),
 ("F006","Q3",r"2^3\times 2^2=2^5","exponent"),
 ("F007","Q4",r"y=2x-1","linear_equation"),
 ("F008","Q4",r"x+y=5,\quad x-y=1","system"),
]

def render_formula(latex, out):
    fig=plt.figure(figsize=(7.0,1.15),dpi=160)
    fig.patch.set_facecolor("white")
    fig.text(0.04,0.5,"$"+latex+"$",fontsize=25,va="center",ha="left",color="black")
    fig.savefig(out,bbox_inches="tight",pad_inches=0.16,facecolor="white")
    plt.close(fig)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",default="phase4/testdata")
    root=Path(parser.parse_args().out)
    crops=root/"formula_crops"; crops.mkdir(parents=True,exist_ok=True)
    page=Image.new("RGB",(1600,2600),"white")
    records=[]; y=120
    for fid,qid,latex,kind in SAMPLES:
        path=crops/(fid+".png"); render_formula(latex,path)
        crop=Image.open(path).convert("RGB"); page.paste(crop,(180,y))
        records.append({"formula_id":fid,"question_id":qid,"formula_type":kind,
          "latex":latex,"crop_path":"formula_crops/"+fid+".png",
          "page_id":"SYNTH-PAGE-001","bbox_xyxy":[180,y,180+crop.width,y+crop.height],
          "source_kind":"synthetic_printed"})
        y+=crop.height+105
    page_path=root/"synthetic_answer_page.png"; page.save(page_path)
    question_regions=[]
    for qid in dict.fromkeys(item["question_id"] for item in records):
        group=[item["bbox_xyxy"] for item in records if item["question_id"]==qid]
        question_regions.append({"question_id":qid,"page_id":"SYNTH-PAGE-001",
          "bbox_xyxy":[100,min(box[1] for box in group)-20,1500,max(box[3] for box in group)+20]})
    manifest={"schema_version":"1.0","dataset_kind":"synthetic_printed_formula_fixture",
      "page":{"page_id":"SYNTH-PAGE-001","image_path":page_path.name,
      "width":page.width,"height":page.height},"question_regions":question_regions,"formulas":records,
      "limitations":["Synthetic printed formulas only; no handwriting.",
      "Ground-truth boxes are generated from the same rendering pipeline.",
      "No formula OCR model predictions are produced."]}
    (root/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    print("Generated",len(records),"synthetic formula crops and one page at",root)
if __name__=="__main__": main()
