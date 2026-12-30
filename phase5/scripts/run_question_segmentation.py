#!/usr/bin/env python3
"""Real OCR + visual layout inference followed by question-number grouping."""
import argparse, json, re, time
from pathlib import Path
from paddleocr import PaddleOCR, LayoutDetection

QSTART=re.compile(r"^\s*[（(]?\s*(\d{1,3})\s*[）).、．]")
def as_dict(value):
    if hasattr(value,"json"):
        value=value.json
        if callable(value): value=value()
    if isinstance(value,str):
        try: value=json.loads(value)
        except Exception: return {}
    if isinstance(value,dict) and isinstance(value.get("res"),dict): return value["res"]
    return value if isinstance(value,dict) else {}
def extract_ocr(result):
    d=as_dict(result)
    texts=d.get("rec_texts",[]) or []
    boxes=d.get("rec_boxes",[]) or d.get("dt_polys",[])
    rows=[]
    for txt,box in zip(texts,boxes):
        try:
            pts=[[float(p[0]),float(p[1])] for p in box] if len(box)>0 and isinstance(box[0],(list,tuple)) else None
            if pts: bb=[min(p[0] for p in pts),min(p[1] for p in pts),max(p[0] for p in pts),max(p[1] for p in pts)]
            else:
                v=[float(x) for x in box]; bb=v[:4]
            rows.append({"text":str(txt),"bbox":bb})
        except Exception: pass
    return rows
def extract_layout(result):
    d=as_dict(result); out=[]
    for b in d.get("boxes",[]) or []:
        if isinstance(b,dict) and len(b.get("coordinate",[]))>=4:
            out.append({"label":b.get("label","unknown"),"score":float(b.get("score",0)),"bbox":b["coordinate"][:4]})
    return out
def iou(a,b):
    x1,y1=max(a[0],b[0]),max(a[1],b[1]); x2,y2=min(a[2],b[2]),min(a[3],b[3])
    inter=max(0,x2-x1)*max(0,y2-y1)
    aa=max(0,a[2]-a[0])*max(0,a[3]-a[1]); ab=max(0,b[2]-b[0])*max(0,b[3]-b[1])
    return inter/max(aa+ab-inter,1)
def main():
    p=argparse.ArgumentParser(); p.add_argument("--manifest",default="phase5/testdata/manifest.json"); p.add_argument("--out",default="phase5/reports/question-segmentation.json"); a=p.parse_args()
    mp=Path(a.manifest); manifest=json.loads(mp.read_text(encoding="utf-8"))
    ocr=PaddleOCR(lang="ch"); layout=LayoutDetection(model_name="PP-DocLayoutV3")
    report={"status":"running","model":{"ocr":"PaddleOCR 3.8.0 lang=ch","layout":"PP-DocLayoutV3","device":"CPU"},"synthetic_only":True,"pages":[]}
    started=time.perf_counter()
    for page in manifest["pages"]:
        path=mp.parent/page["image"]; ocr_lines=[]; layout_boxes=[]
        for r in ocr.predict(input=str(path)): ocr_lines.extend(extract_ocr(r))
        for r in layout.predict(str(path),batch_size=1,layout_nms=True): layout_boxes.extend(extract_layout(r))
        if page["layout"]=="double":
            ocr_lines.sort(key=lambda r:(0 if (r["bbox"][0]+r["bbox"][2])/2 < page["width"]/2 else 1,r["bbox"][1],r["bbox"][0]))
        else:
            ocr_lines.sort(key=lambda r:(r["bbox"][1],r["bbox"][0]))
        groups=[]; active=None
        for line in ocr_lines:
            m=QSTART.match(line["text"])
            if m:
                active={"number":int(m.group(1)),"lines":[line]}; groups.append(active)
            elif active is not None: active["lines"].append(line)
        predicted=[]
        for g in groups:
            bs=[x["bbox"] for x in g["lines"]]
            predicted.append({"number":g["number"],"bbox":[min(b[0] for b in bs),min(b[1] for b in bs),max(b[2] for b in bs),max(b[3] for b in bs)],"line_count":len(bs)})
        matches=[]; used=set()
        for truth in page["questions"]:
            options=[(iou(truth["bbox"],pred["bbox"]),idx,pred) for idx,pred in enumerate(predicted) if idx not in used]
            if options:
                score,idx,pred=max(options,key=lambda x:x[0]); used.add(idx)
                matches.append({"question_id":truth["question_id"],"iou":round(score,4),"predicted_number":pred["number"],"line_count":pred["line_count"]})
            else: matches.append({"question_id":truth["question_id"],"iou":0.0,"predicted_number":None,"line_count":0})
        report["pages"].append({"page_id":page["page_id"],"layout":page["layout"],"gt_question_count":len(page["questions"]),"ocr_line_count":len(ocr_lines),"layout_element_count":len(layout_boxes),"predicted_question_count":len(predicted),"matches":matches,"layout_labels":sorted(set(x["label"] for x in layout_boxes))})
        print(f'{page["page_id"]}: OCR={len(ocr_lines)} lines, layout={len(layout_boxes)} elements, question starts={len(predicted)}/{len(page["questions"])}')
    allm=[m for pg in report["pages"] for m in pg["matches"]]
    report.update({"status":"completed","page_count":len(report["pages"]),"ground_truth_question_count":len(allm),"question_marker_recall":round(sum(m["predicted_number"] is not None for m in allm)/max(len(allm),1),4),"mean_question_crop_iou":round(sum(m["iou"] for m in allm)/max(len(allm),1),4),"iou_at_0_5_rate":round(sum(m["iou"]>=0.5 for m in allm)/max(len(allm),1),4),"elapsed_seconds":round(time.perf_counter()-started,2),"limitations":["Synthetic printed pages only; no handwriting.","Question grouping uses OCR question numbering and reading-order heuristics; layout model detects generic document elements, not logical question IDs.","Synthetic generator labels are not independent real-world annotations.","Cross-page question stitching is not tested."]})
    out=Path(a.out); out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k!="pages"},ensure_ascii=False,indent=2))
if __name__=="__main__": main()
