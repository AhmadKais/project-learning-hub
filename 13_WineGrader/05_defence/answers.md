# Defence answers - WineGrader

## The problem

**1. What does WineGrader do, in two sentences?**

From 11 lab values and the colour it grades a wine low, medium or high, and explains the grade with the 5 most similar wines that experts already tasted. A training station chooses and learns the model with nested cross-validation; a TLS server answers the lab application.

**2. Why is this hard, if it is 'only' k-NN?**

Five problems: features in different units (scaling), features that matter differently (weights), a rare high grade (imbalance), exact copies (leakage), and speed for thousands of tuning runs. And the labels are noisy - tasters disagree.

**3. Why three grades?**

Scores 3 and 9 have almost no wines; two grades lose the middle. 3-5 / 6 / 7-9 gives 37% / 44% / 19% - enough to learn, and still meaningful to a winery.

## The data

**4. What are the copies and what did you do with them?**

1,177 rows (18.1%) identical to other rows. Kept in the database with dup_of pointing to the first copy, and never trained on. Found before any split: otherwise a test wine finds its twin at distance 0. On one fold 1-NN accuracy was 0.662 with copies, 0.550 without.

**5. Why not delete the far values?**

A value more than 5 std from the mean can be a real, unusual wine - information. Impossible values (pH 15, a negative concentration) are refused with the reason; possible but far ones (72) are reported only.

**6. What biases did you check?**

Colour: 3 of 4 wines are white, so results are reported separately (red 0.609 accuracy, white 0.582). Grade: high is 19%, so the main score is macro-F1 and recall of high, not accuracy.

## Scaling and distance

**7. Write the weighted Minkowski distance and explain p and w.**

(Σ w_i |a_i − b_i|^p)^(1/p). p = 1 Manhattan, p = 2 Euclidean. w_i = 0 removes a feature, 2 counts it twice.

**8. Why can you skip the root?**

x^(1/p) is increasing, so it never changes which distance is smaller. Ranking uses the p-th power; the root is taken only for the k voters.

**9. Why must the scaler be fitted on the training part only?**

The mean and std are learned. Fitted on all the data, the test wines help scale themselves - leakage. In cross-validation: a new scaler in every fold. Here the leak is tiny (0.562 vs 0.559), but the rule is checked by a test.

**10. What happens without scaling?**

Total SO2 (up to 440) drowns chlorides (about 0.05): the distance is 'total SO2 plus noise'. macro-F1 0.44 raw against 0.56 with z-scores on one fold; 0.487 against 0.583 nested.

## k-NN

**11. Explain the vote with a number example.**

vote = 1/(d + ε). Neighbours high at 0.1, medium at 0.9 and 1.0: high 10, medium 2.1 → high, confidence 10/12.1 = 0.83.

**12. What does alpha do, and what did it cost?**

Each vote is divided by prior[grade]^alpha. alpha 0.5 makes a high vote worth 1.5 medium votes. On one fold recall of high went 0.49 → 0.62 and recall of medium 0.61 → 0.51; macro-F1 almost the same. It moves recall towards the rare grade.

**13. Why is the confidence 100% for some wines?**

A wine that is exactly in the database is at distance 0 and gets a vote of 1/ε = a billion - it decides alone. For a truly new wine this does not happen. It is a property of the 1/d vote.

**14. How do you know your k-NN is right?**

With alpha 0 and weights 1 it gives exactly the predictions of scikit-learn's KNeighborsClassifier(weights='distance') - 100% the same on a whole fold, and a test checks it.

## The k-d tree

**15. How does the tree prune?**

At every cut: the closest a wine on the other side can be is w[axis]·|v[axis] − median|^p. If that is bigger than the worst of the k best so far, the whole side is skipped.

**16. Does the tree pay on this data?**

No. With 4 features it measures 20% of the wines, but with 12 it measures 98% (the curse of dimensionality), and in Python it is 12 times slower than one NumPy line (7.8 vs 0.66 ms). So the server uses the linear search - decided by the measurement.

**17. How do you know the tree is correct?**

On 1,000 random queries it returns exactly the same (distance, row) list as the linear search. Equal distances are ordered by row in both - the heap keeps (-distance, -row).

## Evaluation and tuning

**18. Why macro-F1 and not accuracy?**

'Always medium' gets 44% accuracy and finds no high wine; its macro-F1 is 0.20. macro-F1 gives each grade the same weight.

**19. Explain nested cross-validation.**

Outer 5 folds; each test fold is put away. On its training part, inner 5 folds choose scaling, p, alpha and k and learn the weights. Then one prediction of the test fold. Not nested gave 0.590, nested 0.582 ± 0.017 - only the second is honest.

**20. What was your tuning rule?**

Fixed before looking: the best macro-F1; among settings within 0.005 of it, the best recall of high wines. On all the data: z-score, p = 1, alpha = 0.5, k = 17.

**21. Why did every fold choose a different k?**

The k curve has a flat top between about 9 and 29: small k is noisy, big k washes out the high grade. In a flat region the fold noise picks the k.

**22. How does the incremental update work?**

The distance is a sum over features, so changing w_i changes one term: D_new = D + (w_new − w_old)|Δ_i|^p. One pass instead of twelve; a test checks it equals recomputing.

**23. Did the learned weights help?**

No: 0.582 against 0.583 for all-1. Two folds changed nothing, three changed different features; on test folds it helped twice and hurt once. Weights that change between folds are not real. On all the data: chlorides × 2, density × 0 - density repeats alcohol.

**24. What are your callbacks?**

HistoryLogger (every round/epoch), Checkpoint (keep the best, not the last), EarlyStopping (k sweep patience 3, weights one round under 0.002, network 10 epochs). The loop only asks if one says stop.

## Softmax and the network

**25. Write the backward pass of the network.**

`d2 = cw[y] (P − Y) / n`; `dW2 = Hᵀ d2`; `db2 = Σ d2`; `dH = d2 W2ᵀ`; `dA1 = dH · (A1 > 0)`; `dW1 = Xᵀ dA1`; `db1 = Σ dA1`. Checked numerically, gap under 1e-6.

**26. Why weight the classes in the loss?**

cw = n/(3·count): high 1.75, medium 0.76. A mistake on a high wine costs 2.3 times more - the network's version of alpha. Its recall of high is 0.70.

**27. Which is better, the network or k-NN?**

Nested macro-F1 0.570 against 0.582; the network finds more high wines (0.70 vs 0.58). Both stop near the same ceiling - the limit is the noisy labels. k-NN runs on the server because it explains with real wines.

## System and security

**28. Why does the bundle carry the feature names?**

The weights and the scaler are lists of 12 numbers. Read in another order, alcohol's weight would hit pH - no error, wrong answers. Bundle.load compares the names in order and refuses a mismatch; it also checks the sha256 of every file and uses JSON, never pickle.

**29. How do you stop data poisoning?**

A wine sent from the lab waits in pending_wines; it reaches the training database only through approve_wines.py, and trains only after approval. If 3 of its 5 nearest wines have another grade, it is flagged for the admin.

**30. What protects the server?**

TLS with a certificate the client checks; access keys stored as sha256; admin-only deploy, only from the training station; 20 clients, 20 requests per second, a line limit and a timeout; every wine checked on the server (12 numbers, ranges); ? parameters in all SQL. A round trip takes 1.4 ms.
