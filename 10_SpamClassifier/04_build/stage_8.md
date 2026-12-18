# Stage 8 - The final test, the book and the defence (2 weeks)

## The final test - once

```bash
python evaluate.py
```

It loads the bundle and measures **the locked test part** against every target of the
proposal. Run it once, write down the numbers, and do not change the model after it.
If a target is missed, explain why - do not tune on the test part.

## The book - chapters and where the material is

| Chapter | Take it from |
|---|---|
| Introduction, the problem | your proposal, [`00_intro.md`](../01_theory/00_intro.md) |
| The data | stage 1 table |
| Cleaning and features | stages 2-3: the cleaning table, TF-IDF example, hand features |
| The algorithms | stages 4-5: NB and LogReg formulas, hand examples, sklearn check, gradient check |
| Results | stage 6 CV table, tuning table, threshold table, `evaluate.py`, the false alarms |
| System design | the proposal's diagrams + your real classes (`model/`, `server/`, `data_access/`, `presenter/`, `view/`) |
| Security | TLS, keys, limits, sha256 bundle, JSON only, SQL parameters |
| Testing | the list of test files and what each one checks; paste `python -m pytest -v` |
| User guide | screenshots of the three tabs and the two-machine steps |
| Summary and future | what worked, what did not, what you would add (Hebrew messages, e-mail data) |

## The defence

- Practise with [`05_defence/questions.md`](../05_defence/questions.md) - say the answers aloud.
- Be ready to change code live: "make the precision floor 0.99", "add 'congratulations' to
  the trigger words", "remove the pairs - what happens to F1?".
- Short demos that impress: the sklearn check, the gradient check, a changed bundle refused,
  a wrong verdict marked and the model retrained.

## Done when

- [ ] the book is submitted
- [ ] you answered every defence question without notes
