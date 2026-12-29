# AI Exam Free Benchmark

公开、脱敏的 AI 阅卷技术验证仓库。仅使用合成试卷，不包含真实学生数据。

## 零费用安全边界
- GitHub Actions 仅使用 GitHub-hosted 标准 `ubuntu-latest` CPU runner。
- 不使用 GPU、larger runner、自托管 runner、云市场或第三方付费 API。
- 不配置支付信息、Secrets、自动升级或付费云资源。
- 若标准 runner 的时间/内存/磁盘不足，任务失败后记录为资源限制；不得转向付费资源。

## Phase 1
流水线分别验证合成样本生成、PaddleOCR 3.x CPU 推理、MinerU 4.x Basic + ONNX CPU 解析。模型下载和依赖安装可能因上游版本、网络或 runner 资源而失败。失败不代表技术方案不可行，也不授权使用付费资源。指标仅为关键字符串召回率，不是 CER 或生产验收结果。

查看 [Phase 1 说明](phase1/README.md) 和 [零费用执行政策](docs/free-cloud-execution-policy.md)。
