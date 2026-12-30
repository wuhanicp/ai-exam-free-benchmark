#!/usr/bin/env python3
"""Compare upstream PP-DocLayoutV3/V4 and OCR-based question starts on synthetic exams."""
import json,re,time
from pathlib import Path
from paddleocr import PaddleOCR,LayoutDetection

# Generator uses ASCII (n) for parent questions and full-width （n） for subquestions.
PARENT_START=re.compile(r"^\s*(?:\(\s*)?(\d{1,3})\s*\)")

def as_dict(value):
 if hasattr(value,"json"):
  value=value.json
  if callable(value): value=value()
 if isinstance(value,str):
  try:value=json.loads(value)
  except Exception:return {}
 if isinstance(value,dict) and isinstance(value.get("res"),dict):return value["res"]
 return value if isinstance(value,dict) else {}

def extract_ocr(result):
 data=as_dict(result); texts=data.get("rec_texts",[]) or []
 boxes=data.get("rec_boxes",[]) or data.get("dt_polys",[])
 rows=[]
 for text,box in zip(texts,boxes):
  try:
   if len(box)>0 and isinstance(box[0],(list,tuple)):
    pts=[[float(p[0]),float(p[1])] for p in box]
    bbox=[min(p[0] for p in pts),min(p[1] for p in pts),max(p[0] for p in pts),max(p[1] for p in pts)]
   else:bbox=[float(v) for v in box[:4]]
   rows.append({"text":str(text),"bbox":bbox})
  except Exception:continue
 return rows

def extract_layout(result):
 data=as_dict(result); rows=[]
 for box in data.get("boxes",[]) or []:
  if isinstance(box,dict) and len(box.get("coordinate",[]))>=4:
   rows.append({"label":box.get("label","unknown"),"score":float(box.get("score",0)),"bbox":[float(x) for x in box["coordinate"][:4]]})
 return rows

def infer_columns(lines,width):
 # Infer a gutter from OCR line geometry. Ground-truth layout labels are not used as model input.
 centers=[]
 for line in lines:
  x1,_,x2,_=line["bbox"]
  if x2-x1 < width*0.72 and line["bbox"][1] > 150:
   centers.append((x1+x2)/2)
 centers.sort()
 if len(centers)<6:return [(0,width)]
 gaps=[(centers[i+1]-centers[i],i) for i in range(len(centers)-1)]
 gap,index=max(gaps,default=(0,0))
 if gap < width*0.18:return [(0,width)]
 split=(centers[index]+centers[index+1])/2
 return [(0,split),(split,width)]

def build_groups(lines,width,height,expected):
 columns=infer_columns(lines,width); preds=[]; candidates=[]
 for col,(left,right) in enumerate(columns):
  selected=[l for l in lines if left <= (l["bbox"][0]+l["bbox"][2])/2 <= right and l["bbox"][1]>70]
  selected.sort(key=lambda l:(l["bbox"][1],l["bbox"][0]))
  active=None
  for line in selected:
   match=PARENT_START.match(line["text"])
   number=int(match.group(1)) if match else None
   if number is not None:candidates.append(number)
   if number is not None and expected <= number <= expected+5:
    active={"number":number,"lines":[line],"column":col,"bounds":[left,right]}
    preds.append(active);expected=number+1
   elif active is not None:active["lines"].append(line)
 for item in preds:
  boxes=[x["bbox"] for x in item["lines"]]
  item["bbox"]=[max(0,item["bounds"][0]),max(0,min(b[1] for b in boxes)-8),min(width,item["bounds"][1]),min(height,max(b[3] for b in boxes)+24)]
  item["line_count"]=len(boxes)
 return preds,expected,candidates,columns

def iou(a,b):
 x1=max(a[0],b[0]);y1=max(a[1],b[1]);x2=min(a[2],b[2]);y2=min(a[3],b[3])
 inter=max(0,x2-x1)*max(0,y2-y1)
 aa=max(0,a[2]-a[0])*max(0,a[3]-a[1]);bb=max(0,b[2]-b[0])*max(0,b[3]-b[1])
 return inter/max(aa+bb-inter,1)

def layout_summary(boxes,truths):
 labels={}
 for b in boxes:labels[b["label"]]=labels.get(b["label"],0)+1
 # Region coverage is descriptive only; generic layout boxes are not question IDs.
 covered=0
 for q in truths:
  cx=(q["bbox"][0]+q["bbox"][2])/2;cy=(q["bbox"][1]+q["bbox"][3])/2
  if any(b["bbox"][0]<=cx<=b["bbox"][2] and b["bbox"][1]<=cy<=b["bbox"][3] for b in boxes):covered+=1
 return {"element_count":len(boxes),"label_counts":labels,"question_center_coverage":round(covered/max(len(truths),1),4)}

def main():
 root=Path("phase5");manifest_path=root/"testdata"/"manifest.json"
 manifest=json.loads(manifest_path.read_text(encoding="utf-8"))
 ocr=PaddleOCR(lang="ch",device="cpu")
 models={
  "PP-DocLayoutV3":LayoutDetection(model_name="PP-DocLayoutV3",device="cpu",cpu_threads=2),
  "PP-DocLayoutV4":LayoutDetection(model_name="PP-DocLayoutV4",device="cpu",cpu_threads=2),
 }
 report={"status":"running","synthetic_only":True,"upstream":"PaddlePaddle/PaddleOCR 3.8.0","models":{},"pages":[]}
 for name in models:report["models"][name]={"device":"CPU","pages":0,"elapsed_seconds":0.0}
 expected=1;tp=0;pred_total=0;truth_total=0;crop_ious=[];candidate_total=0
 for page in manifest["pages"]:
  image=str(manifest_path.parent/page["image"]);ocr_lines=[]
  for res in ocr.predict(input=image):ocr_lines.extend(extract_ocr(res))
  layout_results={}
  for name,model in models.items():
   t=time.perf_counter();boxes=[]
   for res in model.predict(image,batch_size=1,layout_nms=True):boxes.extend(extract_layout(res))
   elapsed=time.perf_counter()-t
   report["models"][name]["pages"]+=1
   report["models"][name]["elapsed_seconds"]+=elapsed
   layout_results[name]=layout_summary(boxes,page["questions"])
  preds,expected,candidates,columns=build_groups(ocr_lines,page["width"],page["height"],expected)
  candidate_total+=len(candidates);pred_total+=len(preds);truth_total+=len(page["questions"])
  bynum={p["number"]:p for p in preds};matches=[]
  for q in page["questions"]:
   p=bynum.get(q["number"])
   score=iou(q["bbox"],p["bbox"]) if p else 0.0
   if p:tp+=1
   crop_ious.append(score)
   matches.append({"question_id":q["question_id"],"number":q["number"],"matched":bool(p),"crop_iou":round(score,4),"predicted_bbox":[round(x,1) for x in p["bbox"]] if p else None})
  report["pages"].append({
   "page_id":page["page_id"],"gt_layout":page["layout"],"inferred_column_count":len(columns),
   "ocr_line_count":len(ocr_lines),"ocr_lines": [{"text":x["text"],"bbox":[round(v,1) for v in x["bbox"]]} for x in ocr_lines],
   "parent_marker_candidates":candidates,"accepted_parent_markers":[p["number"] for p in preds],
   "layout_comparison":layout_results,"question_matches":matches
  })
  print(f'{page["page_id"]}: OCR lines={len(ocr_lines)} columns={len(columns)} markers={len(candidates)} accepted={len(preds)}/{len(page["questions"])} V3={layout_results["PP-DocLayoutV3"]["element_count"]} V4={layout_results["PP-DocLayoutV4"]["element_count"]}')
 precision=tp/max(pred_total,1);recall=tp/max(truth_total,1);f1=2*precision*recall/max(precision+recall,1e-9)
 for item in report["models"].values():item["elapsed_seconds"]=round(item["elapsed_seconds"],3)
 report.update({
  "status":"completed","page_count":len(report["pages"]),"ground_truth_question_count":truth_total,
  "candidate_marker_count":candidate_total,"accepted_prediction_count":pred_total,
  "question_marker_precision":round(precision,4),"question_marker_recall":round(recall,4),"question_marker_f1":round(f1,4),
  "mean_question_crop_iou":round(sum(crop_ious)/max(len(crop_ious),1),4),
  "iou_at_0_5_rate":round(sum(x>=0.5 for x in crop_ious)/max(len(crop_ious),1),4),
  "limitations":[
   "All pages and answers are synthetic printed fixtures; no handwriting or real exam scans.",
   "PP-DocLayoutV3/V4 detect generic document elements, not logical question IDs.",
   "Question starts are detected by OCR text and a controlled ASCII parent-marker convention; real papers require hierarchy-aware numbering and section-reset handling.",
   "Column inference is derived from OCR geometry; this is a benchmark heuristic, not a trained question segmentation model.",
   "Question crops are provisional; no cross-page stitching or answer-region recognition is evaluated."
  ]
 })
 out=root/"reports"/"ppdoclayoutv4-comparison.json";out.parent.mkdir(parents=True,exist_ok=True)
 out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
 print(json.dumps({k:v for k,v in report.items() if k!="pages"},ensure_ascii=False,indent=2))

if __name__=="__main__":main()
