#!/usr/bin/env python3
"""Generate synthetic Chinese exam pages with question-level ground truth."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
OUT=Path("phase5/testdata"); W,H=1600,2600
FONT_PATH="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
def main():
 OUT.mkdir(parents=True,exist_ok=True)
 font=ImageFont.truetype(FONT_PATH,34); title=ImageFont.truetype(FONT_PATH,46); small=ImageFont.truetype(FONT_PATH,28)
 manifest={"dataset_kind":"synthetic_chinese_exam_pages","synthetic_only":True,"pages":[]}
 specs=[("single",5,"mixed"),("double",6,"choice"),("single",4,"long"),("double",6,"mixed"),("single",5,"subquestions"),("double",6,"mixed"),("single",4,"crosspage"),("double",6,"choice"),("single",5,"mixed"),("double",6,"subquestions"),("single",4,"geometry"),("double",6,"mixed")]
 prompts=["解方程：2x+5=17。","计算：3/4+2/5，并写出计算过程。","已知函数 y=2x-3，求当 x=4 时 y 的值。","某班有 40 名学生，数学测试平均分为 82 分。","如图，已知 AB∥CD，求角度 x 的大小。","将多项式 x²-5x+6 因式分解。"]
 for pi,(layout,count,kind) in enumerate(specs,1):
  im=Image.new("RGB",(W,H),"white"); d=ImageDraw.Draw(im)
  d.text((90,55),f"初中数学综合练习卷  第{pi}页",font=title,fill="black"); d.line((80,130,W-80,130),fill="black",width=3)
  cols=1 if layout=="single" else 2; cw=(W-220)//cols; boxes=[]
  rows=(count+cols-1)//cols; row_h=(H-260)//rows
  for qi in range(count):
   col=qi%cols; row=qi//cols; x=90+col*(cw+40); y=180+row*row_h; top=y
   qnum=(pi-1)*6+qi+1
   d.text((x,y),f"({qnum})",font=font,fill="black"); y+=55
   d.text((x+85,y),prompts[(qnum-1)%len(prompts)],font=font,fill="black"); y+=65
   if kind in ("choice","mixed") and qi%2==0:
    d.text((x+85,y),"A. 3      B. 4      C. 5      D. 6",font=small,fill="black"); y+=55
   elif kind in ("subquestions","long","geometry") or qi%3==0:
    d.text((x+85,y),"（1）写出依据；（2）说明推理过程。",font=small,fill="black"); y+=60
    d.line((x+85,y+30,x+cw-30,y+30),fill="#777",width=2); y+=85
   else:
    d.text((x+85,y),"答：____________________________",font=small,fill="black"); y+=55
   boxes.append({"question_id":f"P{pi:02d}Q{qi+1:02d}","bbox":[x-8,top,min(x+cw-15,W-40),y+20],"column":col})
  name=f"page_{pi:02d}.png"; im.save(OUT/name)
  manifest["pages"].append({"page_id":f"P{pi:02d}","image":name,"width":W,"height":H,"layout":layout,"questions":boxes})
 (OUT/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
 print(f"Generated {len(specs)} pages and {sum(len(p['questions']) for p in manifest['pages'])} question regions.")
if __name__=="__main__": main()
