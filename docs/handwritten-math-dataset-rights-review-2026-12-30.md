# Handwritten mathematics dataset and model rights review

Date: 2026-12-30

This review is a screening record, not legal advice. It is deliberately conservative: a repository's code license does not automatically license datasets, model weights, fonts, or third-party images.

## Findings

1. **CASIA-HWDB / CASIA-onDo — blocked.** CASIA's official terms allow free academic research use under agreement and state that commercial use is subject to charge and requires a separate license. No download or use in this benchmark.
   - https://nlpr.ia.ac.cn/databases/handwriting/Application_form.html
   - https://nlpr.ia.ac.cn/databases/CASIA-onDo/index.html

2. **CROHME — blocked for commercial use.** The reviewed CROHME-2014 release states CC BY-NC-SA 3.0. The 2016 competition release also states CC BY-NC-SA 3.0.
   - https://tc11.cvc.uab.es/datasets/CROHME-2014_2
   - https://tc11.cvc.uab.es/datasets/ICFHR-CROHME-2016_1

3. **Google MathWriting — blocked for commercial use under the stated license.** Google describes the dataset as CC BY-NC-SA 4.0. The repository code is Apache-2.0, but that does not change the dataset license.
   - https://github.com/google-research/google-research/blob/master/mathwriting/README.md

4. **HME100K — hold.** The HME100K project README links to an external download site but does not state a clear dataset license in the reviewed page. Obtain provider terms before use.
   - https://github.com/Phymond/HME100K

5. **UniMERNet / UniMER-Test — hold; technically relevant.** The project describes UniMER-Test with 6,332 handwritten-expression samples and reports formula recognition metrics including CDM. The repository lists code under Apache-2.0 and model checkpoint sizes of 441 MB (tiny), 773 MB (small), and 1.3 GB (base). The reviewed README does not establish a separate license for all dataset contents or model weights. Do not infer dataset rights from the code license.
   - https://github.com/opendatalab/UniMERNet

6. **DataTang 5,156 handwritten mathematical formula OCR data — hold.** ModelScope metadata shows Apache License 2.0 but the dataset card also says copyright belongs to DataTang and identifies it as commercial data. Obtain authoritative confirmation that image and annotation rights, product evaluation, and redistribution in CI artifacts are covered.
   - https://www.modelscope.cn/datasets/DatatangBeijing/5156Images-MathematicalFormulaHandwritingOCRData/summary

7. **DataTang 1,297 Chinese handwriting OCR data — hold.** The license metadata and provider copyright/commercial-use statements need clarification for the actual image and annotation rights.
   - https://www.modelscope.cn/datasets/DatatangBeijing/1297Images-ChineseHandwritingOCRData/summary

## Decision

There is currently no genuine handwritten Chinese mathematics dataset approved for this public commercial-product benchmark at zero cost. Continue with synthetic fixtures only while seeking explicit, no-cost commercial rights. If permission requires payment, stop and ask the owner before incurring any cost.
