#!/usr/bin/env python3
"""Run the official PaddleOCR UVDoc model on synthetic camera-captured exam pages."""
import json
import time
from pathlib import Path
from difflib import SequenceMatcher

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from paddleocr import PaddleOCR, TextImageUnwarping

ROOT=Path("phase6")
DATA=ROOT/"testdata"
OUT=ROOT/"reports"/"uvdoc"
FONT="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
W,H=1000,1400
CW,CH=1500,1800
QUESTIONS=[
 "（1）解方程：2x+5=17。",
 "（2）计算：3/4+1/4。",
 "（3）若 y=2x-3，求 x=4 时的 y。",
 "（4）下列哪个数是偶数？ A.3 B.5 C.8 D.9",
]
KEYS=["解方程","计算","若","偶数"]

def make_flat(path):
 f=ImageFont.truetype(FONT,34); title=ImageFont.truetype(FONT,44)
 im=Image.new("RGB",(W,H),"white"); d=ImageDraw.Draw(im)
 d.rectangle((4,4,W-5,H-5),outline="black",width=8)
 d.text((70,55),"初中数学单元测试卷",font=title,fill="black")
 d.line((60,125,W-60,125),fill="black",width=3)
 y=190
 for q in QUESTIONS:
  d.text((70,y),q,font=f,fill="black"); y+=80
  d.text((110,y),"答：________________________________",font=f,fill="#333333"); y+=145
 im.save(path)

def make_perspective(source,path):
 src=cv2.imread(str(source))
 src_pts=np.array([[0,0],[W-1,0],[W-1,H-1],[0,H-1]],np.float32)
 dst_pts=np.array([[245,115],[1260,205],[1325,1660],[135,1575]],np.float32)
 m=cv2.getPerspectiveTransform(src_pts,dst_pts)
 canvas=np.full((CH,CW,3),92,np.uint8)
 warped=cv2.warpPerspective(src,m,(CW,CH))
 mask=cv2.warpPerspective(np.full((H,W),255,np.uint8),m,(CW,CH))
 canvas[mask>0]=warped[mask>0]
 # Mild camera illumination gradient; still deterministic and synthetic.
 shade=np.tile(np.linspace(0.82,1.0,CW,dtype=np.float32),(CH,1))[:,:,None]
 canvas=np.clip(canvas.astype(np.float32)*shade,0,255).astype(np.uint8)
 cv2.imwrite(str(path),canvas)

def as_dict(result):
 value=result
 if hasattr(value,"json"):
  value=value.json
  if callable(value): value=value()
 if isinstance(value,str):
  try: value=json.loads(value)
  except Exception: return {}
 if isinstance(value,dict) and isinstance(value.get("res"),dict): return value["res"]
 return value if isinstance(value,dict) else {}

def ocr_text(ocr,path):
 texts=[]
 for result in ocr.predict(input=str(path)):
  texts.extend(str(t) for t in (as_dict(result).get("rec_texts",[]) or []))
 return "".join(texts),texts

def cer(reference,hypothesis):
 if not reference: return 0.0
 previous=list(range(len(hypothesis)+1))
 for i,a in enumerate(reference,1):
  current=[i]
  for j,b in enumerate(hypothesis,1):
   current.append(min(current[-1]+1,previous[j]+1,previous[j-1]+(a!=b)))
  previous=current
 return previous[-1]/len(reference)

def main():
 DATA.mkdir(parents=True,exist_ok=True); OUT.mkdir(parents=True,exist_ok=True)
 flat=DATA/"uvdoc_flat_reference.png"
 photo=DATA/"uvdoc_perspective_photo.png"
 make_flat(flat); make_perspective(flat,photo)
 expected="".join(QUESTIONS)
 init_started=time.perf_counter()
 model=TextImageUnwarping(model_name="UVDoc",device="cpu")
 init_seconds=time.perf_counter()-init_started
 infer_started=time.perf_counter()
 outputs=list(model.predict(input=str(photo),batch_size=1))
 inference_seconds=time.perf_counter()-infer_started
 if not outputs: raise RuntimeError("UVDoc returned no inference result")
 save_started=time.perf_counter()
 for result in outputs:
  result.save_to_img(save_path=str(OUT))
 save_seconds=time.perf_counter()-save_started
 images=sorted([p for p in OUT.rglob("*") if p.suffix.lower() in {".png",".jpg",".jpeg",".webp"}])
 if not images: raise RuntimeError("UVDoc did not save a rectified image")
 rectified=images[0]
 elapsed=init_seconds+inference_seconds+save_seconds
 ocr=PaddleOCR(lang="ch",device="cpu")
 raw_text,raw_lines=ocr_text(ocr,photo)
 fixed_text,fixed_lines=ocr_text(ocr,rectified)
 raw_key_count=sum(key in raw_text for key in KEYS)
 fixed_key_count=sum(key in fixed_text for key in KEYS)
 image=cv2.imread(str(rectified))
 if image is None: raise RuntimeError("Cannot reopen UVDoc output image")
 report={
  "status":"completed","synthetic_only":True,
  "upstream":{"project":"PaddlePaddle/PaddleOCR","model":"UVDoc","package_version":"3.8.0","weights_license":"Apache-2.0","device":"CPU"},
  "input":{"path":str(photo),"width":CW,"height":CH},
  "output":{"path":str(rectified),"width":int(image.shape[1]),"height":int(image.shape[0])},
  "performance":{"model_initialization_seconds":round(init_seconds,3),
   "model_inference_seconds":round(inference_seconds,3),
   "image_save_seconds":round(save_seconds,3),
   "total_model_and_output_seconds":round(elapsed,3)},
  "downstream_ocr":{
   "reference_character_count":len(expected),
   "distorted_character_error_rate":round(cer(expected,raw_text),4),
   "rectified_character_error_rate":round(cer(expected,fixed_text),4),
   "distorted_key_phrase_recall":round(raw_key_count/len(KEYS),4),
   "rectified_key_phrase_recall":round(fixed_key_count/len(KEYS),4),
   "distorted_recognized_text":raw_lines,
   "rectified_recognized_text":fixed_lines,
  },
  "limitations":[
   "One controlled synthetic perspective-and-illumination case; no real student paper or handwriting.",
   "This evaluates UVDoc as a dewarping/rectification model, not a complete camera scanning app.",
   "The OCR comparison is a small synthetic downstream signal, not a production CER benchmark.",
   "DocRes is not run in this workflow because its official README-linked checkpoint has no separately verified weight-license statement and its published requirements pin CUDA-era PyTorch 1.11."
  ]
 }
 report["inference_pass"]=bool(images) and image.shape[0]>0 and image.shape[1]>0
 (ROOT/"reports"/"phase6-uvdoc-results.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
 print(json.dumps(report,ensure_ascii=False,indent=2))
 if not report["inference_pass"]: raise SystemExit("UVDoc inference acceptance failed")

if __name__=="__main__": main()
