# Phase 8A — Question, answer-region and rubric association harness

## Upstream algorithm
- SciPy: https://github.com/scipy/scipy
- Uses the established `scipy.optimize.linear_sum_assignment` implementation of the Hungarian assignment algorithm.
- The benchmark uses one-to-one global assignment with explicit dummy unmatched slots.

## Test coverage
- Single-column question-to-answer region matching.
- Two-column page with shuffled answer-region detection order.
- Missing answer region and unrelated noise region.
- Presence of standard-answer and rubric references for every synthetic question.

## Limitations
- Geometry compatibility weights are synthetic benchmark fixtures, not a learned model.
- All boxes and associations are synthetic.
- This validates deterministic association mechanics, not OCR, answer extraction, semantic correctness or scoring quality.
- Real deployment must preserve parent/child question hierarchy, page references, rubric versions, teacher overrides and review flags.
- No paid LLM/API, GPU or student data.
