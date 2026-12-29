# Phase 1 — PaddleOCR 3.x + MinerU 4.x

本阶段使用合成初中数学试卷验证中文印刷体、公式文本、表格、几何示意图与 PDF 解析。数据不含真实学生信息。

## 当前执行状态
- [x] 构造合成测试生成器与逐页 ground truth
- [ ] GitHub Actions 免费 CPU 预检
- [ ] PaddleOCR 3.x CPU 推理
- [ ] MinerU 4.x Basic + ONNX CPU 解析
- [ ] 人工复核识别质量、耗时和失败样例

## 零费用规则
仅使用公开仓库标准 GitHub-hosted CPU runner；不购买 GPU/算力，不开通试用付费、按量付费、云市场服务或自动升级。免费资源不可用、配额不足或费用不明确时停止。

## 本地生成样本
```bash
python -m pip install reportlab pymupdf
python phase1/scripts/generate_synthetic_exam.py --out phase1/testdata
```

## 评估边界
`evaluate_results.py` 计算 ground-truth 关键字符串召回率，不等于 CER、完整文本准确率、公式结构准确率或生产验收结果。正式评估还需逐字符人工校对文本和公式结构标注。样本是合成印刷体，不是手写识别基准；几何图形为程序绘制示意图。


## 自动化执行记录
流水线配置位于 `.github/workflows/phase1-free-benchmark.yml`。执行结果以 GitHub Actions 页面中的真实 run 和 artifact 为准；没有运行记录时，不视为模型测试已启动。

流水线修复：已移除无依赖清单时会导致失败的 pip cache 配置。
