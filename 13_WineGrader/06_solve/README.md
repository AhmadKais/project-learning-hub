# Solve it - all the functions, stage by stage

Your starter has **61 empty functions**. Each one says `raise NotImplementedError("stage N")`. Fill them stage by stage; after each stage its tests must be green.

Every page gives the problem in plain words, the test to run, and the solution (hidden - click to open).

| Stage | Title | Functions | Tests |
|---|---|---|---|
| 1 | [The data: read, check, find the copies, the wines table](stage_1.md) | 7 | `test_loader.py` `test_wine_db.py` |
| 2 | [Data analysis and reliability](stage_2.md) | 3 | `test_analysis.py` |
| 3 | [Scaling, distance and the linear search](stage_3.md) | 8 | `test_scaling_distance.py` |
| 4 | [k-NN, the baselines, the scores, the folds](stage_4.md) | 9 | `test_knn.py` |
| 5 | [The k-d tree](stage_5.md) | 3 | `test_kdtree.py` |
| 6 | [Tuning, callbacks and learned weights](stage_6.md) | 8 | `test_folds_distances.py` `test_callbacks_weights.py` |
| 6b | [Softmax, the network and the nested comparison](stage_6b.md) | 9 | `test_nets.py` `test_evaluation.py` |
| 7a | [The bundle, the grading service, the database](stage_7a.md) | 6 | `test_bundle_grading.py` `test_repositories.py` |
| 7b | [The server, the client and the lab windows](stage_7b.md) | 6 | `test_server.py` `test_controllers_layers.py` |
| 8 | [Measure the k-d tree and finish](stage_8.md) | 2 | `test_prune.py` |

## Checklist

**Stage 1:** ☐ `to_grade` · ☐ `check_row` · ☐ `read_csv` · ☐ `find_duplicates` · ☐ `Database.write_many` · ☐ `WineRepository.add_many` · ☐ `WineRepository.training_set`

**Stage 2:** ☐ `outliers` · ☐ `correlations` · ☐ `WineRepository.duplicates`

**Stage 3:** ☐ `StandardScaler.fit` · ☐ `StandardScaler.transform` · ☐ `StandardScaler.inverse` · ☐ `MinMaxScaler.fit` · ☐ `weighted_minkowski` · ☐ `powered` · ☐ `powered_matrix` · ☐ `LinearIndex.query`

**Stage 4:** ☐ `vote` · ☐ `KNNClassifier.fit` · ☐ `KNNClassifier.explain` · ☐ `CentroidClassifier.fit` · ☐ `CentroidClassifier.predict` · ☐ `confusion` · ☐ `per_class` · ☐ `stratified_kfold` · ☐ `stratified_holdout`

**Stage 5:** ☐ `KDTreeIndex.split` · ☐ `KDTreeIndex.push` · ☐ `KDTreeIndex.search`

**Stage 6:** ☐ `FoldDistances.changed` · ☐ `FoldDistances.nearest` · ☐ `FoldDistances.predict` · ☐ `Checkpoint.on_end` · ☐ `EarlyStopping.on_end` · ☐ `sweep_k` · ☐ `choose` · ☐ `learn_weights`

**Stage 6b:** ☐ `softmax` · ☐ `class_weights` · ☐ `weighted_ce` · ☐ `output_grad` · ☐ `sgd_step` · ☐ `SoftmaxClassifier.backward` · ☐ `NeuralNetClassifier.forward` · ☐ `NeuralNetClassifier.backward` · ☐ `run_fold`

**Stage 7a:** ☐ `Bundle.load` · ☐ `check_wine` · ☐ `GradingService.grade` · ☐ `GradingService.audit` · ☐ `EvaluationRepository.add` · ☐ `ServerRepository.take_pending`

**Stage 7b:** ☐ `ServerController.handle` · ☐ `ServerController.deploy` · ☐ `GradeServer.serve_client` · ☐ `GradeClient.send` · ☐ `AppController.parse` · ☐ `ClassifyView.show`

**Stage 8:** ☐ `compare` · ☐ `curve`

## The finished project

See [`FINISHED.md`](FINISHED.md): how to run it on two machines, the real results and screenshots.
