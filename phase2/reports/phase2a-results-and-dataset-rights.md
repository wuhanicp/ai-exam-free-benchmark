# Phase 2A results and handwritten-dataset rights review

Date: 2026-12-29

## 1. Corrected Phase 2A execution result

- Workflow: [Phase 2A PP-OCRv5 Free CPU Smoke Test — corrected ground truth](https://github.com/wuhanicp/ai-exam-free-benchmark/actions/runs/52571567003)
- Result: completed / success
- Runner: public GitHub-hosted standard `ubuntu-latest`, CPU
- PaddleOCR: 3.8.0
- Detection model: `PP-OCRv5_server_det`
- Recognition model: `PP-OCRv5_server_rec`
- Sample: three pages of synthetic printed junior-math exam content
- Model initialization: 11.895 seconds
- Total inference wall time: 33.198 seconds
- Expected key-string recall: 26/26 = 100%; each page 8/8, 10/10 and 8/8.

The corrected ground truth now matches the source PDF, including the en dash in `60–79`. The evaluator normalizes common Unicode dash variants. The earlier 84.62% result was based on an inaccurate ground-truth version and is superseded.

This metric is only expected key-string recall. It is not CER, full transcription accuracy, formula structure accuracy, handwriting accuracy, answer-question association accuracy, or grading accuracy. The three-page sample is synthetic printed text, not student handwriting.

Artifact: `phase2a-ppocrv5-cpu-report`, 11,524 bytes, retention 7 days; contains run metadata, page JSON outputs, evaluation JSON and synthetic PDF. Scheduled to expire 2027-01-05.

## 2. Handwritten dataset rights review

### CASIA-HWDB — blocked for product/commercial testing without a separate license

The official CASIA use conditions state that the online/offline Chinese handwriting databases are free for academic research under agreement, that samples may only be used by the named applicant/group for research, and that no samples may be used for commercial purposes. Commercial use is subject to charge and requires contacting the rights holder. Therefore:
- Do not download the CASIA data into this benchmark.
- Do not include it in the public repository or public Actions artifacts.
- Do not use it for product development unless a commercial license is separately obtained and approved.

Official terms: https://www.nlpr.ia.ac.cn/databases/handwriting/Application_form.html

### SCUT-HCCDoc — not suitable for this commercial product benchmark

The project release page states non-commercial research use only, describes an application/approval process, and says companies seeking use should apply for commercial-purpose usage. It also states that many images were collected from the Internet and that the authors do not own the copyright of those images. It is unsuitable without explicit commercial permissions and image-level rights clearance.

Source: https://github.com/HCIILAB/SCUT-HCCDoc_Dataset_Release

### DataTang 1,297 Chinese Handwriting OCR dataset — candidate only, not approved

The ModelScope dataset card labels the dataset Apache License 2.0 and describes 1,297 Chinese handwritten images. It also states that copyright belongs to DataTang and references a DataTang commercial-use dataset. These statements are not enough to establish that every image, annotation and underlying contributor right is granted for unrestricted commercial product testing and redistribution. No sample has been downloaded or copied.

Source: https://www.modelscope.cn/datasets/DatatangBeijing/1297Images-ChineseHandwritingOCRData/summary

Required before approval: obtain the dataset provider's authoritative license/terms and confirmation that the Apache-2.0 grant covers the actual images and annotations, including redistribution in a public CI artifact. If not confirmed, do not use it.

## 3. Decision and next actions

1. Gate A passes: PP-OCRv5 server models can load and run on the free standard CPU runner on the synthetic printed sample.
2. Gate B remains blocked: no genuine handwritten benchmark dataset is yet approved for commercial product testing.
3. Keep the public repository free of third-party handwriting images until rights are confirmed.
4. Continue with synthetic answer-layout regression, but never report synthetic distortions as a genuine handwriting benchmark.
5. Keep OCR evaluation, math reasoning, scoring rubric validation and teacher adjudication as separate acceptance gates.
