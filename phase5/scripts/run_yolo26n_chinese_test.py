#!/usr/bin/env python3
"""Evaluate a public question-specific YOLO checkpoint on the same Chinese exam test sample.
Images and model weights stay in the ephemeral GitHub runner; only metrics are uploaded."""
import io, json, time
from pathlib import Path
import pandas as pd
from PIL import Image
from ultralytics import YOLO

DATA_URL = "https://huggingface.co/datasets/ccace/chinese-exam-question-regions/resolve/main/test-00000-of-00001.parquet"
WEIGHT_URL = "https://huggingface.co/samil24/yolo26n-question-segmentation/resolve/main/best.pt"
OUT = Path("phase5/reports/yolo26n-question-model-test.json")

def iou(a,b):
    x1,y1=max(a[0],b[0]),max(a[1],b[1]); x2,y2=min(a[2],b[2]),min(a[3],b[3])
    inter=max(0,x2-x1)*max(0,y2-y1)
    aa=max(0,a[2]-a[0])*max(0,a[3]-a[1]); ab=max(0,b[2]-b[0])*max(0,b[3]-b[1])
    return inter/max(aa+ab-inter,1e-9)

def image_bytes(v):
    if isinstance(v,dict): return v.get("bytes") or b""
    return v if isinstance(v,(bytes,bytearray)) else b""

def main():
    import requests
    start=time.perf_counter()
    for url,path in [(DATA_URL,"/tmp/ceqr-test.parquet"),(WEIGHT_URL,"/tmp/yolo26n-question-best.pt")]:
        resp=requests.get(url,timeout=240); resp.raise_for_status(); Path(path).write_bytes(resp.content)
    df=pd.read_parquet("/tmp/ceqr-test.parquet")
    indices=sorted(set(round(i*(len(df)-1)/11) for i in range(12)))
    model=YOLO("/tmp/yolo26n-question-best.pt")
    pages=[]; total_gt=total_pred=tp_total=0; matched_ious=[]; infer_seconds=0.0
    for n,idx in enumerate(indices):
        row=df.iloc[idx]
        raw=image_bytes(row["image"])
        if not raw: raise RuntimeError(f"Missing image bytes at test row {idx}")
        img=Image.open(io.BytesIO(raw)).convert("RGB")
        p=Path(f"/tmp/yolo-question-{n}.jpg"); img.save(p,quality=94)
        t=time.perf_counter()
        result=model.predict(source=str(p),imgsz=1280,conf=0.25,device="cpu",verbose=False)[0]
        infer_seconds += time.perf_counter()-t
        pred=result.boxes.xyxy.cpu().tolist() if result.boxes is not None else []
        gt=[[float(x) for x in b] for b in row["bboxes"]]
        pairs=sorted(((iou(a,b),gi,pi) for gi,a in enumerate(gt) for pi,b in enumerate(pred)),reverse=True)
        usedg=set(); usedp=set(); page_ious=[]
        for score,gi,pi in pairs:
            if score<.5: break
            if gi not in usedg and pi not in usedp:
                usedg.add(gi); usedp.add(pi); page_ious.append(score)
        tp=len(page_ious); total_gt+=len(gt); total_pred+=len(pred); tp_total+=tp; matched_ious.extend(page_ious)
        pages.append({"page_id":str(row["page_id"]),"subject":str(row["subject"]),"gt":len(gt),"pred":len(pred),"tp_iou50":tp,"mean_matched_iou":round(sum(page_ious)/len(page_ious),4) if page_ious else 0})
        print(f'{row["page_id"]}: {row["subject"]}, GT={len(gt)}, YOLO={len(pred)}, TP@.5={tp}')
    precision=tp_total/max(total_pred,1); recall=tp_total/max(total_gt,1)
    report={"dataset":"ccace/chinese-exam-question-regions","split":"test","sample_pages":len(pages),"test_split_pages":len(df),"model":"samil24/yolo26n-question-segmentation","checkpoint_license":"CC-BY-4.0 (as declared by model publisher)","device":"CPU","imgsz":1280,"confidence":0.25,"ground_truth_boxes":total_gt,"predicted_boxes":total_pred,"tp_iou50":tp_total,"precision_iou50":round(precision,4),"recall_iou50":round(recall,4),"f1_iou50":round(2*precision*recall/max(precision+recall,1e-9),4),"mean_matched_iou":round(sum(matched_ious)/len(matched_ious),4) if matched_ious else 0,"inference_seconds_total":round(infer_seconds,2),"elapsed_seconds_including_download":round(time.perf_counter()-start,2),"pages":pages,"limitations":["12-page deterministic smoke sample only; not the full 136-page test split.","Checkpoint training sources listed by publisher are public Roboflow projects and appear largely non-Chinese/Turkish-oriented; cross-domain performance must be verified.","Metrics are box detection at IoU 0.5, not question hierarchy, subquestion grouping, or cross-page stitching.","Publisher-reported metrics are not independently verified here.","Images and weights remain on ephemeral runner; only aggregate metrics are uploaded."]}
    OUT.parent.mkdir(parents=True,exist_ok=True); OUT.write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print(json.dumps({k:v for k,v in report.items() if k!="pages"},ensure_ascii=False,indent=2))
if __name__=="__main__": main()
