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
