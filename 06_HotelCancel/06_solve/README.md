# Solve it - all the functions, stage by stage

Your starter has **66 empty functions**. Each one says `raise NotImplementedError("stage N")`. Fill them stage by stage; after each stage its tests must be green.

Every page gives the problem in plain words, the test to run, and the solution (hidden - click to open).

| Stage | Title | Functions | Tests |
|---|---|---|---|
| 1 | [Load the data and find the leak](stage_1.md) | 6 | `test_leak.py` |
| 2 | [Features and the split by time](stage_2.md) | 10 | `test_time_split.py` `test_encoder.py` |
| 3 | [Logistic regression from scratch](stage_3.md) | 12 | `test_metrics.py` `test_logistic.py` |
| 4 | [The neural network and the callbacks](stage_4.md) | 6 | `test_mlp.py` |
| 5 | [Threshold by cost, the reasons and the whole run](stage_5.md) | 8 | `test_cost.py` `test_explainer.py` `test_pipeline.py` |
| 6a | [The checked bundle, the database and the passwords](stage_6a.md) | 13 | `test_bundle.py` `test_repositories.py` `test_auth.py` |
| 6b | [The server on machine B and the reception client](stage_6b.md) | 11 | `test_fields.py` `test_server.py` `test_layers.py` |

## Checklist

**Stage 1:** ☐ `load_bookings` · ☐ `year_month` · ☐ `LeakCheck.column_score` · ☐ `LeakCheck.scores` · ☐ `LeakCheck.scan` · ☐ `drop_leaks`

**Stage 2:** ☐ `TimeSplit.indexes` · ☐ `TimeSplit.split` · ☐ `random_indexes` · ☐ `Encoder.clean` · ☐ `Encoder.fit` · ☐ `Encoder.raw_matrix` · ☐ `Encoder.transform` · ☐ `Encoder.feature_names` · ☐ `Encoder.to_dict` · ☐ `Encoder.from_dict`

**Stage 3:** ☐ `sigmoid` · ☐ `Model.step` · ☐ `Model.loss` · ☐ `Model.get_params` · ☐ `Model.set_params` · ☐ `LogisticGD.forward` · ☐ `LogisticGD.backward` · ☐ `auc` · ☐ `confusion` · ☐ `metrics` · ☐ `Trainer.run_epoch` · ☐ `Trainer.fit`

**Stage 4:** ☐ `MLP.forward` · ☐ `MLP.backward` · ☐ `make_model` · ☐ `EarlyStopping.on_epoch_end` · ☐ `EarlyStopping.restore` · ☐ `HistoryLogger.on_epoch_end`

**Stage 5:** ☐ `cost` · ☐ `best_threshold` · ☐ `describe` · ☐ `Explainer.contributions` · ☐ `Explainer.reasons` · ☐ `simple_rule` · ☐ `prepare` · ☐ `train_run`

**Stage 6a:** ☐ `Bundle.sha256` · ☐ `Bundle.save` · ☐ `Bundle.load` · ☐ `UserRepository.add` · ☐ `UserRepository.get` · ☐ `UserRepository.set_fails` · ☐ `BookingRepository.add` · ☐ `BookingRepository.by_date` · ☐ `BookingRepository.forecast` · ☐ `RunRepository.add` · ☐ `RunRepository.all` · ☐ `hash_password` · ☐ `Auth.login`

**Stage 6b:** ☐ `check_booking` · ☐ `error` · ☐ `BookingController.deploy` · ☐ `BookingController.handle` · ☐ `BookingController.login` · ☐ `BookingController.booking` · ☐ `BookingController.date` · ☐ `BookingServer.read_line` · ☐ `BookingServer.answer` · ☐ `BookingServer.client` · ☐ `ReservationsController.send`

## The finished project

See [`FINISHED.md`](FINISHED.md): how to run it on two machines, the real results and screenshots.
