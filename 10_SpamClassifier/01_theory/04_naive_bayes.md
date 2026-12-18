# 04 · Naive Bayes by hand

## Words you need

| Word | Meaning |
|---|---|
| prior P(spam) | the share of spam before reading the message (12.6%) |
| likelihood P(word \| spam) | how likely the word is inside spam |
| naive | we pretend the words are independent of each other - wrong, but it works |
| Laplace smoothing (alpha) | add alpha to every count, so no word has probability 0 |
| log space | add logs instead of multiplying probabilities |
| log-odds of a word | log P(word \| spam) - log P(word \| ham): + = spam word |

## The idea

Bayes' rule says P(spam | message) is proportional to P(spam) × P(message | spam).
"Naive": P(message | spam) = P(word1 | spam) × P(word2 | spam) × ...

Do the same for ham and compare.

## By hand

Vocabulary of 4 words. Counts in the training messages:

| | free | win | lunch | meet | total |
|---|---|---|---|---|---|
| spam | 3 | 2 | 0 | 0 | 5 |
| ham | 1 | 0 | 2 | 3 | 6 |

With alpha = 1 add 1 to every count (total + 4):

| | free | win | lunch | meet |
|---|---|---|---|---|
| P(w \| spam) | 4/9 = 0.444 | 3/9 = 0.333 | 1/9 = 0.111 | 1/9 = 0.111 |
| P(w \| ham) | 2/10 = 0.200 | 1/10 = 0.100 | 3/10 = 0.300 | 4/10 = 0.400 |

Without alpha, P(win | ham) = 0, and ONE word "win" in a ham message makes P(ham) = 0 for
ever. Laplace fixes that.

New message: `free win`. Priors 0.5 / 0.5.

    spam: log 0.5 + log 0.444 + log 0.333 = -2.603
    ham:  log 0.5 + log 0.200 + log 0.100 = -4.605
    P(spam) = sigmoid(-2.603 - (-4.605)) = sigmoid(2.002) = 0.881

## Why logs?

A long message has hundreds of words. 0.01 multiplied 300 times is 10^-600 - Python gives
`0.0` (underflow), for spam AND for ham, and we cannot compare. The sum of the logs is
-1381.6 - a normal number. `test_long_message_no_underflow` checks this.

## With TF-IDF instead of counts

Our X holds TF-IDF numbers, not counts. Multinomial NB works the same way - the "counts" are
the sums of the TF-IDF values. sklearn's `MultinomialNB` does exactly this, and
`test_same_as_sklearn` checks that our numbers match it within 1e-9.

## In code - the whole model is 4 lines

```python
counts = np.vstack([X[y == c].sum(axis=0) for c in (0, 1)]) + alpha
log_prob = np.log(counts / counts.sum(axis=1, keepdims=True))
scores = X @ log_prob.T + log_prior              # one column per class
p_spam = sigmoid(scores[:, 1] - scores[:, 0])
```

## The explanation

The weight of a word = its log-odds. In a message, contribution = TF-IDF value × log-odds.
The 5 biggest contributions are the "reasons" the app shows.

## Choosing alpha

Small alpha trusts the counts more; big alpha flattens them. Our grid search found
alpha = 0.1 best (F1 0.936); alpha = 1 gave only 0.846 with 5,000 words - with TF-IDF
values (small numbers) alpha = 1 is a very big push toward "every word is equal".

## Common mistakes

- Multiplying probabilities instead of adding logs.
- Forgetting the prior.
- alpha = 0 ("it is more exact") - one unseen word breaks everything.
