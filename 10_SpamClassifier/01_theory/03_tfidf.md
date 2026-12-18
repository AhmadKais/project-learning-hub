# 03 · TF-IDF: words become numbers

## Words you need

| Word | Meaning |
|---|---|
| vocabulary | the tokens the model knows - the 2,000 that appear in the most training messages |
| df (document frequency) | in how many messages a token appears |
| tf (term frequency) | how many times the token is in THIS message / number of tokens |
| idf | how rare the token is: log(N / (1 + df)) + 1 |
| L2 normalise | divide the vector by its length so it has length 1 |
| sparse matrix | a matrix that stores only the non-zero numbers (scipy `csr_matrix`) |

## Why not just count?

"lunch" appears in many messages - it tells us little. "prize" is rare - when it appears it
tells a lot. idf gives rare tokens a bigger number.

## By hand

Four training messages (after tokenizing):

| # | tokens |
|---|---|
| 1 | win free prize |
| 2 | free lunch today |
| 3 | call win cash |
| 4 | lunch today meet |

N = 4. idf = log(4 / (1 + df)) + 1:

| token | df | idf |
|---|---|---|
| free, win, lunch, today | 2 | log(4/3) + 1 = 1.288 |
| prize, call, cash, meet | 1 | log(4/2) + 1 = 1.693 |

A new message: `free prize prize lunch` (4 tokens).

| token | tf | tf * idf | / length 0.961 |
|---|---|---|---|
| free | 1/4 | 0.322 | 0.335 |
| prize | 2/4 | 0.847 | **0.881** |
| lunch | 1/4 | 0.322 | 0.335 |

length = sqrt(0.322² + 0.847² + 0.322²) = 0.961. After dividing, the vector has length 1.
"prize" gets the biggest number: frequent here and rare in general.

## Why L2?

Without it a long message has bigger numbers only because it is long. After L2 a 5-word
and a 500-word message are on the same scale.

## The full vector

```
[ 2,000 TF-IDF numbers ............ | caps  !  length  digits  urls  trigger  unique ]
                                      7 hand features, each divided by its train maximum
```

2,007 numbers, almost all 0 - so we keep it as a scipy sparse matrix.

## Everything is learned on train

`fit()` learns the vocabulary, the idf and the maximum of each hand feature **from the train
messages only**. `transform()` uses them for validation, test and every message the server
gets. A word the model never saw is simply ignored.

## Common mistakes

- `fit()` on all the data.
- Dividing by zero for a message whose words are all unknown (check the length first).
- A dense numpy matrix of 5,000 x 2,007 - it works, but sparse is the right tool.
