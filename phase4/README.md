# Phase 4 — Mathematical formula recognition and answer-region matching

## Purpose

Phase 4 separates formula recognition from general page OCR. Finding characters in a formula does not prove that mathematical structure was reconstructed correctly.

## Phase 4A — synthetic printed formula fixture

The generator creates 32 formula crops across eight question groups covering quadratic equations, factorization, fractions, radicals, exponents, linear equations, systems, inequalities and geometry, plus one composite answer page. The manifest records formula ID, question ID, formula type, LaTeX, crop path, page ID and bounding box.

The manifest also contains eight synthetic question-region boxes. The validator checks that every formula crop center belongs to exactly one question region and that the region's question ID matches the formula annotation. It also checks files, page bounds, duplicate IDs and metric implementations (Levenshtein distance, normalized edit similarity and box IoU).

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

## Phase 4B — UniMERNet tiny genuine CPU inference

- Initial 8-case run: https://github.com/wuhanicp/ai-exam-free-benchmark/actions/runs/52582091961 — success; all workflow steps completed, including model load and inference.
- Expanded 32-case initial run: https://github.com/wuhanicp/ai-exam-free-benchmark/actions/runs/52686993439 — success; all 32 model inferences completed.
- Final 32-case run with formatting-normalized comparison: https://github.com/wuhanicp/ai-exam-free-benchmark/actions/runs/52687876473 — success; all 32 model inferences and normalizer regression assertions passed.
- Model: `wanderkid/unimernet_tiny`, CPU-only PyTorch 2.2.2.
- Dataset: 32 synthetic printed formula crops across eight question groups; no handwriting samples.
- Strict exact LaTeX match after whitespace normalization: **11/32 (34.375%)**.
- Formatting-normalized exact string match after selected spacing/style/wrapper normalization: **31/32 (96.875%)**.
- Mean strict character edit similarity: **81.272%**; mean formatting-normalized edit similarity: **99.479%**.
- Mean per-crop inference time: **0.4146 seconds**.
- Report artifact: `phase4b-unimernet-tiny-cpu-report`, 2,031 bytes, one-day retention.
- Formatting-normalized exact matches by type: quadratic 4/4; factorization 4/4; fractions 4/4; radicals 4/4; exponents 4/4; linear equations 3/4; systems 4/4; inequalities 2/2; geometry 2/2.
- The single remaining mismatch is F023: reference `4x-7=9`, prediction `4X-7=9` (uppercase/lowercase variable distinction).

A second evaluation layer distinguishes harmless LaTeX formatting differences from strict string mismatch. It removes selected spacing/style commands, unwraps simple array wrappers, normalizes single-token exponent braces, and removes narrowly defined redundant braces around simple fractions and radicals. Regression assertions validate the normalizer before model inference. The final run reports both strict and formatting-normalized exact-match rates. The formatting-normalized result is still a **string comparison**, not mathematical equivalence and not the official CDM metric.

The 32-case run establishes CPU execution and exposes formula-type weaknesses, but it remains a small synthetic printed-formula smoke test. It does not validate handwriting recognition, real answer-sheet region detection, mathematical correctness, or grading quality. The upstream CDM implementation documents dependencies including Node.js, ImageMagick 7 and TeX Live; the full environment is heavier than this smoke test, so no CDM installation has been attempted.
## Zero-cost execution policy

- First use the existing public standard GitHub-hosted CPU runner.
- No GPU, larger runner, self-hosted compute, paid API, paid trial, paid dataset, auto-upgrade or metered cloud resource.
- If the candidate cannot run within the free CPU environment or its resource requirements are unclear, stop and report.
- Do not download multi-hundred-megabyte weights until license and CPU feasibility review is complete.

## Status

- Phase 4A expanded synthetic fixture generation and annotation validation: passed (32 formulas, 8 question regions).
- Phase 4B UniMERNet tiny CPU inference: expanded 32-case regression passed; 32/32 inferences completed, 11/32 strict exact matches.
- Phase 4B formatting-normalized evaluation: passed; 31/32 formatting-normalized exact matches (96.875%), with one case-sensitive variable mismatch.
- No handwritten dataset download or genuine handwriting benchmark has been performed.
- Formula recognition is not yet approved for production integration; further evaluation and teacher-review safeguards are required.
