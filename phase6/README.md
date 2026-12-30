# Phase 6 — Camera preprocessing and structured question contract

## Rationale
Public Xiaoyuan-related reverse-engineering notes suggest two separate client-side concerns worth testing: camera perspective correction and structured question/result objects. These are architectural clues only. This phase does not reproduce proprietary code or claim knowledge of Xiaoyuan's internal implementation.

## Test scope
1. Generate a synthetic Chinese mathematics exam page.
2. Apply a controlled perspective transform to simulate a camera photograph.
3. Detect the page contour and four corners using OpenCV.
4. Rectify the page to a fixed document canvas.
5. Measure corner localization error and foreground-content preservation.
6. Validate a question object schema that keeps content, answer, solution, step solutions and options in separate fields.

## Acceptance criteria
- Four page corners detected.
- Maximum corner localization error no greater than 18 pixels on the controlled synthetic sample.
- Relative foreground-ink ratio difference no greater than 20%.
- All synthetic question objects pass schema and separation checks.

## Limitations
This does not establish robustness under real glare, shadows, blur, folds, rotation, clutter or low resolution. It does not test handwriting recognition, OCR accuracy, answer correctness or grading quality. It does not establish that Xiaoyuan uses OpenCV or this algorithm. Synthetic question objects validate schema separation, not extraction accuracy.

## Zero-cost boundary
GitHub-hosted standard ubuntu-latest CPU runner only. Pinned open-source Python dependencies, synthetic images, no paid APIs, no GPU, no credentials, no third-party private endpoints. Artifacts retained for one day.

## CI execution

This benchmark is executed by the Phase 6 workflow on the standard GitHub-hosted CPU runner. A workflow cancelled by a later repository push is not counted as a test result; use the latest non-cancelled run as the acceptance record.
