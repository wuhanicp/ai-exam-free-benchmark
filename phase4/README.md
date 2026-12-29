# Phase 4 — Mathematical formula recognition and answer-region matching

## Purpose

Phase 4 separates formula recognition from general page OCR. Finding characters in a formula does not prove that mathematical structure was reconstructed correctly.

## Phase 4A — synthetic printed formula fixture

The generator creates eight formula crops across quadratic, factorization, fraction, radical, exponent, linear-equation and system types, plus one composite answer page. The manifest records formula ID, question ID, formula type, LaTeX, crop path, page ID and bounding box.

The manifest also contains four synthetic question-region boxes. The validator checks that every formula crop center belongs to exactly one question region and that the region's question ID matches the formula annotation. It also checks files, page bounds, duplicate IDs and metric implementations (Levenshtein distance, normalized edit similarity and box IoU).

**This is only a pipeline/annotation smoke test.** It does not run an OCR model, test handwriting or establish recognition accuracy. The generated boxes are derived from the same synthetic rendering process and are not independent ground truth.

Run locally (Python, Pillow and Matplotlib required):

~~~bash
python -m pip install pillow matplotlib
python phase4/scripts/generate_synthetic_formulas.py
python phase4/scripts/evaluate_formula_fixture.py
~~~

No external dataset or model weights are downloaded in this phase.

## Candidate technical component

### UniMERNet — candidate for isolated formula recognition

- Project: https://github.com/opendatalab/UniMERNet
- Focus: image-to-LaTeX mathematical expression recognition, including handwritten formula evaluation.
- Its README lists 6,332 handwritten-expression samples in UniMER-Test and describes a Chinese formula evaluation metric (CDM).
- Published model checkpoint sizes listed in the README: tiny 441 MB, small 773 MB, base 1.3 GB.
- The repository code is Apache-2.0, but the README does not establish a separate commercial license for every training/test image or checkpoint. Code license must not be treated as blanket dataset/model license.
- Decision: candidate only. Do not download weights or datasets until the dataset, model weights and dependencies have been individually rights-reviewed and CPU feasibility is checked.

## Dataset rights gate

| Candidate | Current finding | Decision |
|---|---|---|
| CASIA-HWDB / CASIA-onDo | Free academic research only; commercial use subject to charge and separate license | Blocked |
| CROHME | CC BY-NC-SA 3.0 | Blocked for commercial use |
| Google MathWriting | CC BY-NC-SA 4.0 | Blocked for commercial use |
| HME100K | Public project points to a download site but does not state a clear dataset license in the reviewed README | Hold; obtain written terms |
| UniMER-Test | 6,332 handwritten formula samples listed; separate dataset license not explicit in reviewed project README | Hold; obtain dataset-specific terms |
| DataTang 5,156 handwritten mathematical formula images | ModelScope card says Apache-2.0 metadata but also says copyright belongs to DataTang and identifies it as commercial data | Hold; require provider confirmation / written rights |
| DataTang 1,297 Chinese handwriting images | License metadata and copyright/commercial-use statements need clarification for the actual images and annotations | Hold |

No samples from these datasets may be copied to this public repository, Actions artifacts, or product test data until the actual data license and redistribution rights are confirmed. If commercial use requires payment, stop and ask for explicit approval; do not purchase.

## Evaluation design

For each isolated formula crop:
1. Preserve original crop and ground-truth LaTeX.
2. Record formula type: arithmetic, fraction, exponent, radical, equation, system, geometry notation.
3. Evaluate exact LaTeX match / expression rate.
4. Evaluate CDM where the implementation and terms are available.
5. Evaluate normalized edit distance as a secondary metric.
6. Compare mathematical equivalence only where safe symbolic parsing is unambiguous; do not count equivalent notation as OCR-identical.
7. Record crop detection and answer-question association separately.

For full answer pages:
- Evaluate formula-region detection and association with the correct question.
- Keep text OCR, formula OCR, mathematical interpretation and scoring as separate metrics.
- Require teacher review for ambiguous symbols, overwritten work, nonstandard notation and proof/geometry reasoning.

## Zero-cost execution policy

- First use the existing public standard GitHub-hosted CPU runner.
- No GPU, larger runner, self-hosted compute, paid API, paid trial, paid dataset, auto-upgrade or metered cloud resource.
- If the candidate cannot run within the free CPU environment or its resource requirements are unclear, stop and report.
- Do not download multi-hundred-megabyte weights until license and CPU feasibility review is complete.

## Status

Planning and rights screening only. No UniMERNet model inference, handwritten dataset download or genuine handwriting benchmark has been performed.
