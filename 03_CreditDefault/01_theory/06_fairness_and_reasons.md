# 06 · Fairness and reasons

## Can a model be unfair?

A credit model must not treat people worse because of sex, age or marriage. But "unfair" can mean
several things, so we measure, for every group, on the test customers:

| Number | Question |
|---|---|
| AUC | does the model rank this group as well as the others? |
| called | what share of the group gets a call? |
| **FPR** = FP / (FP + TN) | of the group's **payers**, how many were called for nothing? |
| **FNR** = FN / (FN + TP) | of the group's **defaulters**, how many did we miss? |

The **gap** is the biggest group minus the smallest. A call is not a punishment, but it is
unpleasant, and a missed customer gets no help - both should be about the same for everyone.

## With and without sex, age and marriage

The proposal: "train the model also without sex, age and marriage. If the AUC hardly drops, the
recommendation is to leave them out." `check_fairness.py` does both (each at its own threshold):

| | test AUC | FPR gap by sex | by age | by marriage |
|---|---|---|---|---|
| with them | 0.7743 | 9.0% | 6.6% | 18.2% |
| **without them** | **0.7758** | **2.4%** | **2.8%** | **3.7%** |

The AUC did not drop - it even went up a little (the difference is noise). And the gaps in false
calls shrank a lot. With SEX in, men's payers were called for nothing 28.5% of the time against
19.5% for women. Without it, 15.6% against 13.3%.

Careful: part of that is only the line. The model with them calls 33% of the customers (line 0.24),
the one without calls 24% (line 0.33), and calling fewer people makes every gap smaller. Moved to
the same 24%, the model with SEX still calls 17.3% of the men's payers against 12.5% of the women's
(a gap of 4.8 points) - twice the gap of the model without it. So leaving them out really helps, but
compare at the same share called (lesson 37).

So `USE_SENSITIVE = False`: **sex, age and marriage are not in the final model.**

## What is still not equal

Leaving a field out is not the end:

- The FNR gap by age is still 9.9% (missed defaulters: 38.9% for 50+, 48.8% for 30-39). Other
  fields (limit, bills) are linked to age, so the model can still learn some of it.
- The real default rates differ (men 25.2%, women 20.9%). A fair model does not have to call the
  same share of every group.
- "Other" marriage has 55 test customers - too few to be sure of any number.

Write these honestly in the book. Fairness is measured, not promised.

## Three reasons in the agent's words

The agent cannot say "the model says 53%". He needs **why**. The logistic model gives it: the
risk is σ(Σ wᵢ·xᵢ + b), so every feature adds `wᵢ · xᵢ` (its weight × the customer's scaled value).

`Explainer.reasons`:

1. scale the customer's features (the same mean and std as in training)
2. contribution = w × x for every feature
3. keep the ones that push the risk **up** (contribution > 0), biggest first; a one-hot column
   that is 0 is never a reason
4. turn the top 3 into words

| Feature | Words |
|---|---|
| PAY_0 = 2 | "2 months late now" |
| months_late = 2 | "late in 2 of the last 6 months" |
| delay_trend > 0 | "late payments are growing" |
| LIMIT_BAL low | "low credit limit (20,000)" |
| PAY_AMT2 low | "small payment 2 months ago (0)" |
| bill_to_limit high | "bill is 96% of the limit" |

A low limit is a reason because its weight is negative: a value **below** the average gives
(−) × (−) = a positive contribution.

The reasons come from the logistic model, and the risk from the network. They agree on most
customers (73% of the top 10% is the same) - but not always. That is a real limit; say it in the
book.

## Check yourself

1. FPR for a group: 30 payers called of 200 payers. What is it?
2. Why can a model be unfair even without the field SEX?
3. Why is a one-hot column that is 0 never a reason?
