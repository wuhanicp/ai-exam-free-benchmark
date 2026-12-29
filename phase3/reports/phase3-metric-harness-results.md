# Phase 3 metric-harness execution report

Date: 2026-12-29

- Workflow: [Phase 3 Scoring Metric Harness](https://github.com/wuhanicp/ai-exam-free-benchmark/actions/runs/52571742327)
- Result: completed / success
- Runner: public standard `ubuntu-latest` CPU
- External services and model APIs: none
- Dependencies: Python standard library only
- Samples: 10 fully synthetic teacher-adjudicated scoring fixtures across five math question types

## Metric implementation smoke-test output

| Metric | Fixture output |
|---|---:|
| Exact score agreement | 50.00% |
| Mean absolute error | 0.70 points |
| Normalized MAE | 16.30 percentage points |
| Quadratic weighted kappa (normalized 0–100) | 0.6685 |

These values describe the deliberately mixed fixed fixture predictions, **not an AI grading model**. They only show that the metric script runs and produces expected metric fields. They are not evidence of grading quality, teacher agreement in deployment, or suitability for production.

## Scope and next gate

- Rubric schema and synthetic data fixture are in place.
- Metric script validates score ranges and reports overall and per-question results.
- Next step is to create a separately reviewed adjudication protocol and a larger synthetic answer set with evidence spans and criterion-level labels.
- A real AI grader must be evaluated on a rights-cleared dataset against independently double-scored teacher references, with disagreements adjudicated.
- AI scoring remains a suggestion; teacher confirmation and an audit trail are mandatory.
