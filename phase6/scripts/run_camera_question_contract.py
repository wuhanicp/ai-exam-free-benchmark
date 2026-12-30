#!/usr/bin/env python3
"""Synthetic camera perspective correction and structured question contract test."""
import json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT=Path("phase6")
DATA=ROOT/"testdata"
REPORT=ROOT/"reports"
W,H=1000,1400
CW,CH=1500,1800
FONT="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
QUESTIONS=[
 {"question_id":"Q001","content":"（1）解方程：2x+5=17。","answer":"x=6","solution":"移项得 2x=12，两边同时除以2。","step_solution_list":["2x+5=17","2x=17-5","2x=12","x=6"],"options":[]},
 {"question_id":"Q002","content":"（2）计算：3/4+1/4。","answer":"1","solution":"同分母分数相加，分母不变，分子相加。","step_solution_list":["3/4+1/4=4/4","4/4=1"],"options":[]},
 {"question_id":"Q003","content":"（3）若 y=2x-3，求 x=4 时的 y。","answer":"5","solution":"将 x=4 代入表达式。","step_solution_list":["y=2×4-3","y=8-3","y=5"],"options":[]},
 {"question_id":"Q004","content":"（4）下列哪个数是偶数？ A.3 B.5 C.8 D.9","answer":"C","solution":"8 能被 2 整除。","step_solution_list":["检查各选项","8÷2=4"],"options":["A.3","B.5","C.8","D.9"]},
]

def ordered(points):
 p=np.asarray(points,dtype=np.float32); sums=p.sum(axis=1); diffs=np.diff(p,axis=1).reshape(-1)
 return np.array([p[np.argmin(sums)],p[np.argmin(diffs)],p[np.argmax(sums)],p[np.argmax(diffs)]],dtype=np.float32)

def make_page(path):
 f=ImageFont.truetype(FONT,34); t=ImageFont.truetype(FONT,44)
 im=Image.new("RGB",(W,H),"white"); d=ImageDraw.Draw(im)
 d.rectangle((4,4,W-5,H-5),outline="black",width=8)
 d.text((70,55),"初中数学单元测试卷",font=t,fill="black"); d.line((60,125,W-60,125),fill="black",width=3)
 y=190
 for q in QUESTIONS:
  d.text((70,y),q["content"],font=f,fill="black"); y+=80
  d.text((110,y),"答：________________________________",font=f,fill="#333333"); y+=145
 im.save(path)

def make_photo(source_path,photo_path):
 src=cv2.imread(str(source_path))
 srcp=np.array([[0,0],[W-1,0],[W-1,H-1],[0,H-1]],np.float32)
 dst=np.array([[245,115],[1260,205],[1325,1660],[135,1575]],np.float32)
 matrix=cv2.getPerspectiveTransform(srcp,dst)
 canvas=np.full((CH,CW,3),92,np.uint8)
 warped=cv2.warpPerspective(src,matrix,(CW,CH))
 mask=cv2.warpPerspective(np.full((H,W),255,np.uint8),matrix,(CW,CH))
 canvas[mask>0]=warped[mask>0]; cv2.imwrite(str(photo_path),canvas)
 return dst

def rectify(photo_path,out_path):
 im=cv2.imread(str(photo_path)); gray=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
 _,th=cv2.threshold(gray,180,255,cv2.THRESH_BINARY)
 contours,_=cv2.findContours(th,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
 if not contours: raise RuntimeError("No page contour detected")
 contour=max(contours,key=cv2.contourArea); peri=cv2.arcLength(contour,True)
 poly=cv2.approxPolyDP(contour,0.02*peri,True)
 if len(poly)!=4: raise RuntimeError(f"Expected four page corners, got {len(poly)}")
 corners=ordered(poly.reshape(4,2))
 target=np.array([[0,0],[W-1,0],[W-1,H-1],[0,H-1]],np.float32)
 matrix=cv2.getPerspectiveTransform(corners,target)
 out=cv2.warpPerspective(im,matrix,(W,H)); cv2.imwrite(str(out_path),out)
 return corners,out

def validate_schema():
 errors=[]
 types={"question_id":str,"content":str,"answer":str,"solution":str,"step_solution_list":list,"options":list}
 for i,q in enumerate(QUESTIONS):
  for key,typ in types.items():
   if key not in q or not isinstance(q[key],typ): errors.append(f"question[{i}] invalid {key}")
  if not q.get("content","").strip() or not q.get("answer","").strip(): errors.append(f"question[{i}] empty content/answer")
  if q.get("content")==q.get("answer"): errors.append(f"question[{i}] content equals answer")
  if not q.get("step_solution_list"): errors.append(f"question[{i}] missing steps")
 return errors

def main():
 DATA.mkdir(parents=True,exist_ok=True); REPORT.mkdir(parents=True,exist_ok=True)
 source=DATA/"synthetic_flat_exam.png"; photo=DATA/"synthetic_perspective_photo.png"; out=REPORT/"rectified_exam.png"
 make_page(source); expected=make_photo(source,photo); detected,rectified=rectify(photo,out)
 errors=np.linalg.norm(ordered(expected)-ordered(detected),axis=1)
 original=cv2.imread(str(source),cv2.IMREAD_GRAYSCALE); corrected=cv2.cvtColor(rectified,cv2.COLOR_BGR2GRAY)
 ink0=float(np.mean(original<150)); ink1=float(np.mean(corrected<150)); delta=abs(ink0-ink1)/max(ink0,1e-6)
 schema_errors=validate_schema()
 report={
  "status":"completed","synthetic_only":True,
  "geometry":{"detected_corner_count":len(detected),"mean_corner_error_px":round(float(np.mean(errors)),3),"max_corner_error_px":round(float(np.max(errors)),3),"rectified_width":int(rectified.shape[1]),"rectified_height":int(rectified.shape[0]),"pass":len(detected)==4 and float(np.max(errors))<=18},
  "content_preservation":{"source_ink_ratio":round(ink0,5),"rectified_ink_ratio":round(ink1,5),"relative_ink_ratio_delta":round(delta,5),"pass":delta<=0.20},
  "question_object_contract":{"question_count":len(QUESTIONS),"valid_question_count":len(QUESTIONS) if not schema_errors else 0,"errors":schema_errors,"fields":["question_id","content","answer","solution","step_solution_list","options"],"pass":not schema_errors},
  "limitations":["Controlled synthetic camera perspective only; no glare, shadows, blur, folds or clutter.","Question objects are synthetic fixtures; schema validation is not extraction accuracy.","No OCR accuracy, handwriting recognition or grading accuracy is measured.","No Xiaoyuan app, account, private API or proprietary code is accessed."]
 }
 report["overall_pass"]=report["geometry"]["pass"] and report["content_preservation"]["pass"] and report["question_object_contract"]["pass"]
 (REPORT/"phase6-results.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
 print(json.dumps(report,ensure_ascii=False,indent=2))
 if not report["overall_pass"]: raise SystemExit("Phase 6 acceptance checks failed")

if __name__=="__main__": main()
