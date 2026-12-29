#!/usr/bin/env python3
"""Validate synthetic formula fixture integrity and metric implementations."""
import argparse, json
from pathlib import Path

def levenshtein(a,b):
    previous=list(range(len(b)+1))
    for i,ca in enumerate(a,1):
        current=[i]
        for j,cb in enumerate(b,1):
            current.append(min(current[-1]+1,previous[j]+1,previous[j-1]+(ca!=cb)))
        previous=current
    return previous[-1]

def normalized_edit_similarity(a,b):
    return 1.0-levenshtein(a,b)/max(len(a),len(b),1)

def box_iou(a,b):
    ax1,ay1,ax2,ay2=a; bx1,by1,bx2,by2=b
    iw=max(0,min(ax2,bx2)-max(ax1,bx1)); ih=max(0,min(ay2,by2)-max(ay1,by1))
    inter=iw*ih
    area_a=max(0,ax2-ax1)*max(0,ay2-ay1); area_b=max(0,bx2-bx1)*max(0,by2-by1)
    union=area_a+area_b-inter
    return inter/union if union else 0.0

def metric_tests():
    assert levenshtein("abc","abc")==0
    assert levenshtein("abc","adc")==1
    assert normalized_edit_similarity("abc","abc")==1.0
    assert box_iou([0,0,10,10],[0,0,10,10])==1.0
    assert box_iou([0,0,10,10],[10,10,20,20])==0.0
    return {"levenshtein":"passed","normalized_edit_similarity":"passed","box_iou":"passed"}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--manifest",default="phase4/testdata/manifest.json")
    p.add_argument("--out",default="phase4/reports/fixture-validation.json")
    args=p.parse_args(); mp=Path(args.manifest); root=mp.parent
    data=json.loads(mp.read_text(encoding="utf-8")); page=data["page"]
    from PIL import Image
    page_path=root/page["image_path"]; assert page_path.is_file(),f"Missing {page_path}"
    with Image.open(page_path) as im: assert im.size==(page["width"],page["height"])
    ids=set(); questions=set()
    regions=data.get("question_regions",[])
    region_ids=[r["question_id"] for r in regions]
    assert len(region_ids)==len(set(region_ids)),"Duplicate question region IDs"
    for region in regions:
        x1,y1,x2,y2=region["bbox_xyxy"]
        assert 0<=x1<x2<=page["width"] and 0<=y1<y2<=page["height"],region
        assert region["page_id"]==page["page_id"]
    association_checks=0
    for item in data["formulas"]:
        assert item["formula_id"] not in ids,"Duplicate formula_id"
        ids.add(item["formula_id"]); questions.add(item["question_id"])
        crop_path=root/item["crop_path"]; assert crop_path.is_file(),f"Missing {crop_path}"
        with Image.open(crop_path) as crop: assert crop.width>0 and crop.height>0
        x1,y1,x2,y2=item["bbox_xyxy"]
        assert 0<=x1<x2<=page["width"] and 0<=y1<y2<=page["height"],item
        assert item["latex"].strip() and item["page_id"]==page["page_id"]
        assert item["source_kind"]=="synthetic_printed"
        cx=(x1+x2)/2; cy=(y1+y2)/2
        containing=[]
        for region in regions:
            rx1,ry1,rx2,ry2=region["bbox_xyxy"]
            if rx1<=cx<=rx2 and ry1<=cy<=ry2:
                containing.append(region)
        assert len(containing)==1,f"Formula must belong to exactly one question region: {item['formula_id']}"
        assert containing[0]["question_id"]==item["question_id"],f"Wrong question association: {item['formula_id']}"
        association_checks+=1
    result={"status":"passed","dataset_kind":data["dataset_kind"],
      "formula_count":len(ids),"question_count":len(questions),
      "question_region_count":len(regions),"formula_question_association_checks":association_checks,
      "page_dimensions":[page["width"],page["height"]],
      "integrity_checks":"passed","metric_self_tests":metric_tests(),
      "model_inference_performed":False,"handwriting_evaluated":False}
    out=Path(args.out); out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=="__main__": main()
