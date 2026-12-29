# Phase 1 corrected synthetic printed-exam regression results

Date: 2026-12-29

Workflow: [Phase 1 pinned-dependency regression](https://github.com/wuhanicp/ai-exam-free-benchmark/actions/runs/52572058231)

- Result: both jobs completed successfully on public standard GitHub-hosted `ubuntu-latest` CPU runners.
- Direct dependencies: PaddleOCR 3.8.0 and MinerU 4.5.6.
- Sample: three pages of synthetic typeset junior-high mathematics exam content.
- Ground truth: 26 expected key strings, corrected to match the generated source. The evaluator normalizes common Unicode dash variants so the printed en dash in `60–79` is compared consistently with OCR output.
- PaddleOCR default Chinese pipeline: 26/26 expected key strings (100%).
- MinerU Basic ONNX CPU: 26/26 expected key strings (100%); MinerU reported 9.48 seconds of model inference for the three-page PDF.

These are small-sample expected-string recall checks, not CER, full transcription accuracy, formula-structure accuracy, table-cell accuracy, handwritten recognition, answer-question association, or grading accuracy. PaddleOCR is evaluated page by page; MinerU is evaluated over the whole document.

The test confirms that both projects install and run on the free standard CPU runner. It does not establish production suitability or throughput. More varied page layouts, low-resolution scans, skew, tables, multi-column pages, formula structure and authentic rights-cleared handwriting still need separate evaluation.

Artifacts are small and retained for one day.
