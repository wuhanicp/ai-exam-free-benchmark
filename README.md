# AI Exam Free Benchmark

公开、脱敏的 AI 阅卷技术验证仓库。仅使用合成试卷和合成评分样本，不包含真实学生数据。

## 零费用安全边界

- GitHub Actions 仅使用 GitHub-hosted 标准 `ubuntu-latest` CPU runner。
- 不使用 GPU、larger runner、自托管 runner、云市场或第三方付费 API。
- 不配置支付信息、Secrets、自动升级或付费云资源。
- 工作流直接依赖已固定版本；报告 artifact 仅保留 1 天。
- 若标准 runner 的时间/内存/磁盘不足，任务失败后记录为资源限制；不得转向付费资源。

## 当前验证进度

| 阶段 | 已完成内容 | 结论 |
|---|---|---|
| Phase 1 | PaddleOCR 3.8.0、MinerU 4.5.6 Basic ONNX CPU；三页合成印刷体试卷 | 两者均 26/26 关键字符串 |
| Phase 2A | PP-OCRv5 Server 检测与识别模型 CPU 推理 | 26/26 关键字符串 |
| Phase 3 | 五类数学评分细则、10 份合成样本、评分指标与rubric一致性检查 | 框架测试通过；不是 AI 阅卷准确率 |
| Phase 4A | 32 个合成印刷体公式 crop、8 个题目区域、32/32 题目关联检查与指标自测 | CPU CI 通过 |
| Phase 4B | UniMERNet tiny 真正 CPU 推理 | 32 条扩展样本推理成功；严格 LaTeX 匹配 11/32（34.38%）；格式归一化匹配 31/32（96.88%）；均值 0.4146 秒/公式 |

| Phase 5 | PaddleOCR 3.8.0 PP-DocLayoutV3/V4 + OCR 题号切分；12页合成中文试卷 | 首轮布局模型 CPU 推理成功，但题目切分指标为 0；正在修复题号漏检并复测 |
| Phase 6 | OpenCV 基础预处理 + PaddleOCR 官方 UVDoc CPU 矫正 + 结构化题目对象契约 | UVDoc 首轮 CPU 推理成功；单例合成 OCR CER 未改善，已拆分模型耗时并修正大 JSON 产物 |
| Phase 7 | OpenVINO Open Model Zoo 中文手写识别模型 CPU 推理 | 模型加载与 CTC 解码通过；两条印刷合成文本准确，不代表真实手写准确率 |
| Phase 8 | SciPy Hungarian 全局匹配 + 标准答案/rubric 引用检查 | 3个合成场景、9组匹配，Precision/Recall/F1 均 1.0；不是实际答卷识别结果 |

## 重要限制

- Phase 1 / 2 的 26/26 只是小样本关键字符串召回率，不是 CER、完整文本准确率、公式结构准确率、手写识别准确率或批改准确率。
- Phase 3 的建议分数是预设测试值，不是 AI 模型推理结果。
- 当前没有获得可用于商业产品测试的、许可清晰且零成本的真实中文手写答卷数据集。
- AI 评分必须保留证据、支持教师复核和改分；未经教师确认不得作为最终成绩。

## 分阶段文档

- [Phase 1 — PaddleOCR / MinerU 印刷体回归](phase1/README.md)
- [Phase 2 — 手写、公式与批改验证](phase2/README.md)
- [Phase 3 — 数学评分与教师复核指标框架](phase3/README.md)
- [Phase 4 — 数学公式识别与答题区域匹配计划](phase4/README.md)
- [Phase 5 — 题目级试卷切分验证](phase5/README.md)
- [Phase 5 CPU workflow](.github/workflows/phase5-question-segmentation-cpu.yml)
- [Phase 6 — 相机图像预处理与题目对象结构测试](phase6/README.md)
- [Phase 6 CPU workflow](.github/workflows/phase6-camera-question-contract.yml)
- [Phase 6B UVDoc upstream CPU workflow](.github/workflows/phase6-uvdoc-cpu.yml)
- [Phase 7A OpenVINO Chinese handwriting OCR CPU workflow](.github/workflows/phase7-openvino-handwriting-cpu.yml)
- [Phase 8A question-answer-rubric association CPU workflow](.github/workflows/phase8-association-cpu.yml)
- [Phase 5B PP-DocLayout V3/V4 comparison workflow](.github/workflows/phase5-ppdoclayoutv4-cpu.yml)
- [小猿 AI 公开逆向项目技术审查报告](docs/xiaoyuan-ai-public-reverse-engineering-review-2026-12-30.md)
- [Phase 5–8 GitHub 成熟开源组件审查报告](docs/github-open-source-component-audit-2026-12-30.md)
- [Phase 4A synthetic fixture workflow](.github/workflows/phase4-synthetic-fixture.yml)
- [Phase 4A successful CPU run](https://github.com/wuhanicp/ai-exam-free-benchmark/actions/runs/52581692506)
- [Phase 4B initial UniMERNet tiny CPU inference success](https://github.com/wuhanicp/ai-exam-free-benchmark/actions/runs/52582091961)
- [Phase 4A expanded 32-formula validation success](https://github.com/wuhanicp/ai-exam-free-benchmark/actions/runs/52686993483)
- [Phase 4B final 32-formula CPU inference + LaTeX normalization regression](https://github.com/wuhanicp/ai-exam-free-benchmark/actions/runs/52687876473)
- [手写数学数据集许可审查](docs/handwritten-math-dataset-rights-review-2026-12-30.md)
- [零费用云端执行政策](docs/free-cloud-execution-policy.md)

## 主要成功运行

- [Phase 1 pinned CPU regression](https://github.com/wuhanicp/ai-exam-free-benchmark/actions/runs/52572058231)
- [Phase 2A PP-OCRv5 CPU regression](https://github.com/wuhanicp/ai-exam-free-benchmark/actions/runs/52572064497)
- [Phase 3 rubric and metric harness](https://github.com/wuhanicp/ai-exam-free-benchmark/actions/runs/52572275690)
