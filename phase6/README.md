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


# Phase 6B — Official PaddleOCR UVDoc CPU benchmark

This phase tests an upstream pretrained document rectification model instead of treating the small OpenCV contour demo as a production candidate.

## Upstream component
- Project: https://github.com/PaddlePaddle/PaddleOCR
- Model: UVDoc (TextImageUnwarping)
- Official usage guide: https://www.paddleocr.ai/latest/en/version3.x/module_usage/text_image_unwarping.html
- Model card: https://huggingface.co/PaddlePaddle/UVDoc
- Model card license metadata: Apache-2.0
- Reported DocUNet CER in the model card: 0.179 (not a result from this project).

## Test
- Synthetic Chinese exam page, perspective transformed and mild illumination gradient.
- Run UVDoc on CPU using PaddleOCR 3.8.0 / PaddlePaddle 3.2.1.
- Run PaddleOCR Chinese OCR on the camera image and UVDoc output.
- Compare character error rate and key-phrase recall as a small downstream signal.
- Record output dimensions and inference time.

## Guardrails
- Synthetic data only, standard GitHub-hosted CPU runner, no paid API/GPU/secrets.
- DocRes is held from execution until its externally hosted checkpoint terms and old CUDA-era dependency stack are resolved; code MIT alone is not treated as proof of checkpoint rights.
- This test does not prove robust real-world scanning or handwriting recognition.


## Verified UVDoc CPU result

- Successful run: https://github.com/wuhanicp/ai-exam-free-benchmark/actions/runs/52693438230
- UVDoc model initialization: 25.417 s; pure model inference: 1.242 s; saving output image: 0.102 s.
- One synthetic perspective page was visibly rectified.
- OCR CER stayed 0.3625 before/after; key-phrase recall stayed 4/4 before/after. The printed sample was too easy for the OCR engine, so this does not prove OCR gains or lack of gains.
- The report artifact now contains only a 280 KB rectified image plus a small JSON report. The earlier 234 MB expanded pixel-array JSON was removed.
- No real student sheets or handwriting were tested.
