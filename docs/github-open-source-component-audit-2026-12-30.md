# GitHub Open-Source Component Audit — 2026-12-30

## Decision rule
Do not design replacement algorithms before searching for reusable upstream code. For each phase, evaluate task fit, upstream activity, runnable inference/training code, code and model-weight licenses separately, dataset rights separately, CPU/free-runner feasibility, and evidence quality. Stars are a discovery signal, not proof of quality.

This review is based on public repository metadata and README/source inspection. No third-party code has been copied or executed as part of this audit.

## Executive summary

| Phase | Primary upstream candidate | Secondary/reference candidate | Decision |
|---|---|---|---|
| 6 — camera preprocessing | [ZZZHANG-jx/DocRes](https://github.com/ZZZHANG-jx/DocRes) for dewarping, deshadowing, deblurring and appearance restoration | [PINTO0309/doc-dewarping](https://github.com/PINTO0309/doc-dewarping); [munawaransary/deshscan](https://github.com/munawaransary/deshscan) | Test DocRes first; keep lightweight scanner as baseline |
| 5 — page layout and question segmentation | [PaddlePaddle/PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR): PP-StructureV3, PP-DocLayout family and PaddleOCR-VL | [HiLEx-DLA/HiLEx](https://github.com/HiLEx-DLA/HiLEx) annotation benchmark | PaddleOCR is the executable engine; HiLEx is a dataset/schema reference, not a Chinese K12 model |
| 7 — OCR, formula and handwriting | [PaddlePaddle/PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR); [opendatalab/UniMERNet](https://github.com/opendatalab/UniMERNet) | [openvinotoolkit/open_model_zoo](https://github.com/openvinotoolkit/open_model_zoo) Chinese handwriting model; [intel/handwritten-chinese-ocr-samples](https://github.com/intel/handwritten-chinese-ocr-samples) training reference | Keep UniMERNet; compare handwriting models on authorized/synthetic samples |
| 8 — answer/rubric mapping and scoring | No fully mature, zero-cost, production-ready repository verified | [GiffyCOOL/evaldesk](https://github.com/GiffyCOOL/evaldesk); [samsadar236/gradeops](https://github.com/samsadar236/gradeops) | Architecture references only; no hosted paid LLM calls |

## Phase 6 — camera preprocessing

### DocRes
- Repository: https://github.com/ZZZHANG-jx/DocRes
- Official implementation of CVPR 2024 document restoration work.
- Supports dewarping, deshadowing, appearance enhancement, deblurring, binarization and end-to-end restoration.
- Metadata at review time: 711 stars, 75 forks, last push 2025-08-03, MIT code license.
- Inference requires separately downloaded model weights (docres.pkl and MBD weights); README provides inference/evaluation entry points.
- Decision: best research-backed restoration candidate for a controlled CPU feasibility test. Model-weight license, download size, CPU runtime and dependency reproducibility must be checked before adoption.

### doc-dewarping
- Repository: https://github.com/PINTO0309/doc-dewarping
- Classical computer vision and numerical optimization; no learned weights required; MIT.
- Supports curved-page geometry and text-line/line-segment based surface estimation.
- Metadata: 14 stars and 3 commits at review time. Too small to call a mature production dependency.
- Decision: optional curved-page comparison baseline only.

### deshscan
- Repository: https://github.com/munawaransary/deshscan
- MIT; local OpenCV scanner, homography perspective correction, 1.9M-parameter neural shadow removal and classical fallback; README reports 7 tests.
- Metadata: 4 stars at review time; trained corner-segmentation and page dewarping remain on its roadmap.
- Decision: useful small reference implementation, not the main production dependency.

### Phase 6 conclusion
Do not make the current hand-written contour demo the production design. Benchmark DocRes against a lightweight scanner baseline on synthetic camera photos with tilt, perspective, shadow, blur and curved pages. Measure downstream OCR improvement, not only image appearance. Model weights need their own terms; they do not automatically inherit the code license.

## Phase 5 — document layout and question segmentation

### PaddleOCR
- Repository: https://github.com/PaddlePaddle/PaddleOCR
- Apache-2.0.
- Large, actively maintained upstream (95k+ stars at review time).
- Current README documents PP-StructureV3 for coordinate-rich structured output, PP-DocLayout layout detection, and PaddleOCR-VL-1.8 with PP-DocLayoutV4 and multi-page post-processing.
- Provides runnable inference pipelines and model families. It does not provide a ready-made Chinese K12 logical question segmentation model; question grouping and parent/child relations still need validation.
- Decision: primary layout/OCR foundation. Compare current PP-DocLayoutV3 with a supported newer pipeline only after pinning versions and confirming CPU memory/runtime.

### HiLEx
- Repository: https://github.com/HiLEx-DLA/HiLEx
- Dataset license: CC BY 4.0, attribution required.
- 1,965 question-paper pages from eight competitive exams; all source exams are English.
- Six hierarchical classes: Question_Paper_Area, Question_Answer_Block, Question_Block, Answer_Block, Instruction and Description.
- COCO and YOLO annotations; reported expert inter-annotator kappa above 0.90; benchmark reports Detectron2 around 94% mAP@50.
- Repository is mainly dataset, annotations and benchmark material; it is not a drop-in Chinese exam segmentation engine.
- Decision: use its hierarchy and evaluation design as a reference. Do not claim transfer to Chinese K12 without a separately annotated Chinese test set. Review source image redistribution/derivative terms before copying samples into another public repository.

### Phase 5 conclusion
Keep PaddleOCR as the execution engine, but change the benchmark target from OCR marker heuristics to model-generated region proposals plus hierarchical association. Evaluate parent question, subquestion, options, instructions, answer area and cross-page continuation separately. HiLEx is an annotation/reference resource, not proof that Chinese exam segmentation is solved.

## Phase 7 — per-question OCR, formula recognition and handwriting

### Printed Chinese text
Primary candidate: PaddleOCR PP-OCR family / PP-StructureV3. Existing Phase 1/2 CPU results are printed synthetic samples only; they do not prove handwriting recognition.

### Mathematical expressions
- Repository: https://github.com/opendatalab/UniMERNet
- Apache-2.0 code; tiny model is approximately 441 MB according to upstream README/model card.
- Official evaluation includes UniMER-Test handwritten expressions and CDM; Chinese formula evaluation support is documented.
- Existing project test: 32 synthetic formula crops; 31/32 formatting-normalized string matches, but strict exact LaTeX match was 11/32. This is not CDM or mathematical equivalence.
- Decision: keep as the formula recognition candidate; add official CDM-style evaluation where feasible and separately measure handwritten formula performance.

### Chinese handwriting
- Candidate: https://github.com/openvinotoolkit/open_model_zoo/tree/master/models/intel/handwritten-simplified-chinese-recognition-0001
- Model is line-level simplified Chinese handwriting recognition for SCUT-EPT; published OpenVINO model page reports 75.31% accuracy on its stated SCUT-EPT test subset. It is not a full answer-sheet page parser.
- Related training reference: https://github.com/intel/handwritten-chinese-ocr-samples. The repository is archived and says Intel no longer accepts patches. Its repository API metadata did not expose an SPDX license even though README text references Apache-2.0; verify exact LICENSE and model terms before copying.
- Candidate: https://github.com/chineseocr/trocr-chinese
- README reports Chinese handwriting results, but setup asks for GPU and model weights are distributed via external links; repository metadata does not show a license and the project has not been updated since 2023.
- Decision: OpenVINO HCTR is the first line-level CPU comparison candidate, subject to model/dataset license confirmation. Hold TrOCR-Chinese until code license, weight license, data rights and reproducible download are established.

### Dataset restrictions
Do not download or republish CASIA-HWDB/CASIA-onDo, CROHME or other datasets whose commercial/redistribution terms are incompatible or unresolved. Code/model licenses do not automatically grant rights to training images or pretrained weights. Until an authorized dataset is available, use generated synthetic samples for pipeline tests and label them synthetic; do not call them a handwriting accuracy benchmark.

## Phase 8 — question, answer and rubric matching

### EvalDesk
- Repository: https://github.com/GiffyCOOL/evaldesk
- MIT; 0 stars at review time; last push 2026-11-25.
- README describes page-level Chandra OCR, answer-to-question mapping using markers and Hungarian assignment, Qwen3-1.7B scoring, STS/NLI verification and review flags.
- README reports a benchmark on 12 handwritten booklets and correlation r=0.73; project-reported results, not independently reproduced here.
- Runtime: README says Chandra OCR 2 is about 10.6 GB and practical floor is a 16 GB GPU/T4. This conflicts with our free standard CPU-only GitHub Actions constraint.
- Decision: useful architecture and error-analysis reference; do not adopt its full runtime.

### GradeOps
- Repository: https://github.com/samsadar236/gradeops
- Small prototype; README default uses Gemini hosted OCR/LLM and optionally Qwen-VL on GPU. Requires a Google API key for the default path.
- Decision: human-review dashboard, rubric builder and audit-log patterns may be studied; hosted provider path is not allowed under the no-cost constraint.

### Phase 8 conclusion
No reviewed repository met all of: mature upstream, reproducible offline CPU inference, Chinese K12 fit, explicit model/data rights, and independently verified grading quality. Continue using the existing deterministic rubric/teacher-adjudication harness while borrowing auditable mapping, uncertainty routing, versioned rubrics, claim-level evidence and human override patterns. Do not auto-finalize student scores.

## Required next tests before integration
1. Phase 6: run DocRes inference on a small synthetic distortion suite; verify model-weight license, download size, CPU memory and latency. Compare downstream OCR, not just image appearance.
2. Phase 5: run PP-DocLayout/PP-Structure on 100+ synthetic Chinese exam pages; add question hierarchy and cross-page cases. Use HiLEx as schema/benchmark reference unless image rights and English-to-Chinese transfer are explicitly addressed.
3. Phase 7: compare PP-OCR handwriting-capable model, OpenVINO HCTR and UniMERNet tiny on isolated line/formula crops. Use separate text CER/WER and formula CDM metrics.
4. Phase 8: reproduce answer mapping and rubric evidence checks with synthetic teacher-adjudicated examples; record mapping precision/recall, MAE, QWK, evidence traceability and teacher override rate.
5. Only merge a component into the private product repository after license, model weights, dataset rights, CPU cost and quality gates pass.

## Cost and privacy boundary
- Public benchmark repository only; synthetic data only.
- GitHub-hosted standard ubuntu-latest CPU runner only.
- No GPU/larger runner, hosted paid API, cloud upgrade, payment method, secrets, credentials or student data.
- If an upstream candidate cannot run within the free CPU runner, record the limitation; do not upgrade resources.
- The private product repository remains unchanged by this audit.


## Execution update — 2026-12-30

### Phase 6 selection revised: UVDoc is the first executable candidate
- Official model card: https://huggingface.co/PaddlePaddle/UVDoc
- ONNX variant: https://huggingface.co/PaddlePaddle/UVDoc_onnx
- Both model cards declare Apache-2.0; ONNX checkpoint is 31.7 MB.
- PaddleOCR official module: TextImageUnwarping(model_name="UVDoc"); documented CPU path.
- The official PaddleOCR docs list UVDoc at 30.3 MB and report 869.82 ms CPU inference in the documented benchmark's high-performance CPU mode (Intel Xeon Gold 6271C, 8 threads); this is upstream-reported, not our measurement.
- This is a better first free-CPU test candidate than DocRes. DocRes remains held because its official repository's CUDA-era torch 1.11 requirements are awkward on the current runner and its OneDrive checkpoint links do not separately establish weight terms.
- New workflow: .github/workflows/phase6-uvdoc-cpu.yml; script: phase6/scripts/run_uvdoc_cpu_benchmark.py.

### Phase 5: PP-DocLayoutV4 added to the comparison
- PaddleOCR 3.8 documentation supports standalone PP-DocLayoutV4 and states that it predicts element classes, quadrilateral boundaries, reading order and page deformation.
- The full PaddleOCR-VL-1.8 stack still has a GPU requirement for its VLM server; this benchmark intentionally tests the standalone layout model only on CPU, not the entire VLM pipeline.
- New workflow: .github/workflows/phase5-ppdoclayoutv4-cpu.yml; script: phase5/scripts/run_ppdoclayoutv4_comparison.py.
- The previous Phase 5 run was a CI success but the benchmark report had 0/63 question markers. Root cause: the Python raw regex was double-escaped and matched literal backslashes rather than whitespace/digits. The new script corrects the expression and records raw OCR line text/coordinates. It also infers columns from OCR geometry rather than reading the ground-truth layout label as input.

### Current run status at update time
- Phase 6 UVDoc run: 52692602589, in progress.
- Phase 5 PP-DocLayoutV3/V4 comparison: 52692607267, queued/in progress.
- No inference result is claimed until the uploaded reports are inspected.


## New execution findings — 2026-12-30

### Phase 6B UVDoc first CPU inference completed successfully
- Run: https://github.com/wuhanicp/ai-exam-free-benchmark/actions/runs/52692602589
- CPU inference and artifact upload succeeded using PaddleOCR 3.8.0 / PaddlePaddle 3.2.1.
- One 1500x1800 synthetic perspective exam page was rectified; the output image is visibly deskewed/flattened to a near-frontal page.
- The first report measured 25.481 s across model initialization, inference and saving; this is not pure model latency.
- Downstream OCR CER stayed at 0.3625 before/after; all four key phrases were recognized both times. The fixture was too easy for PaddleOCR, so no measurable OCR improvement can be claimed.
- Important artifact issue found: PaddleOCR result.save_to_json() serializes the full pixel array and expanded to about 234 MB. Script has been fixed to save only the image and to report initialization, inference and image-save timings separately. A clean rerun is in progress.
- This remains a single synthetic case, not a real camera-scanning acceptance test.

### Phase 7A OpenVINO Chinese handwriting OCR smoke test
- Official Open Model Zoo model is Apache-2.0 per repository/model metadata; official FP16-INT8 weights are approximately 17.3 MB and CPU-supported.
- Official model is line-level, expects grayscale [1,1,96,2000], decodes with CTC and was trained/evaluated on SCUT-EPT; README reports 75.31% label-level accuracy on a restricted SCUT-EPT test subset. This number is upstream-reported and not reproduced here.
- Initial workflow failed at the OpenVINO inference call because the script passed an Output port object as a dictionary key; logs identified the precise API type mismatch. The script now passes the input tensor name, matching the OpenVINO API's accepted input mapping.
- Corrected rerun: https://github.com/wuhanicp/ai-exam-free-benchmark/actions/runs/52693491684 (in progress at time of report).
- Test inputs are synthetic machine-rendered Chinese lines, not handwriting. This only tests loading, preprocessing, inference and CTC decoding; it is not an accuracy benchmark. No SCUT-EPT image data is downloaded.

### Phase 5B PP-DocLayout V3/V4
- Run: https://github.com/wuhanicp/ai-exam-free-benchmark/actions/runs/52692607267
- CPU dependencies and synthetic fixture generation completed; V3/V4 model comparison was still executing at time of report. No result is claimed yet.

## Additional verified execution results — 2026-12-30

### Phase 5B PP-DocLayoutV3/V4 first comparison
- Run: https://github.com/wuhanicp/ai-exam-free-benchmark/actions/runs/52692607267 — CI success.
- 12 synthetic pages / 63 GT questions. V3 CPU layout inference total: 28.215 s; V4: 18.354 s (about 35% lower elapsed time in this small run; not a statistically controlled performance claim).
- Both models returned generic layout elements; V4 per-page element counts varied versus V3. They do not emit logical question IDs.
- Combined OCR/marker segmentation still scored 0 precision/recall/F1 and 0 crop IoU in this first comparison. Inspection of raw OCR coordinates showed the first marker on a page was excluded by a y>150 filter; parenthesis OCR variants and missing-number handling were also too strict.
- Corrective commit: 67b03eefe9060dff5ea873e09001e4162c4f06ef lowers the header cutoff, accepts OCR variants such as 7) and permits a bounded forward skip when an earlier question marker is missed. New comparison and full Phase 5 regression runs are queued/running; do not treat the first comparison as passing.

### Phase 7A OpenVINO CPU smoke test passed
- Corrected run: https://github.com/wuhanicp/ai-exam-free-benchmark/actions/runs/52693491684 — completed/success.
- Official Open Model Zoo FP16-INT8 model (17,321,072 bytes), CPU inference, 4,058-character vocabulary.
- Two synthetic machine-rendered Chinese lines were decoded exactly; mean CPU inference 0.149 s per line.
- This validates model loading, preprocessing, inference and CTC decoding only. It is not handwritten-answer accuracy; no SCUT-EPT images were used.

### Phase 8A synthetic question-answer-rubric association passed
- Run: https://github.com/wuhanicp/ai-exam-free-benchmark/actions/runs/52693716795 — completed/success.
- Uses SciPy 1.15.2 scipy.optimize.linear_sum_assignment for one-to-one Hungarian matching.
- 3 cases / 10 questions / 9 expected associations, including two columns, shuffled detection order, one missing answer region and one unrelated noise region.
- TP=9, FP=0, FN=0; synthetic association precision/recall/F1 all 1.0; standard-answer/rubric reference presence 100%.
- This only verifies the assignment mechanism on hand-authored synthetic boxes. Geometry scores are fixtures; it does not validate OCR boxes, semantic answer correctness or grading quality.

### Current reruns
- Phase 6 UVDoc after removing pixel-array JSON serialization: run 52693438230, in progress at last status check.
- Phase 5 updated question segmentation and V3/V4 comparison: runs 52693822039 and 52693821975, pending/queued at last status check.
- Phase 8 harness remains green; no production merge has been made.

### Latest Phase 5 correction and active reruns
- Further raw OCR inspection found marker (1) is detected but marker (7) can be emitted as 7), and the prior regex required an opening parenthesis. The marker cutoff also excluded question markers near the top of a page.
- Final correction commit: 94ffd2aea97394dda17ff4de4acdf9fbcf9a0533. Parent marker regex now tolerates a missing opening parenthesis; OCR y cutoff is 70 px; the sequence matcher allows a bounded forward skip for missed earlier markers while rejecting subquestion numbering lower than the next expected parent number.
- New runs: Phase 5 segmentation 52693992125 and V3/V4 comparison 52693992113. Both had generated fixtures successfully; CPU dependency installation was still in progress at last check.
- Phase 6 clean UVDoc rerun 52693438230 completed/success. It now reports model init 25.417 s, pure inference 1.242 s, image save 0.102 s; report artifact contains only a small JSON and a ~280 KB output image.
