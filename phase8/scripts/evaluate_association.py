#!/usr/bin/env python3
"""Benchmark question-to-answer region association with SciPy's Hungarian solver."""
import json,math
from pathlib import Path
from scipy.optimize import linear_sum_assignment

CASES=[
 {"case_id":"single_column","questions":[
  {"id":"Q1","bbox":[100,100,900,190],"column":0,"standard_answer_id":"SA1","rubric_id":"R1"},
  {"id":"Q2","bbox":[100,390,900,480],"column":0,"standard_answer_id":"SA2","rubric_id":"R2"},
  {"id":"Q3","bbox":[100,680,900,770],"column":0,"standard_answer_id":"SA3","rubric_id":"R3"}],
  "answers":[
  {"id":"A2","bbox":[100,500,900,570],"column":0,"question_id":"Q2"},
  {"id":"A1","bbox":[100,210,900,280],"column":0,"question_id":"Q1"},
  {"id":"A3","bbox":[100,790,900,860],"column":0,"question_id":"Q3"}]},
 {"case_id":"two_columns_shuffled","questions":[
  {"id":"Q1","bbox":[70,100,470,180],"column":0,"standard_answer_id":"SA1","rubric_id":"R1"},
  {"id":"Q2","bbox":[530,100,930,180],"column":1,"standard_answer_id":"SA2","rubric_id":"R2"},
  {"id":"Q3","bbox":[70,420,470,500],"column":0,"standard_answer_id":"SA3","rubric_id":"R3"},
  {"id":"Q4","bbox":[530,420,930,500],"column":1,"standard_answer_id":"SA4","rubric_id":"R4"}],
  "answers":[
  {"id":"A4","bbox":[530,520,930,590],"column":1,"question_id":"Q4"},
  {"id":"A1","bbox":[70,200,470,270],"column":0,"question_id":"Q1"},
  {"id":"A3","bbox":[70,520,470,590],"column":0,"question_id":"Q3"},
  {"id":"A2","bbox":[530,200,930,270],"column":1,"question_id":"Q2"}]},
 {"case_id":"missing_answer_and_noise","questions":[
  {"id":"Q1","bbox":[100,100,900,180],"column":0,"standard_answer_id":"SA1","rubric_id":"R1"},
  {"id":"Q2","bbox":[100,400,900,480],"column":0,"standard_answer_id":"SA2","rubric_id":"R2"},
  {"id":"Q3","bbox":[100,700,900,780],"column":0,"standard_answer_id":"SA3","rubric_id":"R3"}],
  "answers":[
  {"id":"A1","bbox":[100,200,900,270],"column":0,"question_id":"Q1"},
  {"id":"A3","bbox":[100,800,900,870],"column":0,"question_id":"Q3"},
  {"id":"NOISE","bbox":[100,1300,900,1370],"column":0,"question_id":None}]}
]

def overlap_ratio(a,b):
 x=max(0,min(a[2],b[2])-max(a[0],b[0]))
 return x/max(1,min(a[2]-a[0],b[2]-b[0]))

def compatibility(q,a):
 gap=a["bbox"][1]-q["bbox"][3]
 if gap < -20 or gap > 300:return 0.0
 vertical=math.exp(-abs(gap-40)/60.0)
 horizontal=overlap_ratio(q["bbox"],a["bbox"])
 same_column=1.0 if q["column"]==a["column"] else 0.0
 return 0.25*horizontal+0.55*vertical+0.20*same_column

def associate(case,threshold=0.60):
 qs=case["questions"];answers=case["answers"];n=len(qs);m=len(answers)
 if not n:return []
 # One dummy column per question lets the solver leave any question unmatched.
 matrix=[[compatibility(q,a) for a in answers]+[0.55 if d==i else 0.0 for d in range(n)] for i,q in enumerate(qs)]
 rows,cols=linear_sum_assignment([[-v for v in row] for row in matrix])
 result=[]
 for i,j in zip(rows,cols):
  if j<m and matrix[i][j]>=threshold:
   result.append((qs[i]["id"],answers[j]["id"],matrix[i][j]))
 return result

def main():
 report={"status":"completed","algorithm":"scipy.optimize.linear_sum_assignment (Hungarian algorithm)","scipy_version":__import__("scipy").__version__,"cases":[]}
 tp=fp=fn=0;rubric_links=0;question_count=0
 for case in CASES:
  predicted=associate(case);pred={(q,a) for q,a,_ in predicted}
  expected={(a["question_id"],a["id"]) for a in case["answers"] if a["question_id"]}
  tp+=len(pred&expected);fp+=len(pred-expected);fn+=len(expected-pred)
  for q in case["questions"]:
   question_count+=1
   rubric_links+=int(bool(q.get("standard_answer_id") and q.get("rubric_id")))
  report["cases"].append({
   "case_id":case["case_id"],"question_count":len(case["questions"]),
   "answer_region_count":len(case["answers"]),
   "expected_pairs":sorted([list(x) for x in expected]),
   "predicted_pairs":[{"question_id":q,"answer_region_id":a,"compatibility":round(s,4)} for q,a,s in predicted],
   "unmatched_question_ids":sorted({q["id"] for q in case["questions"]}-{q for q,_,_ in predicted}),
   "unmatched_answer_ids":sorted({a["id"] for a in case["answers"]}-{a for _,a,_ in predicted})
  })
 precision=tp/max(tp+fp,1);recall=tp/max(tp+fn,1)
 report.update({"true_positive_pairs":tp,"false_positive_pairs":fp,"false_negative_pairs":fn,
  "association_precision":round(precision,4),"association_recall":round(recall,4),
  "association_f1":round(2*precision*recall/max(precision+recall,1e-9),4),
  "question_count":question_count,"standard_answer_and_rubric_link_coverage":round(rubric_links/max(question_count,1),4),
  "limitations":[
   "All bounding boxes and associations are synthetic fixtures; this tests assignment logic, not OCR or real answer-region detection.",
   "The geometric compatibility score is a benchmark fixture and must be replaced or calibrated using validated model outputs before production.",
   "The test only links answer regions to question IDs and checks reference fields; it does not evaluate standard-answer correctness or AI scoring.",
   "Real exams require hierarchical subquestion mapping, multi-page continuation, blank answers, teacher corrections and human review."
  ]})
 out=Path("phase8/reports/phase8-association-harness.json");out.parent.mkdir(parents=True,exist_ok=True)
 out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
 print(json.dumps(report,ensure_ascii=False,indent=2))
 if report["association_f1"]<0.99 or report["standard_answer_and_rubric_link_coverage"]!=1.0:
  raise SystemExit("Synthetic association regression failed")

if __name__=="__main__":main()

# CI regression trigger: the assignment implementation remains SciPy's upstream solver.
