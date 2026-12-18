# 01 · The data and a fair split

## Words you need

| Word | Meaning |
|---|---|
| dataset | the 5,574 labelled SMS of the UCI SMS Spam Collection (CC BY 4.0) |
| duplicate | the same text twice - 403 of them in this file |
| stratified | every part keeps the same share of spam as the whole |
| validation part | used to choose settings (threshold, alpha) |
| test part | locked until the end; used once for the final numbers |
| seed | a fixed number for the random generator, so the split is the same every run |

## The file

```
ham	Go until jurong point, crazy.. Available only in bugis n great world la e buffet...
spam	Free entry in 2 a wkly comp to win FA Cup final tkts 21st May 2005. Text FA to 87121...
```

One message per line: the label, a TAB, the text. After removing duplicates: **5,171 messages,
653 spam (12.6%)**.

## Why remove duplicates?

Spam is often sent many times with the same text. If one copy lands in train and one in test,
the model "remembers" the answer, and the test result is too good. This is **leakage**.
`overlap(texts, train, test)` must be 0, and `train_bundle` refuses to continue otherwise.

## Why stratified?

With 12.6% spam, a random split can give 10% spam in one part and 15% in another. Then the
parts are not comparable. Stratified split shuffles the ham and the spam **separately** and
cuts each at 70% and 85%:

| | ham | spam | spam share |
|---|---|---|---|
| all | 4,518 | 653 | 12.6% |
| train (70%) | 3,162 | 457 | 12.6% |
| validation (15%) | 678 | 98 | 12.6% |
| test (15%) | 678 | 98 | 12.6% |

## Three parts, three jobs

| Part | Used for | Never used for |
|---|---|---|
| train | learning the vocabulary, the idf, the model weights | choosing settings |
| validation | early stopping, choosing the threshold | the final result |
| test | the final result, ONCE (`evaluate.py`) | anything else |

5-fold cross-validation (chapter 06) uses train + validation only.

## In real life

Spam changes every month. A real filter is retrained often - that is why the app has the
"Retrain with feedback" tab: the users' corrections become new training data.

## Common mistakes

- Fitting the vocabulary on all the data and then splitting - the test words leak in.
- Looking at the test result, changing something, and looking again. Then it is not a test.
- Forgetting the seed: every run gives other numbers and you cannot compare.
