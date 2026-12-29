# Phase 1 — PaddleOCR 3.x + MinerU 4.x

本阶段使用合成初中数学试卷验证中文印刷体、公式文本、表格、几何示意图与 PDF 解析。数据不含真实学生信息。

## 执行结果（2026-12-29）
- [x] 构造合成测试生成器与逐页 ground truth
- [x] GitHub Actions 免费标准 CPU 预检
- [x] PaddleOCR 3.8.0 CPU 推理：26/26 关键字符串（100%）
- [x] MinerU 4.5.6 Basic ONNX CPU：26/26 关键字符串（100%）
- [x] 修正 ground truth：将试卷实际打印的 en dash `60–79` 纳入标注，并在评估器中统一常见 dash 字符
- [ ] 复杂版面、低分辨率扫描件、手写答案和数学批改验证

详细结果见 [Phase 1 corrected results](reports/phase1-final-results.md) 和 [GitHub Actions Run](https://github.com/wuhanicp/ai-exam-free-benchmark/actions/runs/52572058231)。

## 零费用规则
仅使用公开仓库标准 GitHub-hosted CPU runner；不购买 GPU/算力，不开通试用付费、按量付费、云市场服务或自动升级。免费资源不可用、配额不足或费用不明确时停止。

## 评估边界
`evaluate_results.py` 计算 ground-truth 关键字符串召回率，不等于 CER、完整文本准确率、公式结构准确率或生产验收结果。正式评估还需逐字符人工校对文本和公式结构标注。样本是合成印刷体，不是手写识别基准；几何图形为程序绘制示意图。
