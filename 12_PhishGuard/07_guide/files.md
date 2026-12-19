# Every file of PhishGuard

Made by `tools/make_files_map.py` from the code itself - so it is always up to date.
**given** = it is complete in `starter/`, read it and understand it (you will be asked about it).
**you - stage N** = it is empty in `starter/`; the step-by-step help is in [`06_solve/`](../06_solve/README.md).
The ready-made parts are explained in words in [`given_code.md`](given_code.md).

## The folders

| Folder | Files | What is in it |
|---|---|---|
| `./` | 9 | the programs you run, the settings, the one-time tools |
| `phishguard/` | 2 |  |
| `phishguard/controllers/` | 3 | between the windows and the rest: the windows call only these |
| `phishguard/ml/` | 17 | the machine learning: data, features, models, training, measuring |
| `phishguard/server/` | 4 | the TLS server: sockets, threads, the commands, logins and keys |
| `phishguard/views/` | 6 | the windows (Tkinter): they show things and call a controller, nothing more |
| `tests/` | 16 | the automatic tests (pytest) |

## `./`

### `add_key.py` (20 lines) - given

Machine B: make an access key. python add_key.py liraz [client|admin] The key is printed ONCE - the server stores only its sha256.

### `config.py` (35 lines) - given

All the settings of PhishGuard in one place.

### `deploy.py` (18 lines) - given

Machine A -> machine B: send the bundle with the admin key. python deploy.py [server-ip]

### `evaluate.py` (35 lines) - given

The final measurement on the closed test part. Run it ONCE, at the end.

### `make_cert.py` (20 lines) - given

Make the server's self-signed certificate once: python make_cert.py [server-ip]

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `make_cert` | function | given | [explained here](given_code.md#make_certpy) |

### `run_app.py` (10 lines) - given

The user's computer: python run_app.py [server-ip]

### `run_server.py` (25 lines) - given

Machine B: python run_server.py [listen-ip]

### `train.py` (38 lines) - given

Machine A: train both models, choose the thresholds on validation, write bundle/.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `main` | function | given | [explained here](given_code.md#trainpy) |

### `tune.py` (14 lines) - given

Machine A: the grid of the proposal with 5-fold CV grouped by domain (train + validation only).

## `phishguard/`

### `phishguard/__init__.py` (0 lines) - given

-

### `phishguard/models.py` (38 lines) - given

The domain objects: the parts of a URL and the result of one scan.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `PhishGuardError` | class | given | An error with a message the user can read. |
| `UrlParts` | class | given | [explained here](given_code.md#phishguardmodelspy) |
| `ScanResult` | class | given | [explained here](given_code.md#phishguardmodelspy) |
| `ScanResult.__post_init__` | function | given | [explained here](given_code.md#phishguardmodelspy) |

## `phishguard/controllers/`

### `phishguard/controllers/__init__.py` (0 lines) - given

-

### `phishguard/controllers/app_controller.py` (67 lines) - **you write parts of it**

Between the screens and the server (MVC). The views call these; no view talks to the network.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `AppController` | class | given | [explained here](given_code.md#phishguardcontrollersapp_controllerpy) |
| `AppController.__init__` | constructor | given | [explained here](given_code.md#phishguardcontrollersapp_controllerpy) |
| `AppController.call` | function | given | [explained here](given_code.md#phishguardcontrollersapp_controllerpy) |
| `AppController.connect` | function | given | [explained here](given_code.md#phishguardcontrollersapp_controllerpy) |
| `AppController.scan` | function | **you - stage 7b** | An empty address -> show_error. Otherwise forget the last reply and clear the result (clear_result), scan through the client, remember the reply and show it. A ServerError is shown, never raised. |
| `AppController.feedback` | function | **you - stage 7b** | No last scan -> show_error("scan an address first"). Otherwise send the feedback for the last scan and say thank you in the status bar. |
| `AppController.load_history` | function | given | [explained here](given_code.md#phishguardcontrollersapp_controllerpy) |
| `AppController.load_stats` | function | given | [explained here](given_code.md#phishguardcontrollersapp_controllerpy) |
| `AppController.delete_history` | function | given | [explained here](given_code.md#phishguardcontrollersapp_controllerpy) |
| `AppController.export_csv` | function | given | The addresses may hold private data (tokens in the query) - the view warns first. |

### `phishguard/controllers/scan_client.py` (62 lines) - **you write parts of it**

The client side of the protocol: a TLS socket, one JSON line out, one line back.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `ServerError` | class | given | [explained here](given_code.md#phishguardcontrollersscan_clientpy) |
| `ScanClient` | class | given | [explained here](given_code.md#phishguardcontrollersscan_clientpy) |
| `ScanClient.__init__` | constructor | given | [explained here](given_code.md#phishguardcontrollersscan_clientpy) |
| `ScanClient.connect` | function | given | [explained here](given_code.md#phishguardcontrollersscan_clientpy) |
| `ScanClient.send` | function | **you - stage 7b** | Connect if needed, add the key, send one JSON line, read one line. The server closes a quiet connection: an empty answer or an OSError -> close and try ONE more time. An error reply (or still nothing: "offline") closes the connection and raises ServerError("code: message"). |
| `ScanClient.scan` | function | given | [explained here](given_code.md#phishguardcontrollersscan_clientpy) |
| `ScanClient.history` | function | given | [explained here](given_code.md#phishguardcontrollersscan_clientpy) |
| `ScanClient.feedback` | function | given | [explained here](given_code.md#phishguardcontrollersscan_clientpy) |
| `ScanClient.stats` | function | given | [explained here](given_code.md#phishguardcontrollersscan_clientpy) |
| `ScanClient.delete_history` | function | given | [explained here](given_code.md#phishguardcontrollersscan_clientpy) |
| `ScanClient.deploy` | function | given | [explained here](given_code.md#phishguardcontrollersscan_clientpy) |
| `ScanClient.close` | function | given | [explained here](given_code.md#phishguardcontrollersscan_clientpy) |

## `phishguard/ml/`

### `phishguard/ml/__init__.py` (0 lines) - given

-

### `phishguard/ml/bundle.py` (64 lines) - **you write parts of it**

The model bundle: model.json, features.json, scaler.json, meta.json - checked with sha256.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `BundleError` | class | given | [explained here](given_code.md#phishguardmlbundlepy) |
| `digest` | function | **you - stage 6** | One sha256 over model.json, features.json and scaler.json in this order: the name, a 0 byte, the text as utf-8. |
| `Bundle` | class | given | [explained here](given_code.md#phishguardmlbundlepy) |
| `Bundle.__init__` | constructor | given | [explained here](given_code.md#phishguardmlbundlepy) |
| `Bundle.to_files` | function | given | [explained here](given_code.md#phishguardmlbundlepy) |
| `Bundle.save` | function | given | [explained here](given_code.md#phishguardmlbundlepy) |
| `Bundle.from_files` | function | **you - stage 6** | Refuse (BundleError) a missing file, another code_version, feature names in another order, or a sha256 that does not match. Then build the model, the scaler and the bundle. |
| `Bundle.load` | function | given | [explained here](given_code.md#phishguardmlbundlepy) |

### `phishguard/ml/callbacks.py` (64 lines) - **you write parts of it**

The three callbacks of the training loop (Observer).

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Callback` | class | given | [explained here](given_code.md#phishguardmlcallbackspy) |
| `Callback.on_epoch_end` | function | given | [explained here](given_code.md#phishguardmlcallbackspy) |
| `Callback.on_train_end` | function | given | [explained here](given_code.md#phishguardmlcallbackspy) |
| `Checkpoint` | class | given | Keep the weights of the epoch with the best validation F1, put them back at the end. |
| `Checkpoint.__init__` | constructor | given | [explained here](given_code.md#phishguardmlcallbackspy) |
| `Checkpoint.on_epoch_end` | function | **you - stage 5** | When val_f1 is the best so far: remember it, the epoch, and a COPY of w and b. |
| `Checkpoint.on_train_end` | function | given | [explained here](given_code.md#phishguardmlcallbackspy) |
| `EarlyStopping` | class | given | Stop after `patience` epochs without a better validation F1. |
| `EarlyStopping.__init__` | constructor | given | [explained here](given_code.md#phishguardmlcallbackspy) |
| `EarlyStopping.on_epoch_end` | function | **you - stage 5** | A better val_f1 resets the wait; otherwise wait += 1 and after patience epochs set trainer.stop = True. |
| `ReduceLR` | class | given | Halve the learning rate after `patience` epochs without a better validation F1. |
| `ReduceLR.__init__` | constructor | given | [explained here](given_code.md#phishguardmlcallbackspy) |
| `ReduceLR.on_epoch_end` | function | **you - stage 5** | A better val_f1 resets the wait; after patience epochs without one, multiply the model's lr by factor and start waiting again. |

### `phishguard/ml/dataset.py` (40 lines) - **you write parts of it**

Load the URLs, clean them, and split them by DOMAIN so no site is in train and test.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `load_urls` | function | **you - stage 2** | Return a table with url, label (1 = phishing), domain. Duplicates and broken rows removed. |
| `domain_split` | function | **you - stage 2** | Shuffle the DOMAINS, not the rows. Every domain goes with all its URLs to one part. |
| `shared_domains` | function | **you - stage 2** | The domains that are in part a AND in part b - must be empty. |

### `phishguard/ml/evaluator.py` (39 lines) - **you write parts of it**

Precision, recall, F1, the confusion matrix, AUC and the threshold rule.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `confusion` | function | **you - stage 5** | Count tp, fp, fn, tn when p >= t means "phishing". |
| `metrics` | function | **you - stage 5** | precision (1.0 when nothing is flagged), recall, f1 and accuracy, together with the four counts in one dict. |
| `auc` | function | **you - stage 5** | The chance that a random phishing URL gets a higher p than a random legitimate one: rank all p (pandas rank), then (sum of the phishing ranks - n1(n1+1)/2) / (n1 * n0). |
| `pr_curve` | function | given | [explained here](given_code.md#phishguardmlevaluatorpy) |
| `choose_threshold` | function | **you - stage 6** | The LOWEST t whose precision on validation is at least the floor (stated policy). |

### `phishguard/ml/explainer.py` (37 lines) - **you write parts of it**

Why this verdict: the 3 features that pushed the risk the most.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `reason_text` | function | **you - stage 6** | value is the SCALED value: > 0 means more than an average URL, < 0 less. |
| `Explainer` | class | given | [explained here](given_code.md#phishguardmlexplainerpy) |
| `Explainer.__init__` | constructor | given | [explained here](given_code.md#phishguardmlexplainerpy) |
| `Explainer.explain` | function | **you - stage 6** | contribution = w * scaled value. Return the k features with the biggest |contribution| as {"feature", "contribution" (3 digits), "text"}. |
| `sentence` | function | given | [explained here](given_code.md#phishguardmlexplainerpy) |

### `phishguard/ml/extractor.py` (26 lines) - **you write parts of it**

Run all 18 features. The order of FEATURES is the contract with the server.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `FeatureExtractor` | class | given | [explained here](given_code.md#phishguardmlextractorpy) |
| `FeatureExtractor.__init__` | constructor | given | [explained here](given_code.md#phishguardmlextractorpy) |
| `FeatureExtractor.extract` | function | **you - stage 3** | Parse the URL and run the 18 features in the FEATURES order. Return (parts, list of 18 floats). |
| `FeatureExtractor.matrix` | function | given | [explained here](given_code.md#phishguardmlextractorpy) |

### `phishguard/ml/features.py` (96 lines) - **you write parts of it**

The 18 features. Each one is a small class with compute(parts, url) (Template Method).

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Feature` | class | given | [explained here](given_code.md#phishguardmlfeaturespy) |
| `Feature.value` | function | given | [explained here](given_code.md#phishguardmlfeaturespy) |
| `Feature.compute` | function | given | [explained here](given_code.md#phishguardmlfeaturespy) |
| `entropy` | function | **you - stage 3** | -sum of p * log2(p) over the different characters, p = count / length. Empty text -> 0. |
| `UrlLength` | class | given | [explained here](given_code.md#phishguardmlfeaturespy) |
| `UrlLength.compute` | function | given | [explained here](given_code.md#phishguardmlfeaturespy) |
| `HostLength` | class | given | [explained here](given_code.md#phishguardmlfeaturespy) |
| `HostLength.compute` | function | given | [explained here](given_code.md#phishguardmlfeaturespy) |
| `PathDepth` | class | given | [explained here](given_code.md#phishguardmlfeaturespy) |
| `PathDepth.compute` | function | given | [explained here](given_code.md#phishguardmlfeaturespy) |
| `NumSubdomains` | class | given | [explained here](given_code.md#phishguardmlfeaturespy) |
| `NumSubdomains.compute` | function | **you - stage 3** | How many labels the host has BEFORE the registrable domain (0 for an IP). |
| `HasIpHost` | class | given | [explained here](given_code.md#phishguardmlfeaturespy) |
| `HasIpHost.compute` | function | given | [explained here](given_code.md#phishguardmlfeaturespy) |
| `HasAtSign` | class | given | [explained here](given_code.md#phishguardmlfeaturespy) |
| `HasAtSign.compute` | function | **you - stage 3** | True when there is a userinfo part or an "@" anywhere in the URL. |
| `UsesHttps` | class | given | [explained here](given_code.md#phishguardmlfeaturespy) |
| `UsesHttps.compute` | function | given | [explained here](given_code.md#phishguardmlfeaturespy) |
| `HasPort` | class | given | [explained here](given_code.md#phishguardmlfeaturespy) |
| `HasPort.compute` | function | given | [explained here](given_code.md#phishguardmlfeaturespy) |
| `IsPunycode` | class | given | [explained here](given_code.md#phishguardmlfeaturespy) |
| `IsPunycode.compute` | function | given | [explained here](given_code.md#phishguardmlfeaturespy) |

### `phishguard/ml/features_text.py` (74 lines) - **you write parts of it**

The lexical and statistical features (the other 9 of the 18).

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `NumDots` | class | given | [explained here](given_code.md#phishguardmlfeatures_textpy) |
| `NumDots.compute` | function | given | [explained here](given_code.md#phishguardmlfeatures_textpy) |
| `NumHyphens` | class | given | [explained here](given_code.md#phishguardmlfeatures_textpy) |
| `NumHyphens.compute` | function | given | [explained here](given_code.md#phishguardmlfeatures_textpy) |
| `DigitsRatio` | class | given | [explained here](given_code.md#phishguardmlfeatures_textpy) |
| `DigitsRatio.compute` | function | given | [explained here](given_code.md#phishguardmlfeatures_textpy) |
| `HasSuspiciousWord` | class | given | [explained here](given_code.md#phishguardmlfeatures_textpy) |
| `HasSuspiciousWord.compute` | function | **you - stage 3** | How many of the LURE_WORDS appear in the lowercase URL. |
| `BrandInPathNotHost` | class | given | [explained here](given_code.md#phishguardmlfeatures_textpy) |
| `BrandInPathNotHost.compute` | function | **you - stage 3** | True when a BRANDS name appears in the subdomains, path or query, but not in the registrable domain itself (paypal in evil.ru/paypal/). |
| `TldIsRare` | class | given | [explained here](given_code.md#phishguardmlfeatures_textpy) |
| `TldIsRare.compute` | function | **you - stage 3** | True when the last label of the host is not in COMMON_TLDS (and is not a number of an IP). |
| `CharEntropy` | class | given | [explained here](given_code.md#phishguardmlfeatures_textpy) |
| `CharEntropy.compute` | function | **you - stage 3** | The entropy of the host. |
| `LongestToken` | class | given | [explained here](given_code.md#phishguardmlfeatures_textpy) |
| `LongestToken.compute` | function | **you - stage 3** | The length of the longest run of letters and digits (use the TOKEN regex) in the lowercase URL. |
| `VowelRatio` | class | given | [explained here](given_code.md#phishguardmlfeatures_textpy) |
| `VowelRatio.compute` | function | given | [explained here](given_code.md#phishguardmlfeatures_textpy) |

### `phishguard/ml/forest.py` (33 lines) - given

The comparison model and the factory. Both models have fit and predict_proba (Strategy).

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `RandomForestModel` | class | given | [explained here](given_code.md#phishguardmlforestpy) |
| `RandomForestModel.__init__` | constructor | given | [explained here](given_code.md#phishguardmlforestpy) |
| `RandomForestModel.fit` | function | given | [explained here](given_code.md#phishguardmlforestpy) |
| `RandomForestModel.predict_proba` | function | given | [explained here](given_code.md#phishguardmlforestpy) |
| `RandomForestModel.importances` | function | given | [explained here](given_code.md#phishguardmlforestpy) |
| `create_model` | function | given | Factory: the name from the settings becomes a model object. |

### `phishguard/ml/logistic.py` (65 lines) - **you write parts of it**

Logistic regression written from scratch: forward, loss, backward, update.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `sigmoid` | function | **you - stage 4** | 1 / (1 + e^-z). Clip z to [-30, 30] first so exp never overflows. |
| `LogisticRegression` | class | given | [explained here](given_code.md#phishguardmllogisticpy) |
| `LogisticRegression.__init__` | constructor | given | [explained here](given_code.md#phishguardmllogisticpy) |
| `LogisticRegression.start` | function | given | [explained here](given_code.md#phishguardmllogisticpy) |
| `LogisticRegression.predict_proba` | function | **you - stage 4** | Forward: p = sigmoid(X @ w + b). |
| `LogisticRegression.loss` | function | **you - stage 4** | Log-loss plus the L2 penalty reg/2 * sum(w^2). |
| `LogisticRegression.gradients` | function | **you - stage 4** | Backward: dL/dw = X.T @ (p - y) / n + reg * w, dL/db = mean(p - y). |
| `LogisticRegression.update` | function | **you - stage 4** | w = w - lr * dw,  b = b - lr * db. |
| `LogisticRegression.train_epoch` | function | **you - stage 4** | Shuffle the row numbers with self.rng; for every batch of `batch` rows compute the gradients and update. |
| `LogisticRegression.fit` | function | given | [explained here](given_code.md#phishguardmllogisticpy) |
| `LogisticRegression.contributions` | function | given | For one scaled row: weight * value of every feature. |
| `LogisticRegression.to_dict` | function | given | [explained here](given_code.md#phishguardmllogisticpy) |
| `LogisticRegression.from_dict` | function | given | [explained here](given_code.md#phishguardmllogisticpy) |

### `phishguard/ml/parser.py` (63 lines) - **you write parts of it**

Split a URL into its parts like a browser does (RFC 3986). No regex, only split.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `split_once` | function | **you - stage 1** | 'a@b@c' with '@' -> ('a', 'b@c'); from_right -> ('a@b', 'c'). No sep -> ('', text). |
| `is_ip` | function | **you - stage 1** | True when the host is four numbers 0..255 with dots between them. |
| `UrlParser` | class | given | [explained here](given_code.md#phishguardmlparserpy) |
| `UrlParser.__init__` | constructor | given | [explained here](given_code.md#phishguardmlparserpy) |
| `UrlParser.parse` | function | **you - stage 1** | Refuse an empty or too long address (PhishGuardError). Split: scheme before "://", fragment after "#", query after "?", path after the first "/". Decode %xx in the authority, then the host is AFTER THE LAST "@" (before it is userinfo). A ":" in the host separates the port. Lowercase the host; no host, or a space in the host -> PhishGuardError. |
| `registrable_domain` | function | **you - stage 1** | paypal.com.evil.ru -> evil.ru, www.bbc.co.uk -> bbc.co.uk, an IP stays as it is. |

### `phishguard/ml/pipeline.py` (60 lines) - given

Machine A: data -> features -> both models -> threshold -> bundle. The test part stays closed.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `prepare` | function | given | [explained here](given_code.md#phishguardmlpipelinepy) |
| `train_all` | function | given | [explained here](given_code.md#phishguardmlpipelinepy) |
| `evaluate_test` | function | given | Opened ONCE, at the end: the final numbers of both models. |

### `phishguard/ml/predictor.py` (27 lines) - **you write parts of it**

One call for the whole pipeline (Facade): a URL in, a ScanResult out.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Predictor` | class | given | [explained here](given_code.md#phishguardmlpredictorpy) |
| `Predictor.__init__` | constructor | given | [explained here](given_code.md#phishguardmlpredictorpy) |
| `Predictor.scan` | function | **you - stage 6** | extract -> scale -> p -> "suspicious" when p >= threshold -> the 3 reasons -> a ScanResult with the raw values, the contributions and the time in ms. |

### `phishguard/ml/scaler.py` (26 lines) - **you write parts of it**

(x - mean) / std, with the mean and std of the TRAIN part only.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Scaler` | class | given | [explained here](given_code.md#phishguardmlscalerpy) |
| `Scaler.__init__` | constructor | given | [explained here](given_code.md#phishguardmlscalerpy) |
| `Scaler.fit` | function | **you - stage 3** | The mean and the std of every column of the TRAIN matrix. A std of 0 becomes 1. |
| `Scaler.transform` | function | **you - stage 3** | (X - mean) / std. |
| `Scaler.to_dict` | function | given | [explained here](given_code.md#phishguardmlscalerpy) |
| `Scaler.from_dict` | function | given | [explained here](given_code.md#phishguardmlscalerpy) |

### `phishguard/ml/trainer.py` (33 lines) - **you write parts of it**

The training loop: one epoch, then the metrics, then the callbacks.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Trainer` | class | given | [explained here](given_code.md#phishguardmltrainerpy) |
| `Trainer.__init__` | constructor | given | [explained here](given_code.md#phishguardmltrainerpy) |
| `Trainer.fit` | function | **you - stage 5** | Start the model, then every epoch: train_epoch, the validation metrics at 0.5, a logs dict (epoch, train_loss, val_loss, val_precision, val_recall, val_f1, lr) added to history, every callback's on_epoch_end; stop when self.stop. At the end call on_train_end and save the duration. |

### `phishguard/ml/tuning.py` (51 lines) - **you write parts of it**

5-fold cross-validation grouped by domain, and the grid of the proposal.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `domain_folds` | function | **you - stage 5** | Every domain goes to one fold, so no site is in train and test of the same fold. |
| `run_fold` | function | given | [explained here](given_code.md#phishguardmltuningpy) |
| `cross_validate` | function | **you - stage 5** | Run run_fold on every fold and return the mean and std of precision, recall and f1, and the seconds it took. |
| `tune` | function | given | [explained here](given_code.md#phishguardmltuningpy) |

## `phishguard/server/`

### `phishguard/server/__init__.py` (0 lines) - given

-

### `phishguard/server/commands.py` (96 lines) - **you write parts of it**

Every cmd of the protocol is one method (Command pattern).

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `CommandError` | class | given | [explained here](given_code.md#phishguardservercommandspy) |
| `CommandError.__init__` | constructor | given | [explained here](given_code.md#phishguardservercommandspy) |
| `Commands` | class | given | [explained here](given_code.md#phishguardservercommandspy) |
| `Commands.__init__` | constructor | given | [explained here](given_code.md#phishguardservercommandspy) |
| `Commands.check_key` | function | **you - stage 7b** | The role of key_hash(key) from self.keys; none -> CommandError("bad_key"). deploy needs the role admin AND a peer address in cfg.DEPLOY_FROM; otherwise CommandError("bad_key"). |
| `Commands.handle` | function | **you - stage 7b** | A dict with a string cmd that is in self.table (bad_request / unknown_cmd), the key check, then {"status": "ok", ...the answer}. |
| `Commands.scan` | function | **you - stage 7b** | No model -> no_model. A PhishGuardError -> bad_url. Save the scan; reply with the result (without raw_values and contributions), scan_id and the sentence. |
| `Commands.history` | function | given | [explained here](given_code.md#phishguardservercommandspy) |
| `Commands.feedback` | function | given | [explained here](given_code.md#phishguardservercommandspy) |
| `Commands.stats` | function | given | [explained here](given_code.md#phishguardservercommandspy) |
| `Commands.delete_history` | function | given | [explained here](given_code.md#phishguardservercommandspy) |
| `Commands.deploy` | function | **you - stage 7b** | Build the bundle from the files; a BundleError -> bad_bundle and the old model stays. A good one is saved and swapped in under the lock. |

### `phishguard/server/keys.py` (11 lines) - given

Access keys: long random strings. The server keeps only their sha256.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `new_key` | function | given | [explained here](given_code.md#phishguardserverkeyspy) |
| `key_hash` | function | given | [explained here](given_code.md#phishguardserverkeyspy) |

### `phishguard/server/socket_server.py` (76 lines) - **you write parts of it**

The scan server on machine B: TCP + TLS, one thread per client, one JSON line per message.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `SocketServer` | class | given | [explained here](given_code.md#phishguardserversocket_serverpy) |
| `SocketServer.__init__` | constructor | given | [explained here](given_code.md#phishguardserversocket_serverpy) |
| `SocketServer.send` | function | given | [explained here](given_code.md#phishguardserversocket_serverpy) |
| `SocketServer.error` | function | given | [explained here](given_code.md#phishguardserversocket_serverpy) |
| `SocketServer.serve_client` | function | **you - stage 7b** | Read one line (at most MAX_REQUEST + 1 bytes). Too long -> too_large, not JSON -> bad_json. Send the answer of handle(); after any error send it and stop. |
| `SocketServer.client_thread` | function | given | [explained here](given_code.md#phishguardserversocket_serverpy) |
| `SocketServer.start` | function | given | [explained here](given_code.md#phishguardserversocket_serverpy) |
| `SocketServer.serve_forever` | function | given | [explained here](given_code.md#phishguardserversocket_serverpy) |
| `SocketServer.close` | function | given | [explained here](given_code.md#phishguardserversocket_serverpy) |

## `phishguard/views/`

### `phishguard/views/__init__.py` (0 lines) - given

-

### `phishguard/views/app.py` (66 lines) - given

The main window: the access key on top, three screens below.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `App` | class | given | [explained here](given_code.md#phishguardviewsapppy) |
| `App.__init__` | constructor | given | [explained here](given_code.md#phishguardviewsapppy) |
| `App.tab_changed` | function | given | [explained here](given_code.md#phishguardviewsapppy) |
| `App.show_connected` | function | given | [explained here](given_code.md#phishguardviewsapppy) |
| `App.show_result` | function | given | [explained here](given_code.md#phishguardviewsapppy) |
| `App.clear_result` | function | given | [explained here](given_code.md#phishguardviewsapppy) |
| `App.show_history` | function | given | [explained here](given_code.md#phishguardviewsapppy) |
| `App.show_stats` | function | given | [explained here](given_code.md#phishguardviewsapppy) |
| `App.show_message` | function | given | [explained here](given_code.md#phishguardviewsapppy) |
| `App.show_error` | function | given | [explained here](given_code.md#phishguardviewsapppy) |

### `phishguard/views/history_view.py` (49 lines) - given

Screen 2: the scans saved on the server, feedback, delete and export.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `HistoryView` | class | given | [explained here](given_code.md#phishguardviewshistory_viewpy) |
| `HistoryView.__init__` | constructor | given | [explained here](given_code.md#phishguardviewshistory_viewpy) |
| `HistoryView.show` | function | given | [explained here](given_code.md#phishguardviewshistory_viewpy) |
| `HistoryView.export` | function | given | [explained here](given_code.md#phishguardviewshistory_viewpy) |
| `HistoryView.delete` | function | given | [explained here](given_code.md#phishguardviewshistory_viewpy) |

### `phishguard/views/scan_view.py` (60 lines) - given

Screen 1: scan one address. The address is shown as TEXT only - never as a link.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `ScanView` | class | given | [explained here](given_code.md#phishguardviewsscan_viewpy) |
| `ScanView.__init__` | constructor | given | [explained here](given_code.md#phishguardviewsscan_viewpy) |
| `ScanView.clear` | function | given | [explained here](given_code.md#phishguardviewsscan_viewpy) |
| `ScanView.show` | function | given | [explained here](given_code.md#phishguardviewsscan_viewpy) |

### `phishguard/views/stats_view.py` (48 lines) - given

Screen 3: the model in use, scans per day, and the features behind the wrong verdicts.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `StatsView` | class | given | [explained here](given_code.md#phishguardviewsstats_viewpy) |
| `StatsView.__init__` | constructor | given | [explained here](given_code.md#phishguardviewsstats_viewpy) |
| `StatsView.show` | function | given | [explained here](given_code.md#phishguardviewsstats_viewpy) |

### `phishguard/views/style.py` (84 lines) - given

The look of all the windows in one place: colours, fonts, the ttk theme and the charts.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `fonts` | function | given | [explained here](given_code.md#phishguardviewsstylepy) |
| `theme` | function | given | [explained here](given_code.md#phishguardviewsstylepy) |
| `plain_tk` | function | given | Plain tk widgets (Entry, Text, Label...) do not use the ttk theme - give them the same colours. |
| `charts` | function | given | [explained here](given_code.md#phishguardviewsstylepy) |
| `apply` | function | given | Call once, right after the window is made: theme, fonts and the coloured header on top. |
| `status_bar` | function | given | [explained here](given_code.md#phishguardviewsstylepy) |

## The tests

| File | Tests | What it checks |
|---|---|---|
| `tests/__init__.py` | 0 | - |
| `tests/conftest.py` | 0 | - |
| `tests/test_bundle.py` | 5 | - |
| `tests/test_callbacks.py` | 4 | - |
| `tests/test_controller.py` | 4 | - |
| `tests/test_dataset.py` | 2 | - |
| `tests/test_evaluator.py` | 2 | - |
| `tests/test_features.py` | 7 | - |
| `tests/test_logistic.py` | 5 | - |
| `tests/test_parser.py` | 8 | - |
| `tests/test_predictor.py` | 5 | - |
| `tests/test_repositories.py` | 5 | - |
| `tests/test_security.py` | 3 | - |
| `tests/test_server.py` | 6 | - |
| `tests/test_threshold.py` | 2 | - |
| `tests/test_tuning.py` | 2 | - |
