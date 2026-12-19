# Lesson 37 — Fairness by group: does the model make more mistakes for some people?

> **For:** Kosai (CreditDefault stage 5) · Dani (MatchPredict stage 4) &nbsp;·&nbsp; **Time:** 1 × 45 min
> **Before:** Lesson 03 (the confusion matrix), Lesson 04 (the threshold) &nbsp;·&nbsp; **After this:** the fairness chapter of the book

**In one sentence:** a model with a good total score can still make many more mistakes for one group of people, so measure
the mistakes **group by group** — at the same share of decisions, with an error bar for small groups — and write down
honestly what is still not equal.

## 🗺️ The map of this lesson

```mermaid
flowchart LR
    A["1 · The average<br/>hides groups"] --> B["2 · Two kinds of<br/>mistake per group"]
    B --> C["3 · Leaving the column<br/>out: not enough"]
    C --> D["4 · Compare at the<br/>same share called"]
    D --> E["5 · Small groups:<br/>the error bar"]
    E --> F["6 · The same check<br/>for probabilities"]
```

## The story

> Kosai's model tells a bank's agents which customers to phone this month, before they miss a payment. Its test AUC is
> 0.77 — fine. Then Kosai splits the test customers by sex and counts the **payers the model sent an agent to call for
> nothing**: 28.5 % of the men, 19.5 % of the women. The total score never showed this. A man who always pays gets an
> annoying phone call almost one and a half times as often as a woman who always pays. Is that fair? Is it because the model
> sees the column SEX — and if Kosai removes it, is the problem gone?

### 🌍 Real world

* In 2019 a well-known credit card was investigated after couples reported that the husband got a much higher limit than
  the wife with the same finances. The regulator later found no illegal discrimination, but the case showed how hard such
  decisions are to **explain** — which is why explaining (Lesson 17) and measuring by group go together.
* Face-recognition tests by NIST (2019) found error rates up to 10 to 100 times higher for some groups of people in some
  systems — measured group by group, never visible in one total.
* Banks in many countries are not allowed to use sex or religion in credit decisions at all.

## Words you need

| word | meaning |
|---|---|
| **sensitive attribute** | a fact about a person that must not decide how they are treated: sex, age, marriage, origin |
| **group** | all the test customers with the same value: women, men; 21–29, 30–39 … |
| **false positive rate (FPR)** | of the people who would pay, the share the model calls anyway — Lesson 03 |
| **false negative rate (FNR)** | of the people who will default, the share the model misses |
| **gap** | the biggest group's value minus the smallest |
| **share called** | the share of all customers the model sends to an agent |
| **proxy** | a column that is linked to a sensitive one and can stand in for it (credit limit ↔ age) |
| **base rate** | how common the outcome really is in a group (men default 25.2 %, women 20.9 %) |

---

## 1. The average hides groups

![one line, two groups](figs/two_groups.png)

One threshold is the same rule for everyone — but if one group's scores sit higher, **the same line makes different
mistakes for each group**. More of group B's payers are over the line (called for nothing); fewer of B's defaulters are
missed. The total confusion matrix mixes the two groups and shows neither.

## 2. Two kinds of mistake, for every group

For a credit model the two mistakes hurt different people:

| mistake | who it hurts | Kosai's word |
|---|---|---|
| **false positive** — a payer is called | the customer (an annoying, suspicious call) | "payers called (FPR)" |
| **false negative** — a defaulter is missed | the bank (the money is lost) | "defaulters missed (FNR)" |

So Kosai's `by_group` gives, for every group: how many customers, the real default rate, the AUC, the share called, the FPR
and the FNR — and `gap` gives the biggest minus the smallest:

```python
for g in sorted(set(groups)):
    inside = groups == g
    tp, fp, fn, tn = confusion(y[inside], p[inside], t)
    rows.append({"group": g, "n": int(inside.sum()), "rate": float(y[inside].mean()),
                 "auc": auc(y[inside], p[inside]), "called": (tp + fp) / inside.sum(),
                 "fpr": fp / (fp + tn) if fp + tn else 0.0, "fnr": fn / (fn + tp) if fn + tp else 0.0})
```

Note the `if … else 0.0`: a small group may have no defaulters at all, and the code must not divide by zero.

## 3. Leaving the column out — necessary, not enough

The proposal says: train the model also **without** sex, age and marriage; if the AUC hardly drops, leave them out.
`check_fairness.py` does both:

| model | test AUC | line | calls | FPR gap by sex | by age | by marriage |
|---|---|---|---|---|---|---|
| with sex, age, marriage | 0.7743 | 0.24 | 33 % | 9.0 points | 6.6 | 18.2 |
| **without them** | **0.7758** | 0.33 | 24 % | **2.4 points** | 2.8 | 3.7 |

The AUC didn't drop (the small rise is noise), and the gaps shrank. So `USE_SENSITIVE = False`: the final model doesn't see
sex, age or marriage. But a column that is gone can **come back through proxies**: older customers tend to have higher
credit limits, so the limit carries some of the age. That is why the gaps don't go to zero — the FNR gap by age is still
9.9 points (38.9 % of defaulters missed at 50+, 48.8 % at 30–39). Removing the column is the first step; measuring is the
proof.

## 4. Compare at the same share called

![Kosai's gap, three ways](figs/kosai_gaps.png)

Look at the table again: the two models have **different lines**. The model with sex calls 33 % of the customers, the one
without calls 24 %. Calling fewer people makes every false-positive rate smaller — and every gap smaller with it. So part of
"9.0 → 2.4" is just the line.

The fair comparison: move the first model's line until it also calls 24 % (0.33). Measured on the same test customers:

* with sex, at the same 24 %: men's payers called 17.3 %, women's 12.5 % → gap **4.8 points**;
* without sex: 15.6 % and 13.3 % → gap **2.4 points**.

Leaving SEX out really does halve the gap — but the honest claim is "4.8 → 2.4", not "9.0 → 2.4". Write it this way in the
book; an examiner who knows Lesson 04 will ask.

## 5. Small groups: the error bar is the message

![small groups](figs/small_group.png)

"Other" marital status has only 55 test customers, of whom 10 defaulted. Its "defaulters missed: 30 %" is **3 people out of
10**. One more missed defaulter would make it 40 %. The 95 % interval runs from 11 % to 60 % — the number says almost
nothing. Married (521 defaulters) and single (488) are measured to about ±4 points.

The rule for the book: **give the group size next to every rate**, and don't build conclusions on a group of a few dozen.
Kosai's theory chapter says exactly this: "Other marriage has 55 test customers — too few to be sure of any number."

## 6. The same check for probabilities (Dani)

![Dani's continents](figs/dani_continents.png)

Dani's MatchPredict gives probabilities, not yes/no decisions, so there is no FPR — but the same question applies: is the
model worse for some teams? `by_group` in `ml/evaluator.py` gives the log-loss and accuracy by the continent of the home
team. South America 0.790, Europe 0.867 … **Africa 0.926** (1,553 matches) — clearly worse than the 0.873 of all matches.
That is a big group, so it is not noise. One possible reason (a guess to test, not a fact): African teams play fewer
matches against other continents, so their ratings are compared with the rest of the world less often. The honest fix is to report it; an extra input per continent would be
the next experiment. Oceania (0.902) has only 137 matches — treat it like Kosai's "other".

## 🧪 Worked example: twelve customers, two groups, one line

```python
import numpy as np

y     = np.array([0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 1, 1])       # 1 = defaulted
risk  = np.array([.1, .3, .45, .2, .7, .35, .5, .6, .2, .55, .8, .65])
group = np.array(["A"] * 6 + ["B"] * 6)

def by_group(y, p, groups, t):
    for g in sorted(set(groups)):
        yy, called = y[groups == g], p[groups == g] >= t
        fpr = (called & (yy == 0)).sum() / (yy == 0).sum()
        fnr = (~called & (yy == 1)).sum() / (yy == 1).sum()
        print(f"{g}: called {called.mean():.0%}, payers called {fpr:.0%}, defaulters missed {fnr:.0%}")

by_group(y, risk, group, 0.4)
share = (risk >= 0.4).mean()
print(f"everyone: called {share:.0%}")
# A: called 33%, payers called 25%, defaulters missed 50%
# B: called 83%, payers called 75%, defaulters missed 0%
# everyone: called 58%
```

By hand for group A: payers have risks .1, .3, .45, .2 → one (.45) is over 0.4 → 1 of 4 = 25 %. Defaulters .7 and .35 → .35
is missed → 1 of 2 = 50 %. Both groups have the same base rate (2 defaulters in 6), yet B's payers are called three times as
often.

## 7. Common mistakes

| student says | the truth |
|---|---|
| "I removed SEX, so the model is fair" | Proxies carry it back. Measure the gaps after removing it. |
| "The gap went from 9 to 2.4" | At different lines. Compare at the same share called: 4.8 → 2.4. |
| "'Other' has the smallest FNR, the model is best for them" | 3 people of 10. The interval is 11 %–60 %. |
| "Fair means calling the same share of every group" | The real default rates differ (25.2 % vs 20.9 %). Equal error rates is the usual aim, and even that can't be perfect for every measure at once. |
| "The total AUC is good, so every group is fine" | A total can hide a group. That is the whole lesson. |

## 📝 Summary

> * A good total can hide a group: measure **per group** — size, base rate, AUC, share called, **FPR** (payers called) and
>   **FNR** (defaulters missed).
> * Removing sensitive columns is necessary but not enough: **proxies** carry some of them back.
> * Compare models **at the same share called**; otherwise the line does part of the work (Kosai: 4.8 → 2.4 points, not 9.0 → 2.4).
> * Small groups get **wide error bars**: always print the group size.
> * Probability models get the same check with log-loss (Dani: Africa 0.926 against 0.873).
> * Write what is still unequal in the book. Fairness is measured, not promised.

## 8. Activities

1. **The same line (10 min).** Draw two piles of cards with risk numbers for "group A" and "group B" (B's numbers a bit
   higher). Put one ruler (the line) across both. Count the payers called in each group. Then ask: should the line move?
   For whom?
2. **Predict, then run (10 min).** Before `python visualize.py --only kosai_gaps`, guess: if the model with SEX called the
   same 24 %, would its gap be 9.0, 2.4 or in between?
3. **Your own table (15 min, Kosai or Dani).** Add the group size column next to every rate in your fairness table, and mark
   every group under 100 as "too small to judge".

## 9. Do it yourself

<details><summary>1. 🟢 In a group, 200 customers would pay and 30 of them are called. What is the FPR?</summary>

30 / 200 = **15 %**.
</details>

<details><summary>2. 🟡 Model X calls 40 % of all customers, model Y 20 %. X's FPR gap is 8 points, Y's 3 points. Is Y fairer?</summary>

Not proven: Y calls half as many people, so all its false-positive rates are lower and the gap shrinks with them. Move X's
line until it also calls 20 % and compare again.
</details>

<details><summary>3. 🟡 Why is the FNR gap by age still 9.9 points after removing AGE?</summary>

Other columns are linked to age — the credit limit, the bill sizes, the payment history — so the model can still behave
differently by age through them (proxies). Also the age groups really differ in how predictable they are (the AUC by age
goes from 0.765 to 0.800).
</details>

<details><summary>4. 🔴 Can a model have equal FPR, equal FNR and equal share called for two groups with different default rates?</summary>

Not in general. If group B really defaults more, calling the same share of both groups means B's defaulters are missed more
or A's payers are called more. With different base rates the measures pull against each other, so you choose which one
matters for the product (for Kosai: payers called for nothing, the customer's harm) and report the others.
</details>

## 10. In your project

| Project | Where |
|---|---|
| [CreditDefault](../../03_CreditDefault/START_HERE.md) | `ml/fairness.py` → `by_group` (you, stage 5), `gap` (given) · theory [`06_fairness_and_reasons`](../../03_CreditDefault/01_theory/06_fairness_and_reasons.md) · given code explained: [`given_code`](../../03_CreditDefault/07_guide/given_code.md) |
| [MatchPredict](../../09_MatchPredict/START_HERE.md) | `ml/evaluator.py` → `by_group` (you, stage 4), `calibration` (you, stage 4) · theory [`04_scoring_probabilities`](../../09_MatchPredict/01_theory/04_scoring_probabilities.md) |

**you** = you write it in that stage of `04_build/` · **given** = it comes ready-made in `starter/`, and you
must still be able to explain it. To see it working, follow your project's `07_guide/run_it.md`.

## 🎬 Watch & explore

* *Fairness in machine learning* — [search on YouTube](https://www.youtube.com/results?search_query=fairness+in+machine+learning+explained)
* Google's interactive *Attacking discrimination with smarter machine learning* — [research.google.com/bigpicture/attacking-discrimination-in-ml](https://research.google.com/bigpicture/attacking-discrimination-in-ml/) (a loan threshold per group, the same picture as §1)
* NIST, *Face Recognition Vendor Test, Part 3: Demographic Effects* (2019)
