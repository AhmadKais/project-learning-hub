# Defence answers - MatchPredict

## The problem

**1. What does MatchPredict do, in two sentences?**

For a match between two national teams it gives three probabilities - home win, draw, away win - from Elo ratings and a softmax model trained with gradient descent. It also plays whole tournaments thousands of times to give every team its chance to win; a training station builds the model and a TLS server answers journalists.

**2. Your model is right only 60% of the time. Why is that a success?**

Football is very random - even the favourite loses or draws about 40% of the time. Knowing nothing gives 47.7% (always 'home win'), and the main score is log loss: from 1.051 (frequencies) to 0.873. The proposal's targets were 0.90 and 57%, and both are met.

**3. Why three probabilities and not one prediction?**

A journalist needs to know how sure the model is. '48% Norway' and '85% Norway' are both 'Norway wins', but they tell a different story. Probabilities can also be checked (calibration), and they are what the tournament simulation needs.

## The data

**4. Where is the data from, and may you use it?**

International Football Results by Mart Jürisoo: 50,093 men's international matches from 1872 to November 2026. It is CC0 - public domain - so it may be copied and changed. It has no personal information.

**5. What did you do with teams whose names changed?**

A small table in config.RENAMES: Yugoslavia and Serbia and Montenegro become Serbia, Czechoslovakia becomes the Czech Republic. The dataset already put West Germany under Germany and the Soviet Union under Russia; East Germany (German DR) stays its own team and its rating freezes in 1990.

**6. Why do you split by years and not at random?**

In real life you predict tomorrow from yesterday. With a random split, a 2023 match could teach the model and a 2019 match test it - the model would learn from the future. So: train 1995-2015, validation 2016-2019, test 2020 on.

**7. Why does Elo start in 1872 if the model starts in 1995?**

A new team starts at 1500 and needs 20-30 matches before its rating means something. Running Elo over the 20,107 earlier matches means every team already has a stable rating in 1995. Those matches are never used to train the softmax.

**8. What is the most dangerous mistake in this project?**

Saving d after the update. The result has then already moved the ratings, so the feature contains the answer. In notebook 01 we did it on purpose: the test log loss 'improves' from 0.873 to 0.779 and accuracy to 65% - numbers that are impossible before a real match. test_no_future checks that d of a match does not depend on its result.

**9. What biases did you check?**

Small teams have few matches and less reliable ratings, so we measured the model per continent and per match kind. Africa is the hardest (log loss 0.926, many teams of close strength); South America the easiest (0.790). Friendlies are harder than tournament matches (0.896 against 0.865).

## Elo

**10. Do one Elo update on the board: 1800 at home against 1500, the away team wins, K = 40, H = 100.**

d = 1800 − 1500 + 100 = 400. E = 1 / (1 + 10^(−1)) = 0.909. S = 0. Change = 40 × (0 − 0.909) = −36.4. The home team goes to 1763.6, the away team to 1536.4.

**11. Why does the sum of the ratings never change?**

The home team gets +K(S − E) and the away team −K(S − E), the same number. So points only move between teams - test_elo_zero_sum checks it.

**12. Why do you say Elo is gradient descent?**

E is a sigmoid of d·ln10/400, so Elo is a logistic model. The derivative of the logistic loss with respect to the home rating is (E − S)·ln10/400. One SGD step with learning rate η gives R += η·ln10/400·(S − E) - exactly Elo with K = η·ln10/400. K = 40 is η ≈ 6,949. A test compares the derivative with a numeric one.

**13. What do K and H mean, and how did you choose them?**

K is the step size: too big and the rating jumps after every match, too small and it reacts slowly. H is home advantage in points. We tried K in {20, 30, 40, 60, 80} and H in {0, 50, 100, 150} and chose the lowest validation log loss: K = 40, H = 100. Every H = 0 row was near the bottom - ignoring home advantage is the biggest mistake.

**14. Did K by importance help?**

No. World Cup × 1.5 down to friendly × 0.5 sounds right, but its best (0.8921) lost to the best same-K (0.8905). Maybe our numbers are wrong - a grid over them is future work. A good idea has to pass the numbers.

## Softmax

**15. Why is Elo alone not enough?**

Elo gives one number, E, the expected points. It cannot say how much of that is draws: E = 0.5 can be all draws or half wins and half losses. The softmax learns the three probabilities from d. With 'Elo + a fixed 23.3% draw' the test log loss is 0.894; with the softmax, 0.873.

**16. Explain the softmax model and its gradient.**

Input z = [d/400, |d|/400]. Scores s = zW + b, W is 2 × 3. p = softmax(s). The loss is −ln p of the true outcome. Its derivative with respect to s is p − onehot(y), so dW = zᵀ(P − Y)/n and db = the column sums of (P − Y)/n. Then W −= lr·dW.

**17. How do you know your gradient is right?**

A gradient check: for each of the 9 numbers, (L(w + ε) − L(w − ε)) / 2ε with ε = 1e-5, compared with backward. The test demands a gap below 1e-6; the notebook shows about 1e-11.

**18. Does the |d| feature help?**

We measured it: without it the test log loss is 0.8725, with it 0.8726 - no difference. Softmax already makes the draw biggest near d = 0, because the draw's weight on d (0.027) lies between home (1.47) and away (−1.50). We kept it because the proposal promised it, and we report what we found.

**19. What does early stopping do in your training?**

After every epoch a callback looks at the validation loss. When it has not improved for 50 epochs it stops and puts back the best weights. Our run: best epoch 124, stopped at 174. The callbacks are an Observer: fit does not know what they do.

## Evaluation

**20. Why log loss as the main score?**

It scores the probabilities, not only the pick. The two Elo models have the same accuracy (60.4%) - they pick the same favourite - but log loss shows the softmax's probabilities are better (0.873 against 0.894). And log loss punishes a confident mistake hard, which is what a journalist must not get.

**21. What is calibration, and is your model calibrated?**

Calibrated means that of all matches where it says 70%, about 70% happen. We cut p(home) into 10 bins and compared: the points lie near the diagonal, but in the middle bins the model is 2-4 points too sure of the home team. Over all matches, away wins went up from 27.8% to 29.5% between the train and the test years.

**22. When did you look at the test years?**

Once, at the end, in evaluate.py, after K, H, the learning rate and the epochs were chosen on 2016-2019. If you look, change, and look again, the test years become validation years. The test loss (0.873) is lower than validation (0.891) - the years differ.

## The simulation

**23. How does the tournament simulation work?**

Every run plays the groups (3 points a win, 1 a draw, the top 2 go on) and then knockout rounds, picking every result with one random number from the model's neutral probabilities; a knockout draw is 50/50 penalties. After 10,000 runs a team's chance is its wins divided by 10,000. It takes 2.3 seconds; the target was 10.

**24. How sure is a chance of 24% after 10,000 runs?**

The standard error is √(p(1 − p)/n) = √(0.24 × 0.76 / 10,000) ≈ 0.43 points, so about ±0.9 points with two standard errors. The notebook runs 5 seeds and shows that spread.

**25. Your model gave Argentina 24% in 2022 and they won. Was it right?**

One tournament cannot say. A 24% team wins about one World Cup in four. Probabilities are checked over thousands of matches - that is the log loss and the calibration.

## The system

**26. Why two machines?**

Training needs the whole dataset, the database of runs and time; serving needs only the bundle and must always be up. Separating them means a training mistake cannot break the server, and the server holds no training data. They are two programs - one computer is enough to run both; a second computer is optional.

**27. How do you protect the model bundle?**

model.json goes with meta.json that holds its sha256. The server refuses a bundle whose hash does not match, writes a deployed bundle to a new folder, checks it, and only then swaps it in under a lock - a bad one leaves the old model working. It is JSON, never pickle, because unpickling can run code.

**28. How are passwords stored and the login protected?**

Only a random salt and scrypt(password, salt) - slow on purpose, so a stolen database is hard to crack. The comparison uses hmac.compare_digest; an unknown name is hashed against a dummy so the time does not reveal it. Five wrong tries lock the account for 15 minutes. A good login gets a random token that lives 60 minutes. The proposal said bcrypt; scrypt is the same idea and comes with Python.

**29. What stops a user from overloading the server?**

Simulations are capped at 50,000 runs and the groups are checked; a message is at most 8 KB; 20 messages a second per connection; 20 clients at most; a connection idle for 10 seconds is closed. The client connects again by itself once.

**30. Which design patterns did you use, and where?**

Strategy: OutcomeModel with three models behind one predict_proba. Observer: the training callbacks. Template Method: Stage.play with GroupStage and KnockoutStage. Repository: all the SQL in four repository classes. MVC: views only draw, controllers connect them to the server and to training.

**31. How do you know ml/ does not depend on the interface?**

A test reads every import in ml/ with the ast module and fails if it finds tkinter, socket, ssl, sqlite3, views, server or controllers. Another test checks that the views never import socket or SQL, and one checks that every file is at most 120 lines.

**32. Follow one click on 'Predict' all the way to the server and back. Which classes take part?**

PredictTab.predict reads the two teams and the ground -> ClientController.predict refuses a team that is not in the list -> MatchClient.send adds the token and writes one JSON line over TLS -> MatchServer.serve_client reads it (8 KB, 20 a second) -> MatchController.handle checks the token and the role -> predict: field checks the types, a team cannot play itself, Predictor.predict takes both ratings, the gap with H, the softmax -> PredictionRepository.add saves it in the history -> one line back -> PredictTab draws the three bars.

**33. Why does training run in a thread, and how do the epochs reach the chart without the thread touching the window?**

Elo over 50,000 matches and the softmax take seconds; in the window's thread the window would freeze. Tkinter is not thread safe, so only its own thread may change widgets. The LiveChart callback puts ('epoch', epoch, train_loss, val_loss) in a queue.Queue; TrainTab.poll runs every 200 ms with after(), empties the queue and redraws. The Train button is disabled until 'done' or 'error' arrives.

**34. What is a token, why does the client send it with every message, and what happens after 60 minutes?**

After a good login the server makes a random token (secrets) and keeps (name, role, expiry) in memory. The client sends the token instead of the password, so a new connection after a quiet minute still works and the password is kept nowhere. After 60 minutes Auth.who removes the token: the client gets 'unauthorized', ClientController forgets the client and the window shows the login form again.

**35. The server closes a connection after 10 quiet seconds. Why, and what does the client do?**

A client that connects and says nothing would hold a thread forever (an easy attack). MatchClient.send sees an empty answer or an OSError, closes, and tries once more on a new connection - with the token, so the journalist notices nothing.

**36. An admin sends a new result. What changes, what does not, and what happens when the server restarts?**

One Elo update moves the two teams' ratings at once; W and b do not change (only training changes them). save_ratings writes the new ratings into the server's bundle with a new sha256, so a restart keeps them. The predictions waiting for that match get their result. A new deploy brings the trained ratings back, so the match must be added to data/results.csv before the next training.

**37. Why is the sha256 in meta.json, if the server itself rewrites model.json after a result?**

The hash protects against a file that was changed by someone else or broken on the way - load_bundle refuses it. The server writes its own bundle and computes a new hash right away, in the same lock, so its own change is allowed and any other change is still caught.

**38. run_server.py builds Database, the repositories, Auth and MatchController and passes them in. What is this, and why?**

Dependency injection: an object gets its parts instead of making them. The tests give the controller an in-memory database, a fake clock for the lock and the tokens, and port 0 for the server - the same classes, no real files and no waiting 15 minutes.

**39. Why are there two folders, bundles/current and bundles/server?**

Machine A writes bundles/current after every training; machine B loads only bundles/server. A deploy sends the files over TLS; unpack writes them to a NEW folder, checks the sha256 and every key, and only then swaps it in under a lock. So the server never reads a half-written or broken bundle, and on one computer the two programs never touch each other's files.

**40. After every training the station writes about 66,000 ratings rows. How, and why so fast?**

RatingRepository.replace_all deletes the old rows and calls write_many: executemany inside ONE transaction, one commit to the disk instead of 66,000. Either all rows are saved or none. The index on (team, date) makes the chart of one team fast.

**41. What do check_same_thread=False, the lock in Database and PRAGMA foreign_keys do?**

The server's threads share one SQLite connection; Python's check is turned off, so a Lock makes every read and write take turns. foreign_keys=ON makes SQLite enforce REFERENCES - without it ON DELETE CASCADE (runs -> epochs) does nothing.

**42. Where is the look of the windows decided? How would you make the project yours?**

views/style.py: the colour lines at the top (pitch green, the two team colours), the named fonts, the ttk theme (Accent.TButton for the main button of each screen, tables with coloured headings) and the chart colours. Every window calls style.apply once.

**43. What is the difference between analyse.py, evaluate.py and the station window?**

analyse.py looks at the data before any model (the chapter about the data). evaluate.py is the experiment: the grids on the validation years, the baselines, the test years opened once, calibration, the World Cup 2022 - its tables go into the book. The station trains one setting interactively, shows the curves live and deploys. All three use the same ml/ code.
