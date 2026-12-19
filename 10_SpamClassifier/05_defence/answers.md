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

**29. How does the server check a key without ever comparing two keys with ==?**

check_key hashes the key it got with sha256 and asks SQLite for the row with that hash (role_of; key_hash is UNIQUE, so it has an index). A == between two keys stops at the first different character, so the time could tell an attacker how much of a guess is right. Here only hashes are looked up: a slightly faster or slower answer could at most tell how much of the HASH matches, and a hash gives no way back to a key. And the database holds no key at all - stealing it gives no working key.

**30. What is MVP and how did you test the presenter?**

The view only shows and calls the presenter; the presenter has all the logic and talks to the client. test_presenter uses a fake view that records the calls - no window is needed.

**31. Follow one click on 'Check' all the way to the server and back. Which classes take part?**

CheckTab's button -> Presenter.on_check (refuses an empty box) -> ScanClient.classify -> send adds the key and writes one JSON line over TLS -> SocketServer.serve_client reads it (1 MB, 120 a minute) -> Commands.handle checks cmd and check_key -> classify: SpamFilter.check (parse, features, the main model, the threshold, Explainer.top_reasons) -> ScanRepository.add saves the scan -> one line back -> Presenter -> MainWindow.show_verdict -> CheckTab draws the verdict, the bar and the words.

**32. Why does Retrain run in a thread, and how do the epochs reach the curve without the thread touching the window?**

Training takes seconds; in the window's thread the window would freeze. Tkinter is not thread safe. The FunctionCallback puts ('epoch', e, logs) in a queue.Queue; TrainTab.wait calls Presenter.poll every 200 ms with after(), which empties the queue and calls the view. The button is disabled until done or error.

**33. After an error the server closes the connection, and after 30 quiet seconds too. What does the app do?**

ScanClient.send closes its side after an error answer. Before the next message, or when the server closed a quiet connection (an empty answer or an OSError), it opens a new TLS connection and tries once more - the user notices nothing.

**34. Why is the Retrain tab in the user's app and not on the server?**

Training is machine A's job: the server only answers requests and must stay fast. The admin's app downloads the feedback (feedback_export), trains on its own computer, shows the new numbers next to the model now on the server, and only a deploy changes the server - after a person looked at the numbers.

**35. A user presses 'The verdict is wrong' twice. What happens?**

The first press sends the other label and the presenter forgets that verdict (self.last = None). The second press shows 'check a message first - each verdict can be marked once', so one message is never counted twice - in the training data or in the 5% alert.

**36. How does the feedback get into training without ever touching the test part?**

train_bundle builds held_out from the validation and test texts and drops every feedback message that is in it. Only training messages and new feedback are learned from; the validation and test parts stay exactly the same, so the numbers can be compared.

**37. run_server.py builds the database, the repositories, ModelHolder and Commands and passes them in. What is this, and why?**

Dependency injection: an object gets its parts instead of making them. The tests give Commands an in-memory database and a test bundle and start the server on port 0 - the same classes, no real files.

**38. What do check_same_thread=False, LOCK and PRAGMA foreign_keys do?**

The server's threads share one SQLite connection; Python's check is turned off, so LOCK makes the writers take turns. foreign_keys=ON makes SQLite enforce REFERENCES: a feedback row cannot point to a scan that does not exist.

**39. Why does the scans table keep only 500 characters of a message?**

Privacy: the history and the feedback need enough text to recognise the message and retrain on it, not the whole private message. Less data kept = less data to lose.

**40. Where is the look of the window decided? How would you make the project yours?**

view/style.py: the colour lines at the top (indigo, red for spam, green for a real message), the named fonts, the ttk theme (Accent.TButton for the main button of each screen, tables with coloured headings) and the chart colours. The window calls style.apply once.

**41. What is the difference between tune.py, train.py and evaluate.py?**

tune.py searches the settings with 5-fold CV on the training and validation parts. train.py trains with the chosen settings and writes the bundle. evaluate.py opens the locked test part ONCE at the end, against the targets. Tuning after seeing the test part would make the test number a lie.

**42. What happens on the server when a deploy arrives with one changed byte?**

ModelBundle.from_files computes the checksum over all the files and compares it with checksum.txt; they differ, so it raises BundleError -> 'bad_bundle'. Nothing was saved and the ModelHolder still holds the old filter, so every user keeps working.
