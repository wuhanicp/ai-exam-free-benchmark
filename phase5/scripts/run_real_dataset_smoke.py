#!/usr/bin/env python3
"""Temporary, CPU-only smoke evaluation on a small sample of the public HF test split.
Images are read in the runner's ephemeral workspace and are never uploaded as artifacts."""
import io, json, time
from pathlib import Path
import pandas as pd
from PIL import Image
from paddleocr import LayoutDetection

URL = "https://huggingface.co/datasets/ccace/chinese-exam-question-regions/resolve/main/test-00000-of-00001.parquet"
OUT = Path("phase5/reports/real-dataset-smoke.json")

def iou(a,b):
    x1,y1=max(a[0],b[0]),max(a[1],b[1]); x2,y2=min(a[2],b[2]),min(a[3],b[3])
    inter=max(0,x2-x1)*max(0,y2-y1)
    aa=max(0,a[2]-a[0])*max(0,a[3]-a[1]); ab=max(0,b[2]-b[0])*max(0,b[3]-b[1])
    return inter/max(aa+ab-inter,1)

def unpack(v):
    if isinstance(v, dict): return v.get("bytes") or b""
    return v if isinstance(v,(bytes,bytearray)) else b""

def main():
    import requests
    t=time.perf_counter()
    r=requests.get(URL, timeout=180); r.raise_for_status()
    Path("/tmp/ceqr-test.parquet").write_bytes(r.content)
    df=pd.read_parquet("/tmp/ceqr-test.parquet")
    # Deterministic 12-page smoke sample, spread across the test split.
    idx=sorted(set(round(i*(len(df)-1)/11) for i in range(12)))
    model=LayoutDetection(model_name="PP-DocLayoutV4")
    rows=[]; total_gt=total_pred=matched=0; ious=[]
    for n,i in enumerate(idx):
        row=df.iloc[i]
        image_bytes=unpack(row["image"])
        if not image_bytes: raise RuntimeError(f"missing image bytes at row {i}")
        image=Image.open(io.BytesIO(image_bytes)).convert("RGB")
        img_path=Path(f"/tmp/ceqr-{n}.jpg"); image.save(img_path, quality=92)
        gt=[[float(x) for x in b] for b in row["bboxes"]]
        pred=[]
        for res in model.predict(str(img_path), batch_size=1, layout_nms=True):
            obj=res.json
            if callable(obj): obj=obj()
            if isinstance(obj,str): obj=json.loads(obj)
            if isinstance(obj,dict): obj=obj.get("res",obj)
            for box in obj.get("boxes",[]) or []:
                c=box.get("coordinate",[])
                if len(c)>=4: pred.append([float(x) for x in c[:4]])
        # Greedy one-to-one matching at IoU 0.5.
        pairs=sorted(((iou(a,b),gi,pi) for gi,a in enumerate(gt) for pi,b in enumerate(pred)), reverse=True)
        usedg=set(); usedp=set(); tp=0; page_ious=[]
        for score,gi,pi in pairs:
            if score < .5: break
            if gi not in usedg and pi not in usedp:
                usedg.add(gi); usedp.add(pi); tp+=1; page_ious.append(score)
        total_gt+=len(gt); total_pred+=len(pred); matched+=tp; ious.extend(page_ious)
        rows.append({"page_id":str(row["page_id"]),"subject":str(row["subject"]),"gt_questions":len(gt),"layout_predictions":len(pred),"matched_iou50":tp,"mean_matched_iou":round(sum(page_ious)/len(page_ious),4) if page_ious else 0})
        print(f'{row["page_id"]}: {row["subject"]}, GT={len(gt)}, layout={len(pred)}, TP@.5={tp}')
    precision=matched/max(total_pred,1); recall=matched/max(total_gt,1)
    report={"dataset":"ccace/chinese-exam-question-regions","split":"test","sample_pages":len(rows),"test_split_pages":len(df),"inference_model":"PP-DocLayoutV4","device":"CPU","ground_truth_boxes":total_gt,"generic_layout_predictions":total_pred,"tp_iou50":matched,"precision_iou50":round(precision,4),"recall_iou50":round(recall,4),"f1_iou50":round(2*precision*recall/max(precision+recall,1e-9),4),"mean_matched_iou":round(sum(ious)/len(ious),4) if ious else 0,"elapsed_seconds":round(time.perf_counter()-t,2),"pages":rows,"important_limit":"This is a 12-page smoke sample. PP-DocLayoutV4 is a generic layout detector, not a question-specific detector; results are a baseline only, not final question segmentation acceptance. Images exist only in the ephemeral runner and are not uploaded."}
    OUT.parent.mkdir(parents=True,exist_ok=True); OUT.write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print(json.dumps({k:v for k,v in report.items() if k!="pages"},ensure_ascii=False,indent=2))
if __name__=="__main__": main()
