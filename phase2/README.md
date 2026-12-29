# Phase 2 — Handwriting, formula and grading validation

## Scope and decision gates

Phase 2 is deliberately split into three gates. Passing a software smoke test is not evidence that student handwriting can be graded reliably.

### Gate A — PP-OCRv5 CPU regression smoke test
- Run PaddleOCR 3.8.0 with explicit PP-OCRv5 server detection and recognition models.
- Use the existing three-page synthetic printed exam only to validate model loading, API compatibility, CPU inference and report generation.
- Use only the public repository's standard GitHub-hosted `ubuntu-latest` CPU runner.

**Corrected result: PASS.** [Pinned run](https://github.com/wuhanicp/ai-exam-free-benchmark/actions/runs/52572064497) completed successfully. Corrected key-string recall was 26/26 (100%) on the three synthetic printed pages. Model initialization took 9.759 seconds and total inference took 19.709 seconds. The earlier 84.62% result is superseded because its ground truth did not accurately match the source sample. See [corrected results and dataset rights review](reports/phase2a-results-and-dataset-rights.md).

### Gate B — genuine handwritten answer-sheet benchmark
- Requires a legally usable dataset with clear commercial-use rights or a separately approved test license.
- **Rights review result: blocked.** CASIA commercial use requires a separate license; SCUT-HCCDoc is non-commercial research only; CROHME and Google MathWriting are non-commercial; HME100K and UniMER-Test need dataset-specific terms; DataTang image/annotation rights need provider confirmation.
- Do not download or place any of these datasets in the public repository until rights are confirmed. No real student scripts, names, school identifiers, student IDs or personal data may enter this public benchmark.
- Required annotation: image/page ID, exact transcription, line/region boxes, formula transcription, answer-question association and adjudicated ground truth.
- Metrics: CER, WER (where meaningful), exact-match rate, detection/region recall, formula-structure accuracy, page/answer association accuracy, confidence calibration and per-condition breakdown.

### Gate C — scoring and teacher review
- OCR output is not a grade.
- Evaluate objective answers, algebraic equivalence, multi-step working and proof/geometry responses separately.
- Use explicit question rubrics with criterion-level points, evidence spans and teacher override.
- Measure agreement with adjudicated teacher scores (exact score agreement, mean absolute error, weighted kappa where appropriate) and false-positive/false-negative scoring errors.
- AI scores remain suggestions until a teacher confirms them.
- Phase 3 includes a synthetic rubric schema and metric harness; its fixture test is not an AI grader benchmark.

## Current candidate

PP-OCRv5 is the first handwriting-oriented general OCR candidate. For isolated formula crops, UniMERNet is a separate candidate, but model weights, dataset rights and CPU feasibility require independent review. Neither has been validated on real student answer sheets in this project.

## Zero-cost execution policy

- Public repository standard `ubuntu-latest` runner only.
- CPU only; no GPU, larger runner, self-hosted machine, paid API, paid trial, auto-upgrade or metered cloud resource.
- No repository secrets or API tokens.
- Artifacts are small and retained for one day.
- If the free runner is unavailable, dependencies/models cannot be fetched, or any cost/upgrade prompt appears, stop and report. Do not switch to paid resources.

## Known limitations

- Phase 2A validates PP-OCRv5 model/API execution on printed synthetic pages, not handwriting accuracy.
- No authentic handwriting benchmark has been executed.
- Synthetic handwriting fonts or image distortions must never be reported as genuine handwriting benchmark results.
- Math scoring requires a separately validated rubric and teacher-adjudicated reference scores; OCR key-string recall cannot validate grading.
