# CreditDefault - fairness

Every number is on the test customers, at each model's threshold.

## with sex, age and marriage - main model network, threshold 0.24, test AUC 0.7743

### By sex

| group | customers | real default rate | AUC | called | payers called (FPR) | defaulters missed (FNR) |
|---|---|---|---|---|---|---|
| female | 2680 | 20.9% | 0.779 | 28.9% | 19.5% | 35.4% |
| male | 1820 | 25.2% | 0.762 | 38.1% | 28.5% | 33.2% |

### By age

| group | customers | real default rate | AUC | called | payers called (FPR) | defaulters missed (FNR) |
|---|---|---|---|---|---|---|
| 21-29 | 1417 | 22.4% | 0.763 | 31.7% | 22.0% | 34.9% |
| 30-39 | 1707 | 22.6% | 0.765 | 31.3% | 22.4% | 37.9% |
| 40-49 | 970 | 22.7% | 0.798 | 33.8% | 23.2% | 30.0% |
| 50+ | 406 | 23.4% | 0.796 | 38.7% | 28.6% | 28.4% |

### By marriage

| group | customers | real default rate | AUC | called | payers called (FPR) | defaulters missed (FNR) |
|---|---|---|---|---|---|---|
| married | 2099 | 24.8% | 0.788 | 34.7% | 23.9% | 32.6% |
| other | 55 | 18.2% | 0.822 | 47.3% | 40.0% | 20.0% |
| single | 2346 | 20.8% | 0.760 | 30.5% | 21.8% | 36.6% |

## without sex, age and marriage - main model network, threshold 0.33, test AUC 0.7758

### By sex

| group | customers | real default rate | AUC | called | payers called (FPR) | defaulters missed (FNR) |
|---|---|---|---|---|---|---|
| female | 2680 | 20.9% | 0.782 | 22.2% | 13.3% | 43.9% |
| male | 1820 | 25.2% | 0.765 | 25.6% | 15.6% | 44.8% |

### By age

| group | customers | real default rate | AUC | called | payers called (FPR) | defaulters missed (FNR) |
|---|---|---|---|---|---|---|
| 21-29 | 1417 | 22.4% | 0.768 | 24.8% | 15.2% | 42.1% |
| 30-39 | 1707 | 22.6% | 0.765 | 22.7% | 14.4% | 48.8% |
| 40-49 | 970 | 22.7% | 0.797 | 22.8% | 12.4% | 41.8% |
| 50+ | 406 | 23.4% | 0.800 | 25.1% | 14.1% | 38.9% |

### By marriage

| group | customers | real default rate | AUC | called | payers called (FPR) | defaulters missed (FNR) |
|---|---|---|---|---|---|---|
| married | 2099 | 24.8% | 0.790 | 23.9% | 13.6% | 44.7% |
| other | 55 | 18.2% | 0.818 | 21.8% | 11.1% | 30.0% |
| single | 2346 | 20.8% | 0.762 | 23.3% | 14.8% | 44.1% |

## The gaps (the biggest group minus the smallest)

| model | by | FPR gap | FNR gap | AUC gap |
|---|---|---|---|---|
| with sex, age and marriage | sex | 9.0% | 2.2% | 0.017 |
| with sex, age and marriage | age | 6.6% | 9.5% | 0.035 |
| with sex, age and marriage | marriage | 18.2% | 16.6% | 0.063 |
| with sex, age and marriage | test AUC | 0.7743 |  |  |
| without sex, age and marriage | sex | 2.4% | 0.8% | 0.017 |
| without sex, age and marriage | age | 2.8% | 9.9% | 0.034 |
| without sex, age and marriage | marriage | 3.7% | 14.7% | 0.056 |
| without sex, age and marriage | test AUC | 0.7758 |  |  |
