# Stage 2 - Clean the message and cut it into words (2 weeks)

## Before you start

- Read [`02_text_to_tokens.md`](../01_theory/02_text_to_tokens.md)
- Exercises `ex03` - `ex06`
- Lesson [`06_text_preprocessing`](../../lessons/06_text_preprocessing/LESSON.md)
- Python `re`: try every pattern of `model/email_parser.py` on 5 real messages in a notebook

## What you write

| File | Functions |
|---|---|
| `model/email_parser.py` | `split_headers`, `parse` |
| `model/tokenizer.py` | `Tokenizer.words`, `Tokenizer.tokens` |
| `model/hand_features.py` | `DigitRatio.compute`, `TriggerWordCount.compute`, `UniqueWordRatio.compute` |

The other four hand features are already written - read them first, they show the pattern.

Step by step: [`06_solve/stage_2.md`](../06_solve/stage_2.md)

## Check

```bash
python -m pytest -v tests/test_parser.py tests/test_tokenizer.py
```

`test_caps_measured_before_lowercase` is the trap from the proposal: if it fails you
lowercase too early.

## For your book

- The cleaning steps as a table with one real message going through them.
- The special tokens (URLTOKEN, MONEYTOKEN, PHONETOKEN) and why they help.
- The 7 hand features and their mean in spam and in ham (see the theory page).
- Template Method: `Feature.value()` calls `compute()`; a diagram of the 7 subclasses.

## Done when

- [ ] 13 tests green (stages 1-2)
- [ ] you can show what `tokens()` gives for a message the teacher writes on the board
