# 0 · What WineGrader does

A wine laboratory measures 11 things in a wine - acidity, sugar, chlorides, sulphur dioxide,
density, pH, sulphates, alcohol and more - and knows if it is red or white. WineGrader answers:
**is this wine low, medium or high quality - and why?**

The "why" is the heart of the project. The answer comes with the five most similar wines that
experts already tasted: *"high, because 3 of the 5 wines most like it were graded high"*. That is
**k nearest neighbours (k-NN)**: find the k most similar examples and let them vote.

## The parts

| Part | The question it answers | Chapter |
|---|---|---|
| the data | which rows can we trust? 1,177 are exact copies | [01](01_data_and_honesty.md) |
| scaling + distance | what does "similar" mean when chlorides are 0.05 and SO2 is 440? | [02](02_scaling_and_distance.md) |
| the vote | how do neighbours vote, and how do rare high wines get a chance? | [03](03_knn_vote_and_imbalance.md) |
| the k-d tree | can we find neighbours without measuring all 4,000 wines? | [04](04_kdtree.md) |
| honest measuring | F1, stratified folds, nested cross-validation | [05](05_honest_evaluation.md) |
| learning | tuning k / p / alpha, learning a weight per feature, callbacks | [06](06_tuning_weights_callbacks.md) |
| the other family | softmax and a small network, trained with backpropagation | [07](07_softmax_and_network.md) |
| two machines | the model bundle, the TLS server, security | [08](08_two_machines_security.md) |

Training, the server and the lab are separate programs. One computer is enough: run each in its
own terminal (the steps: [`07_guide/run_it.md`](../07_guide/run_it.md)); a second computer is optional.

## Two families of learning

- **The lazy learner** - k-NN keeps all the wines and does the work when a question comes.
  Its "training" is choosing k, p, alpha and the feature weights.
- **The eager learner** - softmax regression and a neural network squeeze the wines into a few
  thousand weights with forward, loss, backward and update.

The project compares them on the same folds. Both stop near the same ceiling (macro-F1 about
0.57-0.58): the tasters themselves do not agree perfectly, and no algorithm can be more
consistent than its labels.

## Words you will meet

| Word | Meaning |
|---|---|
| feature | one measured value (alcohol, pH ...) - 12 with the colour |
| grade | low (quality 3-5), medium (6), high (7-9) |
| fold | one part of the data when it is cut into 5 for cross-validation |
| leakage | test information that sneaks into training and makes results look better than they are |
| macro-F1 | the average F1 of the three grades - the main score |
| bundle | the files that carry a trained model from machine A to machine B |
