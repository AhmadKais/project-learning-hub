# 02 · The data and the split by domain

## Words you need

| Word | Meaning |
|---|---|
| dataset | 11,430 labelled URLs, half phishing (Hannousse & Yahiouche 2021, CC BY 4.0) |
| leakage | information from the test part gets into training - the result is a lie |
| split by domain | all the URLs of one site go to the same part |
| sanity query | an SQL query that must return zero rows |

## The dataset

`data/phishing_urls.csv`: two columns `URL,Label` (good / bad). After cleaning:
**11,429 URLs, 6,502 different domains, 50% phishing**. The URLs are full addresses with
`http://` or `https://`, and both classes contain short homepages and long deep links - so the
model cannot learn "long = phishing" from the way the data was collected.

The proposal planned about 50,000 URLs. The big free file on Kaggle has 549,000, but 99.98% of
them have no `http://` at all, so `uses_https`, `has_port` and the `@` trick would be
meaningless, and its licence is unclear. A smaller, clean, licensed dataset is better -
write this decision in the book.

## Why split by domain?

One phishing kit makes hundreds of URLs on the same domain:

```
http://secure-login.evil.ru/a1   bad
http://secure-login.evil.ru/b7   bad
...
```

If some go to train and some to test, the model only needs to remember "evil.ru is bad". The
test then measures memory, not detection. Split by **domain**:

1. list the domains (sorted), shuffle them with the seed
2. 70% of the domains -> train, 15% -> validation, 15% -> test
3. every URL follows its domain

| Part | URLs | Phishing |
|---|---|---|
| train | 8,399 | 50% |
| validation | 1,506 | 51% |
| test | 1,524 | 50% |

The sizes are not exactly 70/15/15 because domains have different numbers of URLs.

## The sanity query

```sql
SELECT registrable_domain, COUNT(DISTINCT split) AS splits
FROM dataset_urls WHERE split IN ('train', 'test')
GROUP BY registrable_domain HAVING splits > 1;     -- must return 0 rows
```

`train.py` saves the split in `dataset_urls` and runs it every time.

## A noisy measurement

With the domain split, the test result depends on WHICH domains landed in test. Over 5 seeds
the logistic AUC is 0.849 ± 0.026. So one number like "0.855" is only one draw - report the
mean ± std too.

## Common mistakes

- `train_test_split` on the rows.
- Computing the scaler's mean on all the data.
- Looking at the test part, changing something, and looking again.
