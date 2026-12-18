# Stage 8 - The final test, security, the book (2 weeks)

## The final test - once

```bash
python evaluate.py
```

It opens the test part (domains the model never saw), measures both models against the targets
of the proposal, saves the numbers in `training_runs`, and compares your logistic regression
with scikit-learn's. Run it once and do not change the model after it. A missed target is
explained, not tuned away.

## The book - chapters and where the material is

| Chapter | Take it from |
|---|---|
| Introduction, the problem | your proposal, [`00_intro.md`](../01_theory/00_intro.md) |
| URLs and the parser | stage 1: the trick table |
| The data | stage 2: the dataset decision, the split by domain |
| The features | stage 3: the table, histograms, correlation, failed hypotheses |
| The algorithms | stages 4-5: formulas, hand examples, gradient check, Gini, callbacks |
| Results | tuning tables, PR curve, `evaluate.py`, mean ± std over 5 splits, the false alarms |
| System design | the proposal's diagrams + your real classes |
| Security | never visiting, limits, ReDoS, TLS, keys, sha256, contract, SQL parameters |
| Testing | the list of test files; paste `python -m pytest -v` |
| User guide | screenshots and the two-machine steps |
| Summary and future | whitelist for false alarms on real login pages, brand similarity, WHOIS age |

## The defence

- Practise with [`05_defence/questions.md`](../05_defence/questions.md) - say the answers aloud.
- Be ready to change code live: "make the precision floor 0.95", "add 'wallet' to the lure
  words", "add a feature: the number of `=` signs".
- Short demos: the `@` trick in the parser, the gradient check, a changed model refused, a false
  alarm marked wrong and found by the wrong-features query.

## Done when

- [ ] the book is submitted
- [ ] you answered every defence question without notes
