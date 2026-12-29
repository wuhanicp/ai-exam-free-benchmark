from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.lib.units import mm
import fitz, json, argparse

p=argparse.ArgumentParser()
p.add_argument("--out",default="phase1/testdata")
out=Path(p.parse_args().out); out.mkdir(parents=True,exist_ok=True)
pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))
pdf=out/"synthetic_junior_math_exam_v1.pdf"
c=canvas.Canvas(str(pdf),pagesize=A4)
W,H=A4

def line(y,s,size=11):
    c.setFont("STSong-Light",size); c.drawString(24*mm,y,s)

pages=[
 ["一、选择题（每题 5 分）","1. 若 2x + 3 = 11，则 x = ?","A. 2   B. 3   C. 4   D. 5","2. 下列运算正确的是？","A. a^2 + a^2 = a^4   B. (a^2)^3 = a^6","二、填空题","3. 因式分解：x^2 - 9 = ______","4. y = 2x - 1，当 x = 2 时，y = ______","三、解答题","5. 解方程：3(x - 2) = 2x + 5。","评分要点：去括号 2 分；移项合并 2 分；求得 x = 11，1 分。","6. 计算：1/2 + 2/3 - 1/6。"],
 ["四、数据分析","某班数学测验成绩如下表：","分数段       60 以下       60–79       80-100","人数           4             12            24","7. 本次测验共有多少人参加？","8. 80 分及以上人数占比是多少？","9. 抽到 60 分以下学生的概率是多少？","五、判断与说明","10. 判断：若 a > b，则 a^2 > b^2。请举例说明。"],
 ["六、几何题","11. 在 Triangle ABC 中，AB = AC，D 为 BC 的中点。","求证：AD is perpendicular to BC。","请识别下方几何图形中的点 A、B、C、D。"]
]
for idx,rows in enumerate(pages):
    line(H-22*mm,"初中数学模拟测试卷（合成数据）",15)
    line(H-30*mm,f"测试页 {idx+1}",10)
    y=H-48*mm
    for s in rows:
        line(y,s,10); y-=11*mm
    if idx==2:
        A=(105*mm,y-8*mm); B=(60*mm,y-58*mm); C=(150*mm,y-58*mm); D=(105*mm,y-58*mm)
        c.line(*A,*B); c.line(*A,*C); c.line(*B,*C); c.line(*A,*D)
        c.setFont("Helvetica",10)
        for label,pt in [("A",A),("B",B),("C",C),("D",D)]: c.drawString(pt[0]+2,pt[1]+2,label)
        y-=78*mm
        line(y,"答题区域：________________________________________")
    c.showPage()
c.save()
doc=fitz.open(pdf)
for i,page in enumerate(doc):
    page.get_pixmap(matrix=fitz.Matrix(2.5,2.5),alpha=False).save(out/f"synthetic_page_{i+1}.png")
print("Generated",pdf,"pages:",len(doc))
