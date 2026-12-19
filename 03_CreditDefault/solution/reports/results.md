# CreditDefault - results

30,000 customers, default rate 22.1%; train 21,000, validation 4,500, test 4,500 (random, seed 42)

## Tuning on the validation customers (131 s)

| lr | lambda | best epoch | val AUC |
|---|---|---|---|
| 0.5 | 0.0 | 346 | 0.7684 |
| 0.5 | 0.001 | 314 | 0.7682 |
| 0.5 | 0.01 | 243 | 0.7661 |
| 1.0 | 0.0 | 195 | 0.7685 |
| 1.0 | 0.001 | 195 | 0.7683 |
| 1.0 | 0.01 | 140 | 0.7662 |
| 2.0 | 0.0 | 10 | 0.7269 |
| 2.0 | 0.001 | 10 | 0.7266 |
| 2.0 | 0.01 | 10 | 0.7237 |

| hidden | lr | best epoch | val AUC |
|---|---|---|---|
| 8 | 0.01 | 100 | 0.7808 |
| 8 | 0.05 | 42 | 0.7872 |
| 16 | 0.01 | 96 | 0.7855 |
| 16 | 0.05 | 24 | 0.7871 |
| 32 | 0.01 | 83 | 0.7846 |
| 32 | 0.05 | 12 | 0.7847 |

## Trend features (made by hand) against the hidden layer

| trend features | logistic val AUC | network val AUC |
|---|---|---|
| without | 0.7544 | 0.7754 |
| with | 0.7685 | 0.7872 |

Chosen: with trend features. Main model: **network** (the network must be 0.01 AUC better to be the main model).

## The threshold (a call costs 10, a missed default 50)

On the validation customers: threshold **0.33**, cost 32,120 - call everyone 45,000, call nobody 51,400.

Other prices give other thresholds:

| call | missed default | threshold | customers called |
|---|---|---|---|
| 10 | 20 | 0.51 | 12% |
| 10 | 50 | 0.33 | 24% |
| 10 | 100 | 0.10 | 71% |
| 10 | 1000 | 0.03 | 99% |

![](cost.png)

## The test customers - opened once

| model | threshold | AUC | accuracy | precision | recall | called |
|---|---|---|---|---|---|---|
| everyone pays | 0.50 | 0.5000 | 77.4% | 0.0% | 0.0% | 0 |
| logistic | 0.50 | 0.7531 | 80.3% | 65.1% | 28.1% | 439 |
| logistic | 0.22 | 0.7531 | 76.0% | 47.6% | 60.4% | 1293 |
| network | 0.50 | 0.7758 | 82.0% | 68.7% | 37.2% | 552 |
| network | 0.33 | 0.7758 | 79.0% | 53.4% | 55.7% | 1061 |

(the second threshold of each model is its cheapest one on the validation customers)

Targets: logistic AUC >= 0.74, network AUC >= 0.76.

![](roc.png)

The top 10% lists of the two models share 73% of their customers.

scikit-learn's logistic regression, same features: test AUC 0.7529
