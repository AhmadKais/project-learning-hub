# Defence answers - CreditDefault

## The problem

**1. What does CreditDefault do, in two sentences?**

It gives every credit-card customer the chance that he will not pay next month, and builds a risk list of the riskiest 10% with three reasons each, so a small team of agents knows whom to call first. Two models are written from scratch with numpy - logistic regression and a small network - and the system runs on a training station and a TLS server.

**2. 'Everyone pays' is right 77% of the time. Why is your model better, if its accuracy is about 79%?**

Because 'everyone pays' finds nobody - and finding the customers in danger is the whole job. Accuracy hides that when one answer is rare. The main measure is AUC (0.5 for 'everyone pays', 0.7758 for our network on the test customers), and at our threshold we find 56% of the defaulters by calling 24% of the customers.

**3. Why a risk and not just yes / no?**

The bank has a limited number of agents. A risk lets it sort the customers and call from the top. It also lets the threshold move with the prices: if a missed debt becomes more expensive, the same model calls more people without retraining.

## The data

**4. Where is the data from, and may you use it?**

Default of Credit Card Clients, Yeh and Lien (2009), UCI Machine Learning Repository, under CC BY 4.0 - we may use and change it if we give credit. 30,000 customers of a bank in Taiwan, April-September 2005. It is already anonymous: no names, no ID numbers.

**5. What did you do with EDUCATION = 5 or MARRIAGE = 0?**

Nobody explained those codes, so we do not guess what they mean. They all become 'other' (code 0), and the book says so. We do not drop those customers: they are real customers, and the server will see such codes too.

**6. Why a random split here, when other projects must split by time?**

All the customers are from the same six months and the answer is the same month (October) for everyone, so no customer is 'in the future' of another. A random split with seed 42 is fair and repeatable. If we had several years, we would train on the old ones and test on the new.

**7. Which field says the most, and how do you know?**

This month's status, PAY_0: two months late, and 69.1% do not pay, against 13% for customers with no delay. Its correlation with DEFAULT is +0.325, the highest. After training, the logistic model's biggest weight is months_late, which is built from the same statuses.

**8. What is the most dangerous mistake in this project?**

Letting information that is not known before October into the model, or letting the test customers into any decision. For example: scaling with the mean of all 30,000 customers, or choosing the threshold on the test customers. The number would look better and would not be true.

## Features

**9. Why the signed log and not a normal log?**

The amounts are very skewed, so we shrink them with a log - but 590 customers have a negative bill (a credit), and log of a negative number does not exist. sign(x)·log(1 + |x|) keeps the sign, keeps 0 at 0, and shrinks big numbers. test_preprocessor checks −9 → −2.303.

**10. Why is EDUCATION one-hot but PAY_0 a number?**

EDUCATION is a code: high school (3) is not three times graduate school (1). PAY_0 is a real amount of months: 3 months late really is worse than 1.

**11. What are the trend features, and did they help?**

delay_trend (now minus the mean of the 5 months before), months_late (how many of the 6 months were late), bill_to_limit (this bill / the limit). The analysis showed that a growing delay is dangerous (32.6% against 17.8%), and a line cannot see 'growing' from six columns. Validation AUC: logistic 0.7544 → 0.7685, network 0.7754 → 0.7872.

**12. Why is the scaling fitted on the training customers only?**

The mean and std are learned numbers, like weights. If the validation or test customers took part, a little of them would be inside the model, and their scores would not be honest. The same mean and std go into the bundle, so the server scales a new customer exactly like the training did.

## Logistic regression

**13. Write the model, the loss and the gradient.**

p = σ(x·w + b). Loss = −mean[y ln p + (1−y) ln(1−p)] + λ/2·Σw². With e = (p − y)/n: dw = Xᵀe + λw, db = Σe. One step: w ← w − lr·dw.

**14. Do one step on the board: x = [1, 2], w = [0.5, −0.25], b = 0, y = 1, lr = 0.1.**

z = 0 → p = 0.5 → loss 0.693. e = −0.5. dw = [−0.5, −1], db = −0.5. New w = [0.55, −0.15], b = 0.05. Now z = 0.3, p = 0.574, loss 0.554 - lower.

**15. How do you know your gradient is right?**

The gradient check: move one weight by ε = 1e-6 both ways, (L(w+ε) − L(w−ε))/2ε, and compare with backward. The relative gap must be below 1e-5 (the proposal's target); ours is about 1e-9. And test_sklearn_match: scikit-learn gets test AUC 0.7529 on the same features, ours 0.7531.

**16. Explain AUC to someone who is not a programmer.**

Take one customer who did not pay and one who paid. AUC is how often the model gave the first one the higher risk. 0.5 is a coin, 1.0 is perfect. It does not depend on a threshold, so it compares models before we decide whom to call.

**17. Why is the weight of PAY_4 negative? Is being late good?**

No. months_late already counts that month, so PAY_4 only corrects it a little. When features overlap, one weight alone does not tell the story. That is why the reasons use weight × the customer's own value, and only the ones that push the risk up.

## The threshold and tuning

**18. Why not a threshold of 0.5?**

Only 22% do not pay, so the model rarely says more than 0.5. At 0.5 the network finds only 37% of the defaulters. The threshold must come from what a mistake costs, not from a round number.

**19. How did you choose the threshold?**

A call costs 10, a missed debt 50 (in config.py). cost(t) = calls × 10 + missed × 50. ThresholdPicker tries 0.01 to 0.99 on the validation customers and takes the cheapest; on a tie the higher one. We got 0.33: cost 32,120, against 45,000 for calling everyone and 51,400 for calling nobody.

**20. What happens if a missed debt costs 1,000?**

The threshold falls to 0.03 and we call 99% of the customers - every call is cheap next to a lost debt. That is the proposal's example. The threshold changes with the prices; the weights do not.

**21. Which settings did you tune, and on what?**

Logistic: lr {0.5, 1, 2} × λ {0, 0.001, 0.01} → lr 1.0, λ 0. Network: hidden {8, 16, 32} × lr {0.01, 0.05} → 8, 0.05. Early stopping and the threshold too. All on the validation customers; the test customers were opened once at the end.

**22. What is a callback, and why use them?**

An object that train() calls after every epoch with the logs (the Observer pattern). HistoryLogger saves the epochs to the database, EarlyStopping stops when the validation loss stops improving and restores the best weights, LiveChart sends the epoch to the window. train() does not need to know any of them.

## The network, fairness and reasons

**23. Why a network, and was it worth it?**

A hidden layer can see combinations ('late AND near the limit'), which a line cannot - the XOR test shows it. On our customers: validation 0.7872 against 0.7685, test 0.7758 against 0.7531. We decided before looking that it must be 0.01 better to be the main model; it is 0.019, so the network decides the risk.

**24. Write backward for the network.**

e = (p − y)/n. dw2 = hᵀe, db2 = Σe. dh = outer(e, w2) · (h > 0). dW1 = Xᵀdh, db1 = column sums of dh. Plus λ·W1, λ·w2. The gradient check covers all four.

**25. Did you try class weights?**

Yes - the proposal asked. A defaulter counted 3.58 times. AUC went up by 0.003 and the cost down by 1%, but the mean risk doubled (0.44 against a real 0.23), so the agent would see risks that are not real chances. We train without weights and let the threshold balance. On the way we found that weights need a smaller learning rate - with the same rate the weighted model stopped at epoch 2.

**26. Is your model fair?**

We measured: for every sex, age band and marriage status, AUC, the share called, FPR and FNR. With sex, age and marriage in the model, payers who are men were called for nothing 28.5% of the time against 19.5% for women. Without them the AUC did not drop (0.7743 → 0.7758) and that gap fell to 2.4%. So they are out. The FNR gap by age is still 9.9%, and we write that honestly.

**27. Where do the three reasons come from?**

From the logistic model: each feature adds weight × the customer's scaled value. We take the three biggest that push the risk up, and turn them into the agent's words ('2 months late now', 'low credit limit (20,000)'). The risk comes from the network - that is a limit: on some customers the two models disagree.

## The system and security

**28. What is in the bundle, and why is it safe?**

model.json: the version, the main model, the threshold, the preprocessor's mean and std, and both models' weights. meta.json: the date, the results and the sha256 of model.json. The server checks the hash, the keys, the shapes and the threshold; one changed byte is refused. JSON, never pickle - unpickling can run code.

**29. What happens when a manager deploys a broken bundle?**

The server writes it to a new folder and checks it there. It is refused with an error, the folder is deleted, and the old model keeps answering - test_bad_bundle_refused_old_model_stays.

**30. How do you protect the customers' privacy?**

The data is anonymous. The server stores only an internal number (C and digits - a regular expression refuses a name), never a name or ID number. Every export is written in the exports table. The connection is TLS, and only logged-in agents see the list.

**31. How do you protect the passwords?**

Only a bcrypt hash is stored, with its salt inside. An unknown name is checked against a dummy hash so the time does not tell whether the name exists. Five wrong tries lock the account for 15 minutes. A login gives a random token that lives 60 minutes.

**32. Two agents press 'I called' on the same customer. What happens?**

The UPDATE has WHERE contacted_by IS NULL, so only the first one changes the row; the second gets marked = false and the app tells the agent that someone else already called. A new month's score keeps contacted_by too.

**33. Which design patterns did you use?**

Strategy (Classifier: EveryonePays, LogisticGD, SmallMLP), Observer (the callbacks), Repository (RunRepository, ScoreRepository, UserRepository), Facade (ScoringService.score hides check, risk, decision and reasons), and MVC in the windows. A test checks that ml/ never imports tkinter, socket or sqlite3, and that the views never import ml/, SQL or sockets.

**34. Follow one click on 'Score' in the agent's window all the way to the server and back. Which classes take part?**

CustomerTab.score reads the boxes -> DeskController.score turns the texts into whole numbers (to_customer; a bad box raises ServerError with the field) -> CreditClient.send adds the token and writes one JSON line over TLS -> CreditServer.serve_client reads it (8 KB limit, 20 per second) -> CreditController.handle checks the token and the role -> score: ScoringService.score checks the 23 fields, transforms them with the preprocessor, gets the main model's risk, compares it with the threshold and asks the Explainer for 3 reasons; with a customer number ScoreRepository.save_many saves it -> the answer goes back as one line -> CustomerTab shows the risk, the decision and the reasons.

**35. Why does training run in a thread, and how do the epochs reach the chart without the thread touching the window?**

Training takes seconds; in the window's thread the window would freeze. Tkinter is not thread safe, so only its own thread may change widgets. The LiveChart callback puts ('epoch', model, epoch, logs) in a queue.Queue; TrainTab.poll runs every 300 ms with after(), empties the queue and redraws. The Train button is disabled until 'done' or 'error' arrives.

**36. What is a token, why does the client send it with every message, and what happens after 60 minutes?**

After a good login the server makes a random token (secrets) and keeps (name, role, expiry) for it in memory. The client sends the token instead of the password, so a new connection after a quiet minute still works and the password is not kept anywhere. After 60 minutes Auth.who refuses the token: the client gets 'unauthorized', DeskController forgets the client and the window shows the login form again.

**37. The server closes a connection after 10 quiet seconds. Why, and what does the client do?**

A client that connects and says nothing would hold a thread forever (an easy attack). The client's send sees an empty answer or an OSError, closes, and tries once more on a new connection - with the token, so the agent notices nothing.

**38. How does the server limit clients and messages?**

BoundedSemaphore(20): a 21st client gets 'busy'. Each connection may send 20 messages a second ('slow_down'), lines of 8 KB ('too_large'; a logged-in manager may send 2 MB for a bundle), and 10 seconds of silence close it.

**39. run_server.py builds Database, UserRepository, Auth, ScoreRepository and CreditController and passes them in. What is this, and why?**

Dependency injection: an object gets its parts instead of making them. The tests give the controller an in-memory database, a fake clock for the lock, and port 0 for the server - the same classes, no real files and no waiting 15 minutes.

**40. Why are there two folders, bundles/current and bundles/server?**

Machine A writes bundles/current after every training; machine B loads only bundles/server. A deploy sends the files over TLS; unpack writes them to a NEW folder, checks the sha256 and every key, and only then swaps it in under a lock. So the server never reads a half-written or broken bundle, and on one computer the two programs never touch each other's files.

**41. Why does score_month.py save 4,500 rows with write_many and not with 4,500 writes?**

Every write is a transaction and a commit to the disk. write_many does all rows in ONE transaction: much faster, and either all rows are saved or none.

**42. What do check_same_thread=False, the lock in Database and PRAGMA foreign_keys do?**

The server's threads share one SQLite connection; Python's check is turned off, so a Lock makes every read and write take turns. foreign_keys=ON makes SQLite enforce REFERENCES - without it ON DELETE CASCADE does nothing.

**43. A customer is scored again next month. What happens to 'called by'?**

save_many is an upsert: ON CONFLICT(customer_ref) DO UPDATE changes the risk, call, reasons and version, but not contacted_by - the agent's work is kept.

**44. Where is the look of the windows decided? How would you make the project yours?**

views/style.py: the 5 colour lines at the top, the named fonts, the ttk theme (Accent.TButton for the main button of each screen, tables with coloured headings) and the chart colours. Every window calls style.apply once.

**45. What is the difference between analyse.py, evaluate.py and the station window?**

analyse.py looks at the data before any model (the chapter about the data). evaluate.py is the experiment: the grids on validation, trend or not, the threshold, and the test customers opened once - its tables go into the book. The station trains one setting interactively, shows the curves live and deploys. All three use the same ml/ code.
