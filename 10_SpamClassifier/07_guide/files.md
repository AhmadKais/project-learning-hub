# Every file of SpamClassifier

Made by `tools/make_files_map.py` from the code itself - so it is always up to date.
**given** = it is complete in `starter/`, read it and understand it (you will be asked about it).
**you - stage N** = it is empty in `starter/`; the step-by-step help is in [`06_solve/`](../06_solve/README.md).
The ready-made parts are explained in words in [`given_code.md`](given_code.md).

## The folders

| Folder | Files | What is in it |
|---|---|---|
| `./` | 8 | the programs you run, the settings, the one-time tools |
| `data_access/` | 6 | the database: one class per table, SQL only here |
| `model/` | 18 | the machine learning: data, features, models, training, measuring |
| `presenter/` | 3 | between the windows and the rest: the windows call only these |
| `server/` | 5 | the TLS server: sockets, threads, the commands, logins and keys |
| `tests/` | 18 | the automatic tests (pytest) |
| `view/` | 6 | the windows (Tkinter): they show things and call a controller, nothing more |

## `./`

### `add_key.py` (20 lines) - given

Machine B: make an access key. python add_key.py dana [client|admin] The key is printed ONCE - the server stores only its sha256.

### `config.py` (21 lines) - given

Read config.yaml once. Paths become absolute.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `load` | function | given | [explained here](given_code.md#configpy) |

### `deploy.py` (21 lines) - given

Machine A -> machine B: send the bundle with the admin key. python deploy.py [server-ip]

### `evaluate.py` (25 lines) - given

The final measurement on the locked test part. Run it ONCE, at the end.

### `run_app.py` (16 lines) - given

The user's computer: python run_app.py [server-ip]

### `run_server.py` (30 lines) - given

Machine B: python run_server.py [listen-ip]

### `train.py` (36 lines) - given

Machine A: train both models and write the bundle. python train.py [feedback.csv]

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `read_feedback` | function | given | [explained here](given_code.md#trainpy) |
| `main` | function | given | [explained here](given_code.md#trainpy) |

### `tune.py` (22 lines) - given

Machine A: python tune.py (a few minutes) - prints every trial and the best settings.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `show` | function | given | [explained here](given_code.md#tunepy) |

## `data_access/`

### `data_access/__init__.py` (0 lines) - given

-

### `data_access/db.py` (17 lines) - given

Open the SQLite file with foreign keys on.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `connect` | function | given | [explained here](given_code.md#data_accessdbpy) |

### `data_access/feedback_repo.py` (42 lines) - **you write parts of it**

All SQL for the feedback table.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `FeedbackRepository` | class | given | [explained here](given_code.md#data_accessfeedback_repopy) |
| `FeedbackRepository.__init__` | constructor | given | [explained here](given_code.md#data_accessfeedback_repopy) |
| `FeedbackRepository.add` | function | given | [explained here](given_code.md#data_accessfeedback_repopy) |
| `FeedbackRepository.pending` | function | **you - stage 7a** | Feedback not used for training yet, with the message excerpt. |
| `FeedbackRepository.mark_used` | function | given | [explained here](given_code.md#data_accessfeedback_repopy) |
| `FeedbackRepository.false_positives` | function | given | [explained here](given_code.md#data_accessfeedback_repopy) |
| `FeedbackRepository.error_rate_last_week` | function | **you - stage 7a** | Share of last week's scans that users marked as wrong. |

### `data_access/key_repo.py` (18 lines) - given

All SQL for the access keys. Only the sha256 of a key is stored, never the key.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `KeyRepository` | class | given | [explained here](given_code.md#data_accesskey_repopy) |
| `KeyRepository.__init__` | constructor | given | [explained here](given_code.md#data_accesskey_repopy) |
| `KeyRepository.add` | function | given | [explained here](given_code.md#data_accesskey_repopy) |
| `KeyRepository.role_of` | function | given | [explained here](given_code.md#data_accesskey_repopy) |

### `data_access/run_repo.py` (44 lines) - given

All SQL for training_runs, metrics and vocabulary_stats (machine A).

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `RunRepository` | class | given | [explained here](given_code.md#data_accessrun_repopy) |
| `RunRepository.__init__` | constructor | given | [explained here](given_code.md#data_accessrun_repopy) |
| `RunRepository.add` | function | given | [explained here](given_code.md#data_accessrun_repopy) |
| `RunRepository.top_tokens` | function | given | [explained here](given_code.md#data_accessrun_repopy) |
| `RunRepository.last_metrics` | function | given | [explained here](given_code.md#data_accessrun_repopy) |

### `data_access/scan_repo.py` (40 lines) - **you write parts of it**

All SQL for the scans table.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `ScanRepository` | class | given | [explained here](given_code.md#data_accessscan_repopy) |
| `ScanRepository.__init__` | constructor | given | [explained here](given_code.md#data_accessscan_repopy) |
| `ScanRepository.add` | function | **you - stage 7a** | v is a Verdict. Only the first 500 characters of the message are kept. |
| `ScanRepository.get` | function | given | [explained here](given_code.md#data_accessscan_repopy) |
| `ScanRepository.history` | function | **you - stage 7a** | The last scans, newest first, at most limit rows, only spam or only ham when verdict is given. |
| `ScanRepository.count_since` | function | given | [explained here](given_code.md#data_accessscan_repopy) |

## `model/`

### `model/__init__.py` (0 lines) - given

-

### `model/bundle.py` (78 lines) - **you write parts of it**

The model bundle: a folder of JSON files signed with a sha256 checksum (never pickle).

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `BundleError` | class | given | [explained here](given_code.md#modelbundlepy) |
| `checksum` | function | **you - stage 6** | files: {name: text}. One sha256 over all files in a fixed order. |
| `ModelBundle` | class | given | [explained here](given_code.md#modelbundlepy) |
| `ModelBundle.__init__` | constructor | given | [explained here](given_code.md#modelbundlepy) |
| `ModelBundle.to_files` | function | given | [explained here](given_code.md#modelbundlepy) |
| `ModelBundle.save` | function | given | [explained here](given_code.md#modelbundlepy) |
| `ModelBundle.from_files` | function | **you - stage 6** | Refuse (BundleError) when a file is missing, when the checksum does not match, when the hand features are not the ones in the code, or when the vector size is wrong. Otherwise build the features, the two models and the bundle. |
| `ModelBundle.load` | function | given | [explained here](given_code.md#modelbundlepy) |

### `model/callbacks.py` (64 lines) - **you write parts of it**

Callbacks watch the training (Observer).

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Callback` | class | given | [explained here](given_code.md#modelcallbackspy) |
| `Callback.on_epoch_end` | function | given | Called after every epoch. |
| `Callback.on_train_end` | function | given | [explained here](given_code.md#modelcallbackspy) |
| `LossLogger` | class | given | [explained here](given_code.md#modelcallbackspy) |
| `LossLogger.__init__` | constructor | given | [explained here](given_code.md#modelcallbackspy) |
| `LossLogger.on_epoch_end` | function | given | [explained here](given_code.md#modelcallbackspy) |
| `Checkpoint` | class | given | Keep the weights of the epoch with the lowest validation loss. |
| `Checkpoint.__init__` | constructor | given | [explained here](given_code.md#modelcallbackspy) |
| `Checkpoint.on_epoch_end` | function | **you - stage 5** | When val_loss is the best so far, remember it, the epoch, and a COPY of w and b. |
| `Checkpoint.on_train_end` | function | given | [explained here](given_code.md#modelcallbackspy) |
| `EarlyStopping` | class | given | [explained here](given_code.md#modelcallbackspy) |
| `EarlyStopping.__init__` | constructor | given | [explained here](given_code.md#modelcallbackspy) |
| `EarlyStopping.on_epoch_end` | function | **you - stage 5** | When val_loss is better than the best, reset the wait; otherwise wait += 1, and after patience bad epochs set model.stop = True. |
| `FunctionCallback` | class | given | Calls any function, for example to send the epoch to the screen. |
| `FunctionCallback.__init__` | constructor | given | [explained here](given_code.md#modelcallbackspy) |
| `FunctionCallback.on_epoch_end` | function | given | [explained here](given_code.md#modelcallbackspy) |

### `model/classifier.py` (28 lines) - given

Both models have the same face (Strategy): fit, predict_proba, weights.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `sigmoid` | function | given | [explained here](given_code.md#modelclassifierpy) |
| `Classifier` | class | given | [explained here](given_code.md#modelclassifierpy) |
| `Classifier.fit` | function | given | Learn from the training matrix. |
| `Classifier.predict_proba` | function | given | P(spam) for every row. |
| `Classifier.weights` | function | given | One number per feature: positive = spam, negative = ham. |
| `Classifier.to_dict` | function | given | Everything needed to rebuild the model, for JSON. |

### `model/comparator.py` (60 lines) - **you write parts of it**

Compare the two models with 5-fold cross-validation: mean and std of every metric.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `stratified_folds` | function | **you - stage 6** | k parts with the same share of spam; each part is the test once. |
| `ModelComparator` | class | given | [explained here](given_code.md#modelcomparatorpy) |
| `ModelComparator.__init__` | constructor | given | [explained here](given_code.md#modelcomparatorpy) |
| `ModelComparator.run_fold` | function | given | [explained here](given_code.md#modelcomparatorpy) |
| `ModelComparator.cross_validate` | function | **you - stage 6** | For every fold call run_fold and collect precision, recall, f1 and auc of every model. Return {model: {metric: [mean, std]}}. Call on_fold(k, result) after every fold if it is given. |

### `model/data.py` (35 lines) - **you write parts of it**

Load the messages, remove duplicates, and split 70/15/15 by class.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `load_messages` | function | **you - stage 1** | Read the file line by line: "ham<TAB>text" or "spam<TAB>text". Skip a line with a bad label or an empty text, and skip a text you have already seen (an exact duplicate could land in train AND in test). Return the list of texts and a numpy array of labels (1 = spam, 0 = ham). |
| `stratified_split` | function | **you - stage 1** | Every part keeps the same share of spam. |
| `overlap` | function | **you - stage 1** | How many texts are in both parts - must be 0. |

### `model/email_parser.py` (45 lines) - **you write parts of it**

Split a raw message into subject and body, and measure it before cleaning.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Message` | class | given | [explained here](given_code.md#modelemail_parserpy) |
| `split_headers` | function | **you - stage 2** | Email: headers, a blank line, then the body. SMS: only a body. |
| `parse` | function | **you - stage 2** | Build a Message. Measure caps_ratio (capital letters / all letters) BEFORE anything is lowercased. Count the HTML tags and remove them. Count the links and put URLTOKEN in their place; money becomes MONEYTOKEN and long numbers PHONETOKEN. text = subject + body after these changes; raw = the body without the tags. |

### `model/explainer.py` (23 lines) - **you write parts of it**

Why this verdict: the five features that pushed the most.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Explainer` | class | given | [explained here](given_code.md#modelexplainerpy) |
| `Explainer.__init__` | constructor | given | [explained here](given_code.md#modelexplainerpy) |
| `Explainer.top_reasons` | function | **you - stage 6** | contribution = the feature value * the model weight. Return the k features with the biggest |contribution| (not 0) as {"token", "weight"} with the weight rounded to 2 digits. |
| `sentence` | function | given | [explained here](given_code.md#modelexplainerpy) |

### `model/features.py` (66 lines) - **you write parts of it**

TF-IDF on words and word pairs, plus the seven hand features.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `FeatureEngineer` | class | given | [explained here](given_code.md#modelfeaturespy) |
| `FeatureEngineer.__init__` | constructor | given | [explained here](given_code.md#modelfeaturespy) |
| `FeatureEngineer.fit` | function | **you - stage 3** | Learn the vocabulary, the IDF and the hand-feature scale from TRAIN messages. |
| `FeatureEngineer.tfidf_row` | function | **you - stage 3** | For one message: tf = count of the token / number of tokens, value = tf * idf, only for tokens in the vocabulary. Divide by the length of the vector (L2) so long and short messages are equal. Return (columns, values). |
| `FeatureEngineer.transform` | function | **you - stage 3** | Build a scipy sparse matrix (csr) with one row per message: the TF-IDF columns, then the 7 hand features divided by hand_max and clipped to [0, 1]. |
| `FeatureEngineer.feature_names` | function | given | [explained here](given_code.md#modelfeaturespy) |
| `FeatureEngineer.to_dict` | function | given | [explained here](given_code.md#modelfeaturespy) |
| `FeatureEngineer.from_dict` | function | **you - stage 3** | The opposite of to_dict: build a FeatureEngineer from the saved vocabulary, idf and hand_max. |

### `model/hand_features.py` (74 lines) - **you write parts of it**

Seven features that do not come from counting words (Template Method).

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Feature` | class | given | [explained here](given_code.md#modelhand_featurespy) |
| `Feature.value` | function | given | [explained here](given_code.md#modelhand_featurespy) |
| `Feature.compute` | function | given | [explained here](given_code.md#modelhand_featurespy) |
| `CapsRatio` | class | given | [explained here](given_code.md#modelhand_featurespy) |
| `CapsRatio.compute` | function | given | [explained here](given_code.md#modelhand_featurespy) |
| `ExclamationCount` | class | given | [explained here](given_code.md#modelhand_featurespy) |
| `ExclamationCount.compute` | function | given | [explained here](given_code.md#modelhand_featurespy) |
| `MessageLength` | class | given | [explained here](given_code.md#modelhand_featurespy) |
| `MessageLength.compute` | function | given | [explained here](given_code.md#modelhand_featurespy) |
| `DigitRatio` | class | given | [explained here](given_code.md#modelhand_featurespy) |
| `DigitRatio.compute` | function | **you - stage 2** | Digits / all characters of msg.raw (0 when the message is empty). |
| `UrlCount` | class | given | [explained here](given_code.md#modelhand_featurespy) |
| `UrlCount.compute` | function | given | [explained here](given_code.md#modelhand_featurespy) |
| `TriggerWordCount` | class | given | [explained here](given_code.md#modelhand_featurespy) |
| `TriggerWordCount.compute` | function | **you - stage 2** | How many words of msg.raw (lowercase letters only) are in the LURE set. |
| `UniqueWordRatio` | class | given | [explained here](given_code.md#modelhand_featurespy) |
| `UniqueWordRatio.compute` | function | **you - stage 2** | Different words / all words (0 when there are no words). |
| `hand_vector` | function | given | [explained here](given_code.md#modelhand_featurespy) |

### `model/logreg.py` (73 lines) - **you write parts of it**

Logistic regression trained with mini-batch gradient descent, from scratch.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `LogRegClassifier` | class | given | [explained here](given_code.md#modellogregpy) |
| `LogRegClassifier.__init__` | constructor | given | [explained here](given_code.md#modellogregpy) |
| `LogRegClassifier.forward` | function | **you - stage 5** | p = sigmoid(X @ w + b) for every row. |
| `LogRegClassifier.loss` | function | **you - stage 5** | Mean cross-entropy (clip p to [1e-12, 1 - 1e-12]) plus lam * sum(w^2). |
| `LogRegClassifier.backward` | function | **you - stage 5** | g = (p - y) / n.  dw = X.T @ g + 2 * lam * w,  db = sum of g. Save them in self.dw and self.db. |
| `LogRegClassifier.step` | function | **you - stage 5** | w = w - lr * dw,  b = b - lr * db. |
| `LogRegClassifier.fit` | function | **you - stage 5** | Start from zeros. Every epoch: shuffle the rows, and for every batch of self.batch rows call backward and step. After the epoch build logs (train_loss, and with a validation part val_loss and val_auc), call on_epoch_end of every callback, and stop when self.stop is True. At the end call on_train_end of every callback. |
| `LogRegClassifier.predict_proba` | function | given | [explained here](given_code.md#modellogregpy) |
| `LogRegClassifier.weights` | function | given | [explained here](given_code.md#modellogregpy) |
| `LogRegClassifier.to_dict` | function | given | [explained here](given_code.md#modellogregpy) |
| `LogRegClassifier.from_dict` | function | given | [explained here](given_code.md#modellogregpy) |

### `model/metrics.py` (52 lines) - **you write parts of it**

Precision, recall, F1 and AUC for the spam class.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `confusion` | function | **you - stage 5** | Count tp, fp, fn, tn when every p >= t is called spam. |
| `precision_recall` | function | **you - stage 5** | precision = tp / (tp + fp) (1.0 when nothing is called spam), recall = tp / (tp + fn). |
| `f1` | function | given | [explained here](given_code.md#modelmetricspy) |
| `auc` | function | **you - stage 5** | The chance that a random spam gets a higher p than a random ham. Rank all p (pandas rank gives ties the mean rank), then (sum of the spam ranks - n1(n1+1)/2) / (n1 * n0). |
| `report` | function | given | [explained here](given_code.md#modelmetricspy) |
| `pr_curve` | function | given | [explained here](given_code.md#modelmetricspy) |
| `roc_curve` | function | given | [explained here](given_code.md#modelmetricspy) |

### `model/naive_bayes.py` (44 lines) - **you write parts of it**

Multinomial Naive Bayes, written from scratch.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `NBClassifier` | class | given | [explained here](given_code.md#modelnaive_bayespy) |
| `NBClassifier.__init__` | constructor | given | [explained here](given_code.md#modelnaive_bayespy) |
| `NBClassifier.fit` | function | **you - stage 4** | log_prior = log of the share of ham and of spam. For each class sum the feature values of its rows, add alpha to every sum (Laplace, so no word has probability 0), divide by the total of the class and take the log. Keep a 2 x d array in self.log_prob. |
| `NBClassifier.scores` | function | **you - stage 4** | log P(class) + sum of x * log P(word | class), for both classes, for every row: X @ log_prob.T + log_prior. In log space a product of hundreds of tiny numbers does not become 0.0. |
| `NBClassifier.predict_proba` | function | **you - stage 4** | P(spam) = sigmoid(score of spam - score of ham). |
| `NBClassifier.weights` | function | **you - stage 4** | The log-odds of every feature: log P(word | spam) - log P(word | ham). Positive = a spam word. |
| `NBClassifier.to_dict` | function | given | [explained here](given_code.md#modelnaive_bayespy) |
| `NBClassifier.from_dict` | function | given | [explained here](given_code.md#modelnaive_bayespy) |

### `model/spam_filter.py` (36 lines) - **you write parts of it**

One call to check a message (Facade): parse, features, model, threshold, reasons.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Verdict` | class | given | [explained here](given_code.md#modelspam_filterpy) |
| `SpamFilter` | class | given | [explained here](given_code.md#modelspam_filterpy) |
| `SpamFilter.__init__` | constructor | given | [explained here](given_code.md#modelspam_filterpy) |
| `SpamFilter.check` | function | **you - stage 6** | parse -> features -> P(spam) of the main model -> spam when p >= threshold -> the top 5 reasons. Measure the time in ms and return a Verdict. |

### `model/threshold.py` (25 lines) - **you write parts of it**

Choose the threshold: the best recall that still keeps precision above the floor.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `ThresholdSelector` | class | given | [explained here](given_code.md#modelthresholdpy) |
| `ThresholdSelector.__init__` | constructor | given | [explained here](given_code.md#modelthresholdpy) |
| `ThresholdSelector.choose` | function | **you - stage 6** | Use the VALIDATION part only. Returns a dict that goes into threshold.json. |

### `model/tokenizer.py` (27 lines) - **you write parts of it**

Turn clean text into words and pairs of words.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `load_stopwords` | function | given | [explained here](given_code.md#modeltokenizerpy) |
| `Tokenizer` | class | given | [explained here](given_code.md#modeltokenizerpy) |
| `Tokenizer.__init__` | constructor | given | [explained here](given_code.md#modeltokenizerpy) |
| `Tokenizer.words` | function | **you - stage 2** | Lowercase, turn 3 or more of the same letter into 2 ("freeeee" -> "free"), take the words with the WORD regex, strip the ' at the ends, and keep only words that are not stopwords and have at least min_len letters. |
| `Tokenizer.tokens` | function | **you - stage 2** | The words, and when ngram is 2 also every pair of neighbour words joined with "_" ("click_here"). The single words come first, then the pairs. |

### `model/training.py` (70 lines) - given

Machine A: train both models, choose the threshold, measure, and build a bundle.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `make_model` | function | given | [explained here](given_code.md#modeltrainingpy) |
| `fit_model` | function | given | Returns the loss history (empty for Naive Bayes: it only counts, no epochs). |
| `train_bundle` | function | given | [explained here](given_code.md#modeltrainingpy) |

### `model/tuner.py` (31 lines) - given

Grid search inside 5-fold cross-validation. Best = highest mean F1.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `grid` | function | given | [explained here](given_code.md#modeltunerpy) |
| `tune` | function | given | [explained here](given_code.md#modeltunerpy) |

## `presenter/`

### `presenter/__init__.py` (0 lines) - given

-

### `presenter/presenter.py` (118 lines) - **you write parts of it**

All the logic of the app (MVP). The view only shows things and calls these methods.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Presenter` | class | given | [explained here](given_code.md#presenterpresenterpy) |
| `Presenter.__init__` | constructor | given | [explained here](given_code.md#presenterpresenterpy) |
| `Presenter.call` | function | given | [explained here](given_code.md#presenterpresenterpy) |
| `Presenter.on_connect` | function | given | [explained here](given_code.md#presenterpresenterpy) |
| `Presenter.on_check` | function | **you - stage 7a** | An empty message is an error. Otherwise classify through the client, remember the reply, show the verdict, show the alert message if reply["alert"], and refresh the history. A ServerError is shown, never raised. |
| `Presenter.on_feedback` | function | **you - stage 7a** | The user says the last verdict is wrong: send the OTHER label for its scan_id and thank the user. |
| `Presenter.on_history` | function | given | [explained here](given_code.md#presenterpresenterpy) |
| `Presenter.retrain_now` | function | given | Get the feedback from the server, train, and keep the bundle until deploy. |
| `Presenter.on_retrain` | function | given | [explained here](given_code.md#presenterpresenterpy) |
| `Presenter.poll` | function | given | Called by the view every 200 ms while training runs. True = still running. |
| `Presenter.on_deploy` | function | given | [explained here](given_code.md#presenterpresenterpy) |
| `Presenter.on_compare` | function | given | The metrics of the bundle just trained, or else of the bundle on this machine. |

### `presenter/scan_client.py` (67 lines) - **you write parts of it**

Client side of the protocol: a TLS socket, one JSON line out, one line back.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `ServerError` | class | given | [explained here](given_code.md#presenterscan_clientpy) |
| `ScanClient` | class | given | [explained here](given_code.md#presenterscan_clientpy) |
| `ScanClient.__init__` | constructor | given | [explained here](given_code.md#presenterscan_clientpy) |
| `ScanClient.connect` | function | given | [explained here](given_code.md#presenterscan_clientpy) |
| `ScanClient.send` | function | **you - stage 7b** | Add the key, connect if needed, send one JSON line, read one line back. The server closes a quiet connection: an empty answer or an OSError -> close and try ONE more time; still nothing -> ServerError("offline: ..."). An error answer -> close and ServerError("code: message"). |
| `ScanClient.classify` | function | given | [explained here](given_code.md#presenterscan_clientpy) |
| `ScanClient.feedback` | function | given | [explained here](given_code.md#presenterscan_clientpy) |
| `ScanClient.history` | function | given | [explained here](given_code.md#presenterscan_clientpy) |
| `ScanClient.model_info` | function | given | [explained here](given_code.md#presenterscan_clientpy) |
| `ScanClient.feedback_export` | function | given | [explained here](given_code.md#presenterscan_clientpy) |
| `ScanClient.deploy` | function | given | [explained here](given_code.md#presenterscan_clientpy) |
| `ScanClient.close` | function | given | [explained here](given_code.md#presenterscan_clientpy) |

## `server/`

### `server/__init__.py` (0 lines) - given

-

### `server/keys.py` (11 lines) - given

Access keys: long random strings. The server keeps only their sha256.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `new_key` | function | given | [explained here](given_code.md#serverkeyspy) |
| `key_hash` | function | given | [explained here](given_code.md#serverkeyspy) |

### `server/make_cert.py` (21 lines) - given

Make a self-signed certificate for the server (run once). Needs the openssl program.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `make_cert` | function | given | [explained here](given_code.md#servermake_certpy) |

### `server/protocol.py` (115 lines) - **you write parts of it**

The server commands (Command pattern): one function per cmd, one JSON dict in and out.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `ProtocolError` | class | given | [explained here](given_code.md#serverprotocolpy) |
| `ProtocolError.__init__` | constructor | given | [explained here](given_code.md#serverprotocolpy) |
| `ModelHolder` | class | given | The bundle in use. It is swapped under a lock, so a request never sees half a bundle. |
| `ModelHolder.__init__` | constructor | given | [explained here](given_code.md#serverprotocolpy) |
| `ModelHolder.get` | function | given | [explained here](given_code.md#serverprotocolpy) |
| `ModelHolder.swap` | function | given | [explained here](given_code.md#serverprotocolpy) |
| `Commands` | class | given | [explained here](given_code.md#serverprotocolpy) |
| `Commands.__init__` | constructor | given | [explained here](given_code.md#serverprotocolpy) |
| `Commands.check_key` | function | **you - stage 7b** | Look up the role of key_hash(key) in self.keys. None -> ProtocolError("bad_key", "unknown access key"). deploy and feedback_export need the role admin -> else ProtocolError("bad_key"). |
| `Commands.handle` | function | **you - stage 7b** | The message must be a dict with a string cmd that is in self.table (bad_request / unknown_cmd). Check the key, run the command, and return {"status": "ok", ...its answer}. |
| `Commands.classify` | function | **you - stage 7b** | Check the text (missing -> bad_request, over max_text -> too_large), check that a bundle is loaded, run the filter, save the scan, and add scan_id and alert (error rate of the last week > 5%). |
| `Commands.feedback` | function | given | [explained here](given_code.md#serverprotocolpy) |
| `Commands.history` | function | given | [explained here](given_code.md#serverprotocolpy) |
| `Commands.model_info` | function | given | [explained here](given_code.md#serverprotocolpy) |
| `Commands.deploy` | function | **you - stage 7b** | Build the bundle from the files. A bad bundle gives bad_bundle and the old one stays. A good one is saved, swapped in, and the feedback it used is marked as used. |
| `Commands.feedback_export` | function | given | [explained here](given_code.md#serverprotocolpy) |

### `server/socket_server.py` (87 lines) - **you write parts of it**

The classification server on machine B: TCP + TLS, one thread per client, JSON lines.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `SocketServer` | class | given | [explained here](given_code.md#serversocket_serverpy) |
| `SocketServer.__init__` | constructor | given | [explained here](given_code.md#serversocket_serverpy) |
| `SocketServer.send` | function | given | [explained here](given_code.md#serversocket_serverpy) |
| `SocketServer.error` | function | given | [explained here](given_code.md#serversocket_serverpy) |
| `SocketServer.too_fast` | function | given | [explained here](given_code.md#serversocket_serverpy) |
| `SocketServer.serve_client` | function | **you - stage 7b** | Read one line at a time (at most max_request + 1 bytes). Too long -> too_large, too many requests in a minute -> rate_limit, not JSON -> bad_json. Send the answer of handle(). After any error send it and close. |
| `SocketServer.client_thread` | function | given | [explained here](given_code.md#serversocket_serverpy) |
| `SocketServer.start` | function | given | [explained here](given_code.md#serversocket_serverpy) |
| `SocketServer.serve_forever` | function | given | [explained here](given_code.md#serversocket_serverpy) |
| `SocketServer.close` | function | given | [explained here](given_code.md#serversocket_serverpy) |

## `view/`

### `view/__init__.py` (0 lines) - given

-

### `view/check_tab.py` (75 lines) - given

Tab 1: check a message, see the verdict and why, mark it wrong; the history below.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `CheckTab` | class | given | [explained here](given_code.md#viewcheck_tabpy) |
| `CheckTab.__init__` | constructor | given | [explained here](given_code.md#viewcheck_tabpy) |
| `CheckTab.load_file` | function | given | [explained here](given_code.md#viewcheck_tabpy) |
| `CheckTab.show_verdict` | function | given | [explained here](given_code.md#viewcheck_tabpy) |
| `CheckTab.show_history` | function | given | [explained here](given_code.md#viewcheck_tabpy) |

### `view/compare_tab.py` (53 lines) - given

Tab 3: the two models side by side - mean ± std on 5 folds, curves, confusion matrices.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `CompareTab` | class | given | [explained here](given_code.md#viewcompare_tabpy) |
| `CompareTab.__init__` | constructor | given | [explained here](given_code.md#viewcompare_tabpy) |
| `CompareTab.show` | function | given | [explained here](given_code.md#viewcompare_tabpy) |

### `view/main_window.py` (62 lines) - given

The main window: the access key on top, three tabs below. No logic here.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `MainWindow` | class | given | [explained here](given_code.md#viewmain_windowpy) |
| `MainWindow.__init__` | constructor | given | [explained here](given_code.md#viewmain_windowpy) |
| `MainWindow.build` | function | given | [explained here](given_code.md#viewmain_windowpy) |
| `MainWindow.show_connected` | function | given | [explained here](given_code.md#viewmain_windowpy) |
| `MainWindow.show_verdict` | function | given | [explained here](given_code.md#viewmain_windowpy) |
| `MainWindow.show_history` | function | given | [explained here](given_code.md#viewmain_windowpy) |
| `MainWindow.show_epoch` | function | given | [explained here](given_code.md#viewmain_windowpy) |
| `MainWindow.show_training_done` | function | given | [explained here](given_code.md#viewmain_windowpy) |
| `MainWindow.show_comparison` | function | given | [explained here](given_code.md#viewmain_windowpy) |
| `MainWindow.show_message` | function | given | [explained here](given_code.md#viewmain_windowpy) |
| `MainWindow.show_error` | function | given | [explained here](given_code.md#viewmain_windowpy) |

### `view/style.py` (84 lines) - given

The look of all the windows in one place: colours, fonts, the ttk theme and the charts.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `fonts` | function | given | [explained here](given_code.md#viewstylepy) |
| `theme` | function | given | [explained here](given_code.md#viewstylepy) |
| `plain_tk` | function | given | Plain tk widgets (Entry, Text, Label...) do not use the ttk theme - give them the same colours. |
| `charts` | function | given | [explained here](given_code.md#viewstylepy) |
| `apply` | function | given | Call once, right after the window is made: theme, fonts and the coloured header on top. |
| `status_bar` | function | given | [explained here](given_code.md#viewstylepy) |

### `view/train_tab.py` (62 lines) - given

Tab 2: retrain with the users' feedback, watch the loss, then deploy to the server.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `TrainTab` | class | given | [explained here](given_code.md#viewtrain_tabpy) |
| `TrainTab.__init__` | constructor | given | [explained here](given_code.md#viewtrain_tabpy) |
| `TrainTab.write` | function | given | [explained here](given_code.md#viewtrain_tabpy) |
| `TrainTab.start` | function | given | [explained here](given_code.md#viewtrain_tabpy) |
| `TrainTab.wait` | function | given | [explained here](given_code.md#viewtrain_tabpy) |
| `TrainTab.show_epoch` | function | given | [explained here](given_code.md#viewtrain_tabpy) |
| `TrainTab.show_done` | function | given | [explained here](given_code.md#viewtrain_tabpy) |

## The tests

| File | Tests | What it checks |
|---|---|---|
| `tests/__init__.py` | 0 | - |
| `tests/conftest.py` | 0 | - |
| `tests/helpers.py` | 0 | - |
| `tests/test_bundle.py` | 5 | - |
| `tests/test_comparator.py` | 2 | - |
| `tests/test_data.py` | 3 | - |
| `tests/test_features.py` | 4 | - |
| `tests/test_layers.py` | 2 | - |
| `tests/test_logreg.py` | 5 | - |
| `tests/test_metrics.py` | 3 | - |
| `tests/test_naive_bayes.py` | 4 | - |
| `tests/test_parser.py` | 6 | - |
| `tests/test_presenter.py` | 4 | - |
| `tests/test_reconnect.py` | 1 | The server closes a quiet connection. The client opens a new one by itself. |
| `tests/test_repositories.py` | 5 | - |
| `tests/test_server.py` | 6 | - |
| `tests/test_threshold.py` | 3 | - |
| `tests/test_tokenizer.py` | 4 | - |
