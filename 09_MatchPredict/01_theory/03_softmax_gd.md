# 03 · Softmax regression and gradient descent

Elo gives the gap `d`. We need three probabilities. Softmax regression is the simplest model that
turns numbers into probabilities of several classes - and we train it ourselves, with gradient
descent.

## The input

Two features for every match:

```
z = [ d / 400 ,  |d| / 400 ]
```

Dividing by 400 keeps the numbers near 1, so the learning rate does not have to be tiny. The
second feature, `|d|`, was added because close games end in draws more often - see the honest
note at the end of this chapter.

## The model

Three scores, one for each outcome, then softmax:

```
s = z · W + b              W is 2 × 3, b has 3 numbers  → 9 numbers to learn
p_c = e^(s_c) / (e^(s_home) + e^(s_draw) + e^(s_away))
```

Softmax makes every p positive and the three sum to 1. In code we subtract the largest score
first - `e^1000` overflows, `e^0` does not, and the answer is the same.

## The loss: cross-entropy

For one match whose true outcome is y:

```
L = −ln p_y
```

If the model gave the real outcome 0.9, the loss is 0.105. If it gave 0.1, the loss is 2.30.
Knowing nothing (1/3 each) gives ln 3 = 1.099. We minimise the **mean** loss over the training
matches. This is the same "log loss" we use to score the model ([chapter 04](04_scoring_probabilities.md)).

## The gradient

The famous result: the derivative of the loss with respect to the scores is

```
dL/ds = p − onehot(y)
```

Example: p = [0.5, 0.3, 0.2] and the home team won (y = 0) → g = [−0.5, 0.3, 0.2]. The home
score must go up, the other two down.

From there, with the chain rule over n matches:

```
G = (P − Y) / n          n × 3
dW = Zᵀ G                2 × 3
db = column sums of G    3
```

## Gradient descent

```
repeat for every epoch:
    W ← W − lr · dW
    b ← b − lr · db
```

One epoch = one step on all 19,334 training matches (full-batch). Our learning rate is 1.0 -
large, but fine for this small, smooth problem (0.1 and 0.3 reach the same loss, slower).

## The gradient check

How do you know `backward` is right? Compare it with a numeric derivative:

```
(L(W + ε) − L(W − ε)) / 2ε     with ε = 1e-5, for every one of the 9 numbers
```

`test_softmax_grad` demands a gap below 1e-6. If you forget to divide by n, or use p − y with the
wrong y, the check fails at once.

## Callbacks: watching the training (Observer pattern)

After every epoch `fit` calls every callback with `{train_loss, val_loss}`:

| Callback | What it does |
|---|---|
| `HistoryLogger` | keeps the rows, and in the station saves each epoch to the `epochs` table |
| `EarlyStopping` | stops when val_loss did not improve for 50 epochs, and puts back the best weights |
| `LiveChart` (station) | puts the epoch on a queue; the window draws the two curves |

`fit` does not know what the callbacks do - that is the Observer pattern. A new callback needs no
change in `fit`.

Our run: the loss falls from 1.02 to 0.90, the best validation epoch is **124**, and early
stopping ends the run at epoch 174.

## What the model learned

```
           home     draw     away
d/400     1.472    0.027   −1.499
|d|/400   0.174   −0.254    0.080
b         0.084   −0.077   −0.007
```

- `d` pushes home up and away down by the same amount - as expected.
- The draw has almost 0 weight on `d`, so it sits **between** home and away: when `d` is near 0,
  home and away are small and the draw gets its biggest share.
- The `|d|` row gives the draw −0.254: a big gap either way means fewer draws.

| d | home | draw | away |
|---|---|---|---|
| 0 | 36.2% | 30.8% | 33.0% |
| 200 | 65.3% | 21.8% | 12.9% |
| 400 | 85.2% | 11.2% | 3.6% |
| −400 | 5.1% | 12.0% | 82.9% |

## An honest note: does |d| help?

We measured it: the same model **without** `|d|` gets a test log loss of 0.8725; with it, 0.8726.
No difference. The reason is in the table above: softmax already makes the draw peak at d ≈ 0,
because the draw's weight lies between the other two. The proposal promised the two features, so
we keep them - and the book says what we measured. Never add a feature "because it should help"
without checking.

## Why softmax and not Elo alone?

The baseline "Elo + a fixed draw share" uses E and gives every match 23.3% draws. Softmax learns
that draws depend on the gap. Test log loss: 0.8939 → **0.8726**.

## Check yourself

1. p = [0.2, 0.3, 0.5] and the match was a draw. What is g = p − onehot(y)?
2. Why do we subtract the largest score before `exp`?
3. With lr = 1.0 the loss went down. What would you see with lr = 50?
4. Early stopping chose epoch 124 but the run ended at 174. Why, and which weights are saved?
