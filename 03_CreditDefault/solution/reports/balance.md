# Class weights or only the threshold?

A defaulter counts 3.58 times in the loss (payers / defaulters in the training customers), against the normal loss. Each model then gets its cheapest threshold on the validation customers.

The weights make the gradient bigger (about 1.6 times), so the learning rate is divided by the mean weight. Without that the weighted logistic jumps around and stops at epoch 2 (val AUC 0.74) - a learning-rate problem, not a class-weights result.

| model | defaulter weight | val AUC | threshold | val cost | test precision | test recall | mean risk (test) |
|---|---|---|---|---|---|---|---|
| logistic | 1 (none) | 0.7685 | 0.22 | 32,430 | 47.6% | 60.4% | 0.22 |
| logistic | 3.58 (balanced) | 0.7711 | 0.49 | 32,210 | 46.3% | 61.4% | 0.44 |
| network | 1 (none) | 0.7872 | 0.33 | 32,120 | 53.4% | 55.7% | 0.23 |
| network | 3.58 (balanced) | 0.7899 | 0.49 | 31,740 | 44.1% | 68.6% | 0.44 |

The real default rate is 0.23. With the weights the mean risk is about twice that: the agent would see 'risk 53%' for a customer whose real chance is lower, and the threshold only moves up to make almost the same list. The gain is small (less than the 0.01 AUC the project asks for), so the models are trained WITHOUT class weights and the threshold does the balancing.
