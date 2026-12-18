# Defence answers - SpamClassifier

## The problem

**1. What does your system do, in two sentences?**

It reads an SMS or e-mail and says spam or ham, with a probability and the five words that decided. A TLS server answers many users, saves every scan, and the users' corrections are used to retrain.

**2. Why is precision more important than recall here?**

A false positive hides a real message (a bill, a job offer) - expensive. A missed spam costs a second of annoyance. So the rule is precision >= 0.98 first, then as much recall as possible.

**3. Why not report accuracy?**

87.4% of the messages are ham, so "always ham" gets 87.4% and catches nothing. Our model gets 99.1% accuracy - the number hides the 2 false alarms and 5 missed spam. Precision and recall show them.

## Data and split

**4. Why did you remove duplicates?**

403 texts appear more than once (spam is sent in bulk). A copy in train and a copy in test means the model is tested on a message it learned - leakage. After removing them, overlap(train, test) = 0.

**5. What is a stratified split and why do you need it?**

Every part keeps the same share of spam (12.6%). With only 653 spam, a random split could give 10% in one part and 15% in another, and the results would not be comparable.

**6. What is each of the three parts for?**

Train: vocabulary, idf and weights. Validation: early stopping and the threshold. Test: the final numbers, once, in evaluate.py. Cross-validation uses train + validation only.

## Text and features

**7. Why do you measure caps_ratio before lowercasing?**

After .lower() there are no capitals, so the feature would always be 0. test_caps_measured_before_lowercase checks it.

**8. Why replace links, money and phone numbers with tokens?**

Each number or link is different, so as words they appear once and teach nothing. As URLTOKEN / MONEYTOKEN / PHONETOKEN they appear in hundreds of spam messages - a strong signal. PHONETOKEN is the most common token of all.

**9. Why word pairs?**

"free" is also in "are you free tonight". "claim_free" or "free_entry" is almost only spam. Pairs catch short phrases and are still explainable.

**10. Explain idf with a number.**

idf = log(N/(1+df)) + 1. With 4 messages, a word in 2 of them gets 1.288, a word in 1 of them gets 1.693. Rare words weigh more.

**11. Why L2 normalisation?**

Without it a long message has bigger numbers just because it is long. After dividing by the length every message vector has length 1.

**12. Why is the vector 2,007 and not 5,007 as in the proposal?**

The proposal planned to tune the vocabulary over 2,000/5,000/10,000. Cross-validation chose 2,000 (F1 0.936 vs 0.933). So 2,000 TF-IDF columns + 7 hand features.

## Naive Bayes

**13. What is "naive" in Naive Bayes?**

It assumes the words are independent given the class. That is false ("free" and "prize" come together) but the ranking of spam vs ham is still good.

**14. What does alpha do? What happens with alpha = 0?**

It adds alpha to every count so no word has probability 0. With alpha = 0 a word never seen in ham makes P(ham) = 0 for any message that contains it - one word decides everything.

**15. Why do you work with logs?**

A product of hundreds of small probabilities underflows to 0.0 for both classes. 0.01^300 = 0.0 in Python; the sum of logs is -1381.6, a normal number. Comparing sums of logs gives the same answer.

**16. How do you know your Naive Bayes is correct?**

test_same_as_sklearn: the log-probabilities and the predicted probabilities equal sklearn's MultinomialNB within 1e-9. Plus test_laplace_by_hand with numbers I computed on paper.

**17. How do you explain a verdict?**

For every feature: its value in the message x its log-odds (log P(w|spam) - log P(w|ham)). The 5 biggest by absolute value are the reasons, + for spam, - for ham.

## Logistic regression

**18. Write the gradient of the loss.**

g = (p - y)/n; dw = X.T @ g + 2*lam*w; db = sum(g). Then w -= lr*dw, b -= lr*db.

**19. What is the gradient check?**

Change one weight by +eps and -eps, compute (loss+ - loss-)/(2eps), compare with backward's dw. Our gap is below 1e-6. It proves backward is right.

**20. What do the callbacks do and which pattern is it?**

Observer. After every epoch fit() calls on_epoch_end of each callback: LossLogger keeps the history, Checkpoint keeps the best weights, EarlyStopping stops after 5 epochs without a better val_loss, FunctionCallback sends the epoch to the live chart.

**21. Why is lr = 2.0 so big?**

The TF-IDF rows have length 1 and most values are small, so the gradients are small. The grid search showed lr 0.1 gives F1 0.78, lr 2.0 gives 0.931.

## Evaluation

**22. How did you choose the threshold?**

On validation only: for t = 0.50 ... 0.99 keep the t with precision >= 0.98 and the highest recall. For Naive Bayes it is 0.56 (precision 0.989, recall 0.908).

**23. Your test precision is 0.979 and the target was 0.98. Did you fail?**

It is 93 of 95 - 2 false alarms instead of 1, on 98 spam. One message moves precision by 1%. Both are real ham with spam words ("Are you free now? can i call now?"). CV gives 0.979 +- 0.016, so the target is inside the noise. I report it honestly and did not tune on the test part. Logistic regression got 0.989.

**24. What does mean +- std of 5-fold CV tell you?**

How stable the result is. F1: NB 0.936 +- 0.012, LogReg 0.939 +- 0.011. The difference 0.003 is smaller than the std, so the models are equally good on this data.

**25. Why did you keep Naive Bayes as the main model if LogReg is a bit better?**

The proposal chose NB for its explanation: each word's log-odds is easy to show to a user. The difference is inside the noise. LogReg is in the bundle too - one line in config.yaml switches the main model.

## Server, database, security

**26. How does the server know where one message ends?**

One JSON object per line. It reads with readline(1 MB + 1); a longer line gets too_large and the connection is closed.

**27. What happens if someone changes the bundle?**

checksum.txt is a sha256 over all 7 files. If one byte changes, from_files raises BundleError, deploy answers bad_bundle, and the old bundle stays. It is JSON only, so no code can be hidden in it (pickle could run code).

**28. How do many clients use the model at the same time?**

A thread per client, up to 20 (a semaphore). The bundle is swapped under a lock after the new filter is fully built, so a request never sees half a bundle. Writes to SQLite are under a lock too.

**29. Why hmac.compare_digest and not ==?**

== stops at the first different character, so the time leaks how much of the key is right. compare_digest takes the same time always.

**30. What is MVP and how did you test the presenter?**

The view only shows and calls the presenter; the presenter has all the logic and talks to the client. test_presenter uses a fake view that records the calls - no window is needed.
