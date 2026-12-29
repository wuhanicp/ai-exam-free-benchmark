# Phase 2 — Handwriting, formula and grading validation

## Scope and decision gates

Phase 2 is deliberately split into three gates. Passing a software smoke test is not evidence that student handwriting can be graded reliably.

### Gate A — PP-OCRv5 CPU regression smoke test
- Run PaddleOCR 3.x with explicit PP-OCRv5 server detection and recognition models.
- Use the existing three-page synthetic printed exam only to validate model loading, API compatibility, CPU inference and report generation.
- Use only the public repository's standard GitHub-hosted `ubuntu-latest` CPU runner.

**Corrected result (2026-12-29): PASS.** [Run #7](https://github.com/wuhanicp/ai-exam-free-benchmark/actions/runs/52571567003) completed successfully. PP-OCRv5 3.8.0 server models loaded and ran on CPU. Corrected key-string recall was 26/26 (100%) on the three synthetic printed pages. Model initialization took 11.895 seconds and total inference took 33.198 seconds. The earlier 84.62% result is superseded because its ground truth did not accurately match the source sample. See [corrected results and dataset rights review](reports/phase2a-results-and-dataset-rights.md).

### Gate B — genuine handwritten answer-sheet benchmark
- Requires a legally usable, publicly downloadable dataset with clear terms for commercial use or a separately approved test license.
- PaddleOCR's dataset index points to CASIA HWDB1.0–1.2 (3,895,135 handwritten character samples) and HWDB2.0–2.2 (5,091 page images / 52,230 text lines / 1,349,414 words). The index is not itself a dataset license.
- **Rights review result: blocked.** CASIA's official terms limit free use to academic research and state commercial use is subject to charge. SCUT-HCCDoc is non-commercial research only and has image provenance/copyright limitations. The ModelScope DataTang 1,297-image dataset is only a candidate: its Apache-2.0 metadata and DataTang copyright/commercial-use statements need authoritative clarification before use.
- Do not download or place any of these datasets in the public repository until rights are confirmed. No real student scripts, names, school identifiers, student IDs or personal data may enter this public benchmark.
- Required annotation: image/page ID, exact transcription, line/region boxes where applicable, formula transcription, answer-question association and adjudicated ground truth.
- Metrics: CER, WER (where meaningful), exact-match rate, detection/region recall, formula-structure accuracy, page/answer association accuracy, confidence calibration and per-condition breakdown.

### Gate C — scoring and teacher review
- OCR output is not a grade.
- Evaluate objective answers, algebraic equivalence, multi-step working and proof/geometry responses separately.
- Use explicit question rubrics with criterion-level points, evidence spans and teacher override.
- Measure agreement with adjudicated teacher scores (exact score agreement, mean absolute error, weighted kappa where appropriate) and false-positive/false-negative scoring errors.
- AI scores remain suggestions until a teacher confirms them.
- Phase 3 now contains the synthetic rubric schema and a metric harness; its fixture test is not an AI grader benchmark.

## Current candidate

PP-OCRv5 is the first handwriting-oriented candidate to test. The official documentation reports improved Chinese handwriting recognition compared with PP-OCRv4, but its internal benchmark is not a substitute for student answer-sheet evaluation. Phase 2A uses explicit `PP-OCRv5_server_det` and `PP-OCRv5_server_rec` model names.

## Zero-cost execution policy

- Public repository standard `ubuntu-latest` runner only.
- CPU only; no GPU, larger runner, self-hosted machine, paid API, paid trial, auto-upgrade or metered cloud resource.
- No repository secrets or API tokens.
- Artifacts are small and retained for 7 days in the current smoke tests.
- If the free runner is unavailable, dependencies/models cannot be fetched, or any cost/upgrade prompt appears, stop and report. Do not switch to paid resources.

## Known limitations

- Phase 2A runs PP-OCRv5 on the existing printed synthetic sample. It validates model/API execution, not handwriting accuracy.
- No authentic handwriting benchmark has been executed yet.
- A synthetic handwriting font or image distortion is only a proxy and must never be reported as a real handwriting benchmark.
- Math scoring requires a separately validated rubric and teacher-adjudicated reference scores; OCR key-string recall cannot validate grading.
