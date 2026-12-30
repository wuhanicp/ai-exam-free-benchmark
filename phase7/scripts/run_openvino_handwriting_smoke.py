#!/usr/bin/env python3
"""CPU inference smoke test for Intel Open Model Zoo Chinese handwriting OCR.

The model and CTC decoding follow the upstream Open Model Zoo demo.
"""
import json,time,urllib.request
from pathlib import Path
import cv2
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from openvino import Core

ROOT=Path("phase7");DATA=ROOT/"testdata";OUT=ROOT/"reports"
MODEL_DIR=Path("/tmp/omz-handwriting")
MODEL_XML=MODEL_DIR/"handwritten-simplified-chinese-recognition-0001.xml"
MODEL_BIN=MODEL_DIR/"handwritten-simplified-chinese-recognition-0001.bin"
CHARLIST=MODEL_DIR/"scut_ept.txt"
BASE="https://storage.openvinotoolkit.org/repositories/open_model_zoo/2022.3/models_bin/1/handwritten-simplified-chinese-recognition-0001/FP16-INT8/"
URLS={
 MODEL_XML:BASE+"handwritten-simplified-chinese-recognition-0001.xml",
 MODEL_BIN:BASE+"handwritten-simplified-chinese-recognition-0001.bin",
 CHARLIST:"https://raw.githubusercontent.com/openvinotoolkit/open_model_zoo/master/data/dataset_classes/scut_ept.txt",
}
EXPECTED=["这是一个中文手写识别测试","学生在答题区域写下数学解题过程"]

def fetch(path,url):
 path.parent.mkdir(parents=True,exist_ok=True)
 if not path.exists():
  urllib.request.urlretrieve(url,path)
 return path.stat().st_size

def render_line(text,path,font_path):
 font=ImageFont.truetype(font_path,64)
 box=font.getbbox(text); width=box[2]-box[0]+100
 im=Image.new("RGB",(width,120),"white")
 d=ImageDraw.Draw(im);d.text((40,20-box[1]),text,font=font,fill="black")
 im.save(path)

def preprocess(path,height,width):
 image=cv2.imread(str(path),cv2.IMREAD_GRAYSCALE)
 if image is None:raise RuntimeError(f"cannot read {path}")
 ratio=image.shape[1]/image.shape[0]
 new_width=max(1,int(height*ratio))
 if new_width>width:raise RuntimeError("rendered line exceeds model maximum width")
 resized=cv2.resize(image,(new_width,height),interpolation=cv2.INTER_AREA).astype(np.float32)
 tensor=resized[None,:,:]
 return np.pad(tensor,((0,0),(0,height-tensor.shape[1]),(0,width-tensor.shape[2])),mode="edge")[None,:,:,:]

def decode(pred,characters):
 indices=np.argmax(pred,axis=2).transpose(1,0).reshape(-1)
 vocab=["[blank]"]+list(characters)
 output=[];prev=None
 for idx in indices:
  idx=int(idx)
  if idx!=0 and idx!=prev:
   if idx<len(vocab):output.append(vocab[idx])
  prev=idx
 return "".join(output)

def main():
 OUT.mkdir(parents=True,exist_ok=True);DATA.mkdir(parents=True,exist_ok=True)
 font="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
 if not Path(font).exists():raise RuntimeError("Noto CJK font missing")
 sizes={str(p):fetch(p,u) for p,u in URLS.items()}
 characters=CHARLIST.read_text(encoding="utf-8").splitlines()
 core=Core();model=core.read_model(str(MODEL_XML))
 if len(model.inputs)!=1 or len(model.outputs)!=1:raise RuntimeError("Unexpected model IO")
 input_port=model.inputs[0];output_port=model.outputs[0]
 shape=list(input_port.shape)
 if shape!=[1,1,96,2000]:raise RuntimeError(f"Unexpected input shape: {shape}")
 if len(characters)+1!=int(output_port.shape[2]):raise RuntimeError("Character list/model mismatch")
 compiled=core.compile_model(model,"CPU");request=compiled.create_infer_request()
 records=[];total=0.0
 for i,text in enumerate(EXPECTED,1):
  path=DATA/f"synthetic_print_line_{i}.png";render_line(text,path,font)
  tensor=preprocess(path,96,2000)
  start=time.perf_counter();request.infer({input_port.get_any_name():tensor});elapsed=time.perf_counter()-start
  prediction=request.get_tensor(output_port).data[:]
  decoded=decode(prediction,characters);total+=elapsed
  records.append({"sample":path.name,"reference_printed_text":text,"prediction":decoded,"inference_seconds":round(elapsed,4),"nonempty_prediction":bool(decoded)})
 report={
  "status":"completed","upstream_project":"openvinotoolkit/open_model_zoo",
  "upstream_demo":"demos/handwritten_text_recognition_demo/python",
  "model":"handwritten-simplified-chinese-recognition-0001",
  "model_license":"Apache-2.0 (Open Model Zoo repository/model metadata)",
  "model_weight_variant":"FP16-INT8","model_weight_bytes":sizes[str(MODEL_BIN)],
  "device":"CPU","input_shape":shape,"character_count":len(characters),
  "sample_count":len(records),"mean_inference_seconds":round(total/len(records),4),
  "samples":records,
  "limitations":[
   "These fixtures are machine-rendered Chinese text, not handwriting; this run checks model loading, preprocessing, CTC decoding and CPU execution only.",
   "The model was trained for SCUT-EPT handwriting character distribution; this smoke test cannot establish real handwriting accuracy.",
   "The model is line-level recognition, not full-page question segmentation, answer extraction or grading.",
   "SCUT-EPT training/evaluation dataset rights are separate from the model/code license and were not downloaded or redistributed."
  ]
 }
 (OUT/"phase7-openvino-handwriting-smoke.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
 print(json.dumps(report,ensure_ascii=False,indent=2))
 if not all(x["nonempty_prediction"] for x in records):raise SystemExit("One or more inference outputs are empty")

if __name__=="__main__":main()
