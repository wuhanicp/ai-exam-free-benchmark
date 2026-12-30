# Phase 5 — Question-level exam segmentation

## Goal
Validate page-level visual analysis + OCR text/coordinates → logical question grouping → question crops → downstream OCR/formula recognition. The question boundary is the unit of work.

## Implementation
- Generate 12 synthetic Chinese junior-math pages with single/double columns, choice, short-answer, subquestion, geometry and long-answer layouts.
- Run real PaddleOCR 3.8.0 Chinese OCR on CPU.
- Run real PP-DocLayoutV3 layout detection on CPU.
- Group OCR lines using question-number markers and reading order; calculate question-region IoU against synthetic ground truth.

## Important distinction
PP-DocLayoutV3 detects generic document elements such as text, title, table and figure. It does not inherently know which paragraphs form Question 3 or which subquestion belongs to its parent. Logical question hierarchy must be reconstructed from OCR text, geometry, numbering and reading order. A future question-specific detector requires licensed Chinese K12 exam annotations.

## Metrics
Question marker recall, mean question crop IoU, IoU ≥ 0.5 rate, OCR line count, layout element count and CPU runtime.

## Limitations
Synthetic printed pages only. No handwriting, skew/blur/photo capture, answer-writing region separation, cross-page stitching, complex option association or grading validation. Synthetic annotations are not independent real-exam labels. Passing is necessary but not sufficient for production integration.

## Zero-cost boundary
Only GitHub-hosted standard ubuntu-latest CPU runner, pinned versions, public synthetic data and one-day artifact retention. No GPU, paid API, secrets, paid dataset or metered cloud resources. If CPU resources or model download fail, stop and report; do not switch to paid resources.


# Phase 5B — Official PP-DocLayoutV3/V4 CPU comparison

## Upstream components
- Project: https://github.com/PaddlePaddle/PaddleOCR
- Pinned package: PaddleOCR 3.8.0 / PaddlePaddle 3.2.1
- Models: PP-DocLayoutV3 and PP-DocLayoutV4
- Official model guide: https://www.paddleocr.ai/latest/en/version3.x/module_usage/layout_analysis.html
- PP-DocLayoutV4 predicts element classes, quadrilateral boundaries, reading order and page deformation. It is available as a standalone layout model in PaddleOCR 3.8.

## Test
- Same 12 synthetic Chinese exam pages and 63 question annotations.
- Compare V3 and V4 generic layout detections, label distributions, question-center coverage and CPU inference time.
- Re-run Chinese OCR and question-marker detection with a corrected ASCII parent-marker regex.
- Infer columns from OCR geometry rather than reading ground-truth single/double-column labels as model input.
- Save OCR text/coordinates for failure analysis.

## Interpretation
PP-DocLayout models detect generic document elements, not logical question IDs. The question marker and crop metrics evaluate the combined OCR/geometry heuristic; they must not be attributed to the layout model alone. Synthetic-only results do not establish production performance.
