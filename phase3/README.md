# Phase 3 — Mathematics scoring and teacher adjudication harness

## Purpose

This phase establishes the evaluation contract for mathematics scoring. It does **not** claim to have built or validated an AI grader. The fixture predictions are fixed synthetic values used only to test the metric implementation.

## Included fixtures

- `testdata/rubrics.json`: criterion-level scoring rules for five junior-high mathematics question types.
- `testdata/teacher_adjudicated_samples.json`: ten synthetic answer/score pairs with teacher-adjudicated reference scores, suggested-score fixtures and evidence descriptions.
- `scripts/evaluate_scoring.py`: computes exact score agreement, mean absolute error in points, normalized mean absolute error, and quadratic weighted Cohen's kappa on normalized 0–100 scores.

## Required production data contract

Every scored response must retain:
1. question ID and rubric version;
2. maximum score and criterion-level maximum points;
3. suggested points per criterion;
4. evidence span(s) from the student's answer supporting each criterion;
5. uncertainty / abstention reason;
6. teacher final score, reviewer ID (stored privately), review timestamp and override reason.

The public benchmark must never contain names, school identifiers, student IDs, real student scripts or other personal data. Use only fully synthetic fixtures or datasets with verified rights.

## Metric definitions

- Exact score agreement: share of responses where suggested raw points equal the adjudicated teacher score.
- MAE (points): average absolute raw-point difference.
- Normalized MAE: average absolute percentage-point difference after dividing each score by that question's maximum.
- Quadratic weighted kappa: agreement on normalized scores rounded to integer 0–100, with quadratic disagreement weights.

The small fixture is a software test, not a statistically meaningful quality estimate. Report metrics by question type and score band on a larger adjudicated set before any product decision.

## Human-in-the-loop policy

AI output is a suggestion only. Any low-confidence answer, missing evidence, ambiguous handwriting, nonstandard valid solution, proof or geometry reasoning, and any score-changing uncertainty must be routed to teacher review. Teachers can override criterion marks and final scores; preserve the original suggestion and audit trail.

## Current status

- Rubric schema: drafted with synthetic examples.
- Metric harness: implementation included; validate it with the public CPU workflow before relying on it.
- AI grading model: not run or evaluated in this phase.


## Latest execution

**Metric harness smoke test: PASS** — [Run #3](https://github.com/wuhanicp/ai-exam-free-benchmark/actions/runs/52571742327). The ten synthetic fixtures produced 50% exact agreement, 0.70-point MAE, 16.30 percentage-point normalized MAE and 0.6685 quadratic weighted kappa. These are fixture outputs only; no AI grader was run and no grading-quality conclusion can be drawn. See [execution report](reports/phase3-metric-harness-results.md).
