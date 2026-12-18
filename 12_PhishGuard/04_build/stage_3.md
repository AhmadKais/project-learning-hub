# Stage 3 - The 18 features and the scaler (2 weeks)

## Before you start

- Read [`03_features.md`](../01_theory/03_features.md)
- Run [`02_examples/01_parse_and_features.ipynb`](../02_examples/01_parse_and_features.ipynb) and the
  histograms in [`02_data_and_domain_split.ipynb`](../02_examples/02_data_and_domain_split.ipynb)
- Exercises `ex04`, `ex05`, `ex07`
- Lesson [`02_feature_scaling`](../../lessons/02_feature_scaling/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `phishguard/ml/features.py` | `entropy`, `NumSubdomains.compute`, `HasAtSign.compute` |
| `phishguard/ml/features_text.py` | `HasSuspiciousWord`, `BrandInPathNotHost`, `TldIsRare`, `CharEntropy`, `LongestToken` (`compute`) |
| `phishguard/ml/extractor.py` | `FeatureExtractor.extract` |
| `phishguard/ml/scaler.py` | `Scaler.fit`, `Scaler.transform` |

The other features are already written - read them first, they show the pattern.

Step by step: [`06_solve/stage_3.md`](../06_solve/stage_3.md)

## Check

```bash
python -m pytest -v tests/test_features.py
```

## For your book

- The table of the 18 features: why an attacker causes each one, and the mean in each class.
- The 18 histograms and the correlation matrix (notebook 02). Which hypotheses failed?
  (num_hyphens is HIGHER in the real URLs of this data; vowel_ratio hardly separates.)
- Entropy by hand for two hosts.
- Template Method and Open/Closed: adding a feature is one class and one line.

## Done when

- [ ] 17 tests green (stages 1-3)
