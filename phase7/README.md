# Phase 7A — OpenVINO Chinese handwriting OCR CPU smoke test

## Upstream project
- https://github.com/openvinotoolkit/open_model_zoo
- Official demo: demos/handwritten_text_recognition_demo/python
- Model: handwritten-simplified-chinese-recognition-0001
- Model card reports 75.31% label-level accuracy on a stated SCUT-EPT test subset; the subset excludes images wider than 2000px after resizing to height 96.
- Model uses a CNN feature extractor and CTC greedy decoding.
- Model input: grayscale NCHW [1,1,96,2000].
- FP16-INT8 weights: approximately 17.3 MB; CPU supported in Open Model Zoo device support.
- Code/model metadata license: Apache-2.0.

## What this run checks
- Downloads the official FP16-INT8 model and official SCUT-EPT character list.
- Runs the official model architecture through OpenVINO CPU.
- Uses two machine-rendered Chinese text lines to verify model loading, preprocessing, output dimensions and CTC decoding.

## Strict limitations
- Machine-rendered text is not handwriting. This is an inference smoke test only, not a handwriting accuracy benchmark.
- The model is line-level, not full answer-sheet recognition.
- Dataset rights for SCUT-EPT are separate from the model license; no SCUT-EPT images are downloaded or redistributed.
- No paid services, GPU, secrets, student data or external dataset are used.


## Verified CPU smoke result

- Successful run: https://github.com/wuhanicp/ai-exam-free-benchmark/actions/runs/52693491684
- 17,321,072-byte FP16-INT8 weights; CPU inference; 4,058 character vocabulary.
- Two synthetic machine-rendered Chinese lines were decoded exactly; mean inference 0.149 s per line.
- This is not real handwriting accuracy and must not be interpreted as such.
