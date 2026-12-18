# Stage 1 - The URL parser (2 weeks)

## Before you start

- Read [`00_intro.md`](../01_theory/00_intro.md) and [`01_url_parsing.md`](../01_theory/01_url_parsing.md)
- Run the first half of [`02_examples/01_parse_and_features.ipynb`](../02_examples/01_parse_and_features.ipynb)
- Exercises `ex01` - `ex03`
- Lesson [`18_url_features_entropy`](../../lessons/18_url_features_entropy/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `phishguard/ml/parser.py` | `split_once`, `is_ip`, `UrlParser.parse`, `registrable_domain` |

Step by step: [`06_solve/stage_1.md`](../06_solve/stage_1.md)

## Check

```bash
python -m pytest -v tests/test_parser.py
```

`test_same_host_as_urllib_on_real_urls` compares your host with Python's `urllib.parse` on 500
real URLs. Every failure there is a bug that would give the model wrong features.

## For your book

- The parts of a URL (the RFC 3986 picture) and the order of your splits.
- The table of trick URLs and the real host of each.
- Why split and not a regex (ReDoS).

## Done when

- [ ] 8 tests green
- [ ] you can find the real host of any URL the teacher writes on the board
