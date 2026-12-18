# Solve it - all the functions, stage by stage

Your starter has **52 empty functions**. Each one says `raise NotImplementedError("stage N")`. Fill them stage by stage; after each stage its tests must be green.

Every page gives the problem in plain words, the test to run, and the solution (hidden - click to open).

| Stage | Title | Functions | Tests |
|---|---|---|---|
| 1 | [The URL parser (RFC 3986)](stage_1.md) | 4 | `test_parser.py` |
| 2 | [The URLs and a split by domain](stage_2.md) | 3 | `test_dataset.py` |
| 3 | [The 18 features and the scaler](stage_3.md) | 11 | `test_features.py` |
| 4 | [Logistic regression from scratch](stage_4.md) | 6 | `test_logistic.py` |
| 5 | [Callbacks, monitoring and tuning](stage_5.md) | 9 | `test_callbacks.py` `test_evaluator.py` `test_tuning.py` |
| 6 | [The threshold, the explanation and the model bundle](stage_6.md) | 6 | `test_threshold.py` `test_bundle.py` `test_predictor.py` |
| 7a | [The database](stage_7a.md) | 5 | `test_repositories.py` |
| 7b | [The server, the client and the screens](stage_7b.md) | 8 | `test_server.py` `test_controller.py` `test_security.py` |

## Checklist

**Stage 1:** ☐ `split_once` · ☐ `is_ip` · ☐ `UrlParser.parse` · ☐ `registrable_domain`

**Stage 2:** ☐ `load_urls` · ☐ `domain_split` · ☐ `shared_domains`

**Stage 3:** ☐ `entropy` · ☐ `NumSubdomains.compute` · ☐ `HasAtSign.compute` · ☐ `HasSuspiciousWord.compute` · ☐ `BrandInPathNotHost.compute` · ☐ `TldIsRare.compute` · ☐ `CharEntropy.compute` · ☐ `LongestToken.compute` · ☐ `FeatureExtractor.extract` · ☐ `Scaler.fit` · ☐ `Scaler.transform`

**Stage 4:** ☐ `sigmoid` · ☐ `LogisticRegression.predict_proba` · ☐ `LogisticRegression.loss` · ☐ `LogisticRegression.gradients` · ☐ `LogisticRegression.update` · ☐ `LogisticRegression.train_epoch`

**Stage 5:** ☐ `confusion` · ☐ `metrics` · ☐ `auc` · ☐ `Checkpoint.on_epoch_end` · ☐ `EarlyStopping.on_epoch_end` · ☐ `ReduceLR.on_epoch_end` · ☐ `Trainer.fit` · ☐ `domain_folds` · ☐ `cross_validate`

**Stage 6:** ☐ `choose_threshold` · ☐ `reason_text` · ☐ `Explainer.explain` · ☐ `digest` · ☐ `Bundle.from_files` · ☐ `Predictor.scan`

**Stage 7a:** ☐ `ScanRepository.add` · ☐ `ScanRepository.history` · ☐ `ScanRepository.set_feedback` · ☐ `ScanRepository.wrong_features` · ☐ `DatasetRepository.leaking_domains`

**Stage 7b:** ☐ `Commands.check_key` · ☐ `Commands.handle` · ☐ `Commands.scan` · ☐ `Commands.deploy` · ☐ `SocketServer.serve_client` · ☐ `ScanClient.send` · ☐ `AppController.scan` · ☐ `AppController.feedback`

## The finished project

See [`FINISHED.md`](FINISHED.md): how to run it on two machines, the real results and screenshots.
