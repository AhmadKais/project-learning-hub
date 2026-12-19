# 00 · The idea of CreditDefault

## The question

A bank has 30,000 credit-card customers. Next month some of them will not pay. The bank has a small
team of agents who can phone customers before that happens - but not all 30,000. **Whom do we call
first?**

CreditDefault gives every customer a **risk** - the chance he will not pay next month - and builds a
**risk list**: the riskiest 10%, sorted, each with **three reasons in the agent's words** ("2 months
late now", "late payments are growing", "bill is 98% of the limit"). An agent calls, marks the
customer as called, and nobody calls him twice.

## Why this is not just "accuracy"

22.1% of the customers do not pay. A program that says **"everyone pays"** is right 77.9% of the
time - and finds nobody. So accuracy tells almost nothing here. We use:

- **AUC** ([chapter 03](03_logistic_gd.md)): if we take one customer who did not pay and one who
  did, how often does the model give the first one the higher risk? 0.5 is a coin, 1.0 is perfect.
- **Precision and recall** at a **threshold** ([chapter 04](04_threshold_and_tuning.md)): of the
  customers we call, how many really were in danger; of the customers in danger, how many we called.

And the threshold is chosen by **money**: a call costs 10, a debt we did not try to save costs 50.

## Two models, from scratch

```
23 fields of a customer (limit, 6 months of status, bills and payments, education...)
        │
        ▼  Preprocessor: signed log of the amounts, one-hot, trend features, scaling (fitted on train)
26 numbers
        │
        ├──► logistic regression   (gradient descent, written with numpy)  ──► risk + 3 reasons
        │
        └──► small network: 26 → 8 ReLU → 1 sigmoid  (backprop by hand)    ──► risk
                     │
                     ▼
         ThresholdPicker: the cheapest threshold on the validation customers  ──► call / no call
```

1. **Logistic regression** ([chapter 03](03_logistic_gd.md)) - one weight per feature. Easy to
   explain: the weights give the reasons.
2. **A small network** ([chapter 05](05_network.md)) - one hidden layer. It can see combinations
   ("late AND the bill is near the limit"). Is it worth the harder explanation? The project answers.
3. **Fairness** ([chapter 06](06_fairness_and_reasons.md)) - does the model make more mistakes for
   women, for young customers, for married ones? And what happens if we take sex, age and marriage
   out?

## What we got

| | logistic | network |
|---|---|---|
| validation AUC | 0.7685 | 0.7872 |
| **test AUC** (target 0.74 / 0.76) | **0.7531** | **0.7758** |
| scikit-learn on the same features | 0.7529 | - |

The network is better by 0.019 on validation (more than the 0.01 we asked for), so it is the main
model. The reasons still come from the logistic model. At threshold 0.33 the network calls 24% of
the customers and finds 56% of the ones who will not pay; the cost on the validation customers is
32,120 - against 45,000 for "call everyone" and 51,400 for "call nobody".

## The system

```
 machine A - training station          machine B - server                  the agent's computer
 ┌───────────────────────────┐        ┌────────────────────────────┐      ┌──────────────────────┐
 │ both models, live curves  │ bundle │ TLS socket server          │ TLS  │ Tkinter app          │
 │ ROC, cost, runs           │──────► │ login, score, risk_list,   │◄────►│ risk list, called,   │
 │ SQLite: runs, epochs      │        │ contacted, export, deploy  │      │ export, score a      │
 │ exports JSON + sha256     │        │ SQLite: scores, users ...  │      │ customer             │
 └───────────────────────────┘        └────────────────────────────┘      └──────────────────────┘
```

[Chapter 07](07_system_security.md) explains the bundle, the protocol, the login and the security.

## The chapters

| # | Chapter | Before stage |
|---|---|---|
| 01 | [The data](01_data.md) | 1 |
| 02 | [Features: signed log, one-hot, scaling](02_features.md) | 2 |
| 03 | [Logistic regression and AUC](03_logistic_gd.md) | 3 |
| 04 | [The threshold, callbacks and tuning](04_threshold_and_tuning.md) | 4 |
| 05 | [The small network and class weights](05_network.md) | 5 |
| 06 | [Fairness and reasons](06_fairness_and_reasons.md) | 5 |
| 07 | [Two machines and security](07_system_security.md) | 6a, 6b, 7 |
