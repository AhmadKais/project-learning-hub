# 00 · What SpamClassifier does

## Words you need

| Word | Meaning |
|---|---|
| spam | an unwanted message: prizes, "click here", fake deliveries, scams |
| ham | a normal, wanted message (the opposite of spam) |
| classifier | a program that puts each input into one of a few classes |
| false positive (FP) | a good message that was marked as spam - the **expensive** mistake |
| false negative (FN) | a spam that got through - annoying, but cheaper |
| bundle | the folder with everything the server needs to classify: vocabulary, models, threshold |

## The problem

Every day people get SMS and e-mails that try to sell, cheat or steal. SpamClassifier reads a
message and answers: **spam or ham, with what probability, and why** ("mainly because of
the words claim, prize, call").

The two mistakes do not cost the same. A spam that gets through costs one second of
annoyance. A good message that is hidden in the spam folder (a job offer, a bill, a message
from your doctor) can cost a lot. So the project promises **precision >= 0.98**: of the
messages we call spam, at least 98% really are spam.

## The whole system on one page

```
 machine A (training)                 machine B (server)              the user's computer
 --------------------                 ------------------              -------------------
 data/SMSSpamCollection               run_server.py                   run_app.py (Tkinter)
   -> clean, split 70/15/15            TLS socket, thread/client        tab 1: check a message
   -> TF-IDF + 7 hand features         bundle in memory    <-- JSON --  tab 2: retrain
   -> Naive Bayes + LogReg             SQLite: scans,                   tab 3: compare models
   -> threshold, CV, bundle/  --deploy-->       feedback
```

The three columns are three programs. One computer is enough: run each in its own terminal
(the steps: [`07_guide/run_it.md`](../07_guide/run_it.md)); a second computer is optional.

1. **Training (machine A)** reads 5,171 labelled SMS, learns two models from scratch, chooses a
   threshold and writes a bundle of JSON files signed with sha256.
2. **The server (machine B)** loads the bundle and answers `classify` requests over TLS. It saves
   every scan and every "the verdict is wrong" click in SQLite.
3. **The app** shows the verdict and the reasons, sends feedback, and can retrain with the
   feedback and deploy the new bundle.

## The two models

| | Naive Bayes (main) | Logistic regression (second) |
|---|---|---|
| idea | count how often each word appears in spam and in ham | learn one weight per word with gradient descent |
| training | one pass, counting - under a second | 60-90 epochs with mini-batches |
| explanation | the log-odds of each word - very clear | the weight of each word |
| our CV F1 | 0.936 ± 0.012 | 0.939 ± 0.011 |

The proposal chose Naive Bayes as the main model because its explanation is the clearest.
Logistic regression came out a little better - that is a **result to report**, not a failure.

## In real life

Gmail, Outlook and phone companies all filter spam. The first big spam filters (2002,
Paul Graham's "A Plan for Spam") were Naive Bayes - the same algorithm you write here.

## Common mistakes

- Measuring the model on messages it trained on. The test part is locked until the end.
- Thinking 97% accuracy is good: 87% of the messages are ham, so "always ham" already gets 87%.
- Lowercasing before counting capital letters - then caps_ratio is always 0.
