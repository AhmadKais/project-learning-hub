# Solve it - all the functions, stage by stage

Your starter has **49 empty functions**. Each one says `raise NotImplementedError("stage N")`. Fill them stage by stage; after each stage its tests must be green.

Every page gives the problem in plain words, the test to run, and the solution (hidden - click to open).

| Stage | Title | Functions | Tests |
|---|---|---|---|
| 1 | [The data: read, check, merge old names, split by years](stage_1.md) | 5 | `test_matches.py` |
| 2 | [Elo ratings](stage_2.md) | 6 | `test_elo.py` |
| 3 | [Softmax regression with gradient descent](stage_3.md) | 7 | `test_softmax.py` |
| 4 | [Baselines, scores, calibration and tuning](stage_4.md) | 7 | `test_models_evaluator.py` |
| 5 | [The tournament simulation](stage_5.md) | 6 | `test_simulator.py` |
| 6a | [The bundle, the predictor, the database and the login](stage_6a.md) | 9 | `test_bundle_predictor.py` `test_repositories_auth.py` |
| 6b | [The server and the client](stage_6b.md) | 6 | `test_server.py` |
| 7 | [The two windows and their controllers](stage_7.md) | 3 | `test_controllers_layers.py` |

## Checklist

**Stage 1:** ☐ `Match.outcome` · ☐ `load_matches` · ☐ `kind` · ☐ `continents` · ☐ `split_years`

**Stage 2:** ☐ `expected` · ☐ `EloRater.diff` · ☐ `EloRater.k_of` · ☐ `EloRater.update` · ☐ `EloRater.run` · ☐ `logistic_loss`

**Stage 3:** ☐ `features` · ☐ `softmax` · ☐ `SoftmaxGD.loss` · ☐ `SoftmaxGD.backward` · ☐ `SoftmaxGD.step` · ☐ `SoftmaxGD.fit` · ☐ `EarlyStopping.on_epoch_end`

**Stage 4:** ☐ `FrequencyModel.fit` · ☐ `EloDrawModel.predict_proba` · ☐ `log_loss` · ☐ `brier` · ☐ `calibration` · ☐ `by_group` · ☐ `grid_elo`

**Stage 5:** ☐ `GroupStage.fixtures` · ☐ `GroupStage.advance` · ☐ `KnockoutStage.advance` · ☐ `check_groups` · ☐ `TournamentSimulator.play` · ☐ `TournamentSimulator.run`

**Stage 6a:** ☐ `save_bundle` · ☐ `load_bundle` · ☐ `Predictor.probabilities` · ☐ `Predictor.add_result` · ☐ `RatingRepository.top` · ☐ `UserRepository.fails_since` · ☐ `hash_password` · ☐ `Auth.login` · ☐ `Auth.who`

**Stage 6b:** ☐ `MatchController.handle` · ☐ `MatchController.predict` · ☐ `MatchController.simulate` · ☐ `MatchController.deploy` · ☐ `MatchServer.serve_client` · ☐ `MatchClient.send`

**Stage 7:** ☐ `ClientController.login` · ☐ `ClientController.parse_groups` · ☐ `TrainController.train`

## The finished project

See [`FINISHED.md`](FINISHED.md): how to run it on two machines, the real results and screenshots.
