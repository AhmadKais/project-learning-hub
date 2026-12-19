# WineGrader - the data

5320 wines (copies removed): 1359 red, 3961 white.

| grade | wines | share | red | white |
|---|---|---|---|---|
| low | 1988 | 37.4% | 640 | 1348 |
| medium | 2323 | 43.7% | 535 | 1788 |
| high | 1009 | 19.0% | 184 | 825 |

Exact copies in the original files: 1177 (18.1%).

| feature | mean red | mean white | correlation with quality |
|---|---|---|---|
| alcohol | 10.43 | 10.59 | +0.469 |
| density | 0.9967 | 0.9938 | -0.326 |
| volatile_acidity | 0.5295 | 0.2805 | -0.265 |
| chlorides | 0.08812 | 0.04591 | -0.202 |
| citric_acid | 0.2723 | 0.3343 | +0.098 |
| fixed_acidity | 8.311 | 6.839 | -0.080 |
| residual_sugar | 2.523 | 5.915 | -0.057 |
| free_so2 | 15.89 | 34.89 | +0.054 |
| total_so2 | 46.83 | 137.2 | -0.050 |
| sulphates | 0.6587 | 0.4904 | +0.042 |
| ph | 3.31 | 3.195 | +0.040 |

Expected to matter most: alcohol, density, volatile_acidity.

![histograms](figures/histograms.png)

![correlation](figures/correlation.png)

![quality](figures/quality_corr.png)
