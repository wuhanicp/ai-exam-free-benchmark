# Phase 2A results and handwritten-dataset rights review

Date: 2026-12-29

## 1. Corrected Phase 2A execution result

- Workflow: [Phase 2A PP-OCRv5 pinned CPU smoke test](https://github.com/wuhanicp/ai-exam-free-benchmark/actions/runs/52572064497)
- Result: completed / success
- Runner: public GitHub-hosted standard `ubuntu-latest`, CPU
- PaddleOCR: 3.8.0
- Detection model: `PP-OCRv5_server_det`
- Recognition model: `PP-OCRv5_server_rec`
- Sample: three pages of synthetic printed junior-math exam content
- Model initialization: 9.759 seconds
- Total inference wall time: 19.709 seconds
- Expected key-string recall: 26/26 = 100%; each page 8/8, 10/10 and 8/8.

The corrected ground truth matches the source PDF, including the en dash in `60–79`. The evaluator normalizes common Unicode dash variants. Earlier 84.62% and 22/26 figures came from a ground-truth version that did not accurately match the source sample and are superseded.

This metric is only expected key-string recall. It is not CER, full transcription accuracy, formula structure accuracy, handwriting accuracy, answer-question association accuracy, or grading accuracy. The three-page sample is synthetic printed text, not student handwriting.

Artifact: `phase2a-ppocrv5-cpu-report`, 11,314 bytes, retention 1 day; contains run metadata, page JSON outputs, evaluation JSON and synthetic PDF.

## 2. Handwritten dataset rights review

### CASIA-HWDB — blocked for product/commercial testing without a separate license

The official CASIA use conditions state that the online/offline Chinese handwriting databases are free for academic research under agreement, and commercial use is subject to charge and requires contacting the rights holder. Do not download it into this benchmark or use it for product development without a separately approved commercial license.

Official terms: https://nlpr.ia.ac.cn/databases/handwriting/Application_form.html

### SCUT-HCCDoc — not suitable for this commercial product benchmark

The project release page states non-commercial research use only and notes that many images were collected from the Internet, with copyright not owned by the authors. It is unsuitable without explicit commercial permissions and image-level rights clearance.

Source: https://github.com/HCIILAB/SCUT-HCCDoc_Dataset_Release

### CROHME and Google MathWriting — non-commercial licenses

The reviewed CROHME releases state CC BY-NC-SA 3.0. Google MathWriting states CC BY-NC-SA 4.0. These are not approved for commercial product testing under their stated licenses.

Sources:
- https://tc11.cvc.uab.es/datasets/CROHME-2014_2
- https://tc11.cvc.uab.es/datasets/ICFHR-CROHME-2016_1
- https://github.com/google-research/google-research/blob/master/mathwriting/README.md

### HME100K and UniMER-Test — hold pending dataset-specific terms

HME100K links to an external download site but the reviewed project README does not state a clear dataset license. UniMERNet describes 6,332 handwritten formula samples in UniMER-Test, but its reviewed README does not establish a separate commercial license for all dataset contents or model weights. Its code license must not be treated as a blanket dataset license.

Sources:
- https://github.com/Phymond/HME100K
- https://github.com/opendatalab/UniMERNet

### DataTang handwritten OCR datasets — hold pending provider confirmation

ModelScope cards for the 1,297-image Chinese handwriting dataset and 5,156-image handwritten mathematical formula dataset show Apache-2.0 metadata, but also state that copyright belongs to DataTang and identify the material as commercial data. These statements do not conclusively establish the rights to use and redistribute every image and annotation in public CI artifacts. Obtain authoritative written confirmation before use.

Sources:
- https://www.modelscope.cn/datasets/DatatangBeijing/1297Images-ChineseHandwritingOCRData/summary
- https://www.modelscope.cn/datasets/DatatangBeijing/5156Images-MathematicalFormulaHandwritingOCRData/summary

## 3. Decision

1. Gate A passes: PP-OCRv5 server models load and run on the free standard CPU runner on the synthetic printed sample.
2. Gate B remains blocked: no genuine handwritten benchmark dataset is yet approved for commercial product testing at zero cost.
3. Keep the public repository free of third-party handwriting images until rights are confirmed.
4. Continue with synthetic answer-layout regression, but never report synthetic distortions as a genuine handwriting benchmark.
5. Keep OCR evaluation, math reasoning, scoring rubric validation and teacher adjudication as separate acceptance gates.
