# Solve it - all the functions, stage by stage

Your starter has **44 empty functions**. Each one says `raise NotImplementedError("stage N")`. Fill them stage by stage; after each stage its tests must be green.

Every page gives the problem in plain words, the test to run, and the solution (hidden - click to open).

| Stage | Title | Functions | Tests |
|---|---|---|---|
| 1 | [The data: read and check every customer](stage_1.md) | 3 | `test_loader.py` |
| 2 | [The features: signed log, one-hot, trend, scaling](stage_2.md) | 5 | `test_preprocessor.py` |
| 3 | [Logistic regression from scratch](stage_3.md) | 8 | `test_logistic.py` |
| 4 | [Scores, the threshold by cost, callbacks and tuning](stage_4.md) | 7 | `test_threshold_callbacks.py` |
| 5 | [The small network, fairness and the reasons](stage_5.md) | 4 | `test_network_fairness.py` |
| 6a | [The bundle, the scoring service, the database and the login](stage_6a.md) | 8 | `test_bundle_scorer.py` `test_repositories_auth.py` |
| 6b | [The TLS server and the client](stage_6b.md) | 6 | `test_server.py` |
| 7 | [The two windows and their controllers](stage_7.md) | 3 | `test_controllers_layers.py` |

## Checklist

**Stage 1:** ☐ `check_customer` · ☐ `clean_codes` · ☐ `read_customers`

**Stage 2:** ☐ `signed_log` · ☐ `Preprocessor.raw_features` · ☐ `Preprocessor.fit` · ☐ `Preprocessor.transform` · ☐ `split`

**Stage 3:** ☐ `sigmoid` · ☐ `Classifier.loss` · ☐ `Classifier.step` · ☐ `LogisticGD.forward` · ☐ `Classifier.error` · ☐ `LogisticGD.backward` · ☐ `auc` · ☐ `train`

**Stage 4:** ☐ `confusion` · ☐ `precision_recall` · ☐ `roc_curve` · ☐ `ThresholdPicker.cost` · ☐ `ThresholdPicker.pick` · ☐ `EarlyStopping.on_epoch_end` · ☐ `grid_logistic`

**Stage 5:** ☐ `SmallMLP.forward` · ☐ `SmallMLP.backward` · ☐ `by_group` · ☐ `Explainer.reasons`

**Stage 6a:** ☐ `save_bundle` · ☐ `load_bundle` · ☐ `ScoringService.check` · ☐ `ScoringService.score` · ☐ `ScoreRepository.risk_list` · ☐ `ScoreRepository.mark_contacted` · ☐ `Auth.login` · ☐ `Auth.who`

**Stage 6b:** ☐ `CreditController.handle` · ☐ `CreditController.score` · ☐ `CreditController.contacted` · ☐ `CreditController.deploy` · ☐ `CreditServer.serve_client` · ☐ `CreditClient.send`

**Stage 7:** ☐ `DeskController.to_customer` · ☐ `DeskController.export` · ☐ `TrainController.train`

## The finished project

See [`FINISHED.md`](FINISHED.md): how to run it on two machines, the real results and screenshots.
