# Stage 7 - The project book and the defence (2 weeks)

## The book - chapters and where the material is

| Chapter | Take it from |
|---|---|
| Introduction, the problem | your proposal sections 1-2, [`00_intro.md`](../01_theory/00_intro.md) |
| The data and the leak | stage 1 report |
| Features and the split | stage 2 tables |
| The algorithms | stages 3-4: formulas, hand examples, gradient check |
| Results | stage 5 tables, curves, cost chart, per-hotel AUC |
| System design | the proposal's diagrams + your real classes (`ml/`, `server/`, `data_access/`, `views/`, `controllers/`) |
| Security | TLS, bcrypt, lock, sha256, `check_booking`, SQL parameters |
| Testing | the list of test files and what each one checks; run `python -m pytest -v` and paste the summary |
| User guide | screenshots of the three screens and the two-machine steps |
| Summary and future | what worked, what did not, what you would add (No-Show model, retraining every quarter) |

Write the results honestly: the time-split numbers, not the random ones.

## The defence

- Practise with [`05_defence/questions.md`](../05_defence/questions.md) - say the answers aloud.
- Be ready to change code live: for example "make the threshold prices 100 and 100" or
  "add `children > 0` as a reason text".
- Bring the gradient check, the leak demo and the bundle-tamper demo - they are short and
  impressive.

## Done when

- [ ] the book is submitted
- [ ] you answered every defence question without notes
