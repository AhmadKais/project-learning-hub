# Solve it - all the functions, stage by stage

Your starter has **53 empty functions**. Each one says `raise NotImplementedError("stage N")`. Fill them stage by stage; after each stage its tests must be green.

Every page gives the problem in plain words, the test to run, and the solution (hidden - click to open).

| Stage | Title | Functions | Tests |
|---|---|---|---|
| 1 | [The faces: load, prepare and split per person](stage_1.md) | 5 | `test_dataset.py` |
| 2 | [PCA: the Gram trick and power iteration](stage_2.md) | 7 | `test_power_iteration.py` `test_pca.py` |
| 3 | [Softmax, the gradient and the callbacks](stage_3.md) | 11 | `test_softmax.py` `test_callbacks.py` |
| 4 | [Tuning, strangers and the reject rule](stage_4.md) | 9 | `test_reject.py` `test_tuning.py` |
| 5 | [The face cutter, the identifier and consent](stage_5.md) | 6 | `test_cropper.py` `test_people.py` `test_identifier.py` |
| 6a | [The model bundle, the database and passwords](stage_6a.md) | 7 | `test_bundle.py` `test_repositories.py` |
| 6b | [The TLS server and the client](stage_6b.md) | 5 | `test_server.py` `test_reconnect.py` |
| 7 | [The two windows and their controllers](stage_7.md) | 3 | `test_controllers.py` `test_security.py` |

## Checklist

**Stage 1:** ☐ `normalise` · ☐ `load_olivetti` · ☐ `split_per_person` · ☐ `choose_strangers` · ☐ `labels`

**Stage 2:** ☐ `top_eigen` · ☐ `PCA.fit` · ☐ `PCA.project` · ☐ `PCA.reconstruct` · ☐ `PCA.recon_error` · ☐ `PCA.coefficients` · ☐ `PCA.explained`

**Stage 3:** ☐ `softmax` · ☐ `SoftmaxClassifier.forward` · ☐ `SoftmaxClassifier.cross_entropy` · ☐ `SoftmaxClassifier.loss` · ☐ `SoftmaxClassifier.backward` · ☐ `SoftmaxClassifier.step` · ☐ `SoftmaxClassifier.train_epoch` · ☐ `NearestNeighbour.predict_proba` · ☐ `EarlyStopping.on_epoch_end` · ☐ `EarlyStopping.on_train_end` · ☐ `Trainer.fit`

**Stage 4:** ☐ `accuracy` · ☐ `per_person` · ☐ `rejection_rates` · ☐ `choose_t_face` · ☐ `choose_t_prob` · ☐ `RejectRule.decide` · ☐ `train_one` · ☐ `grid_search` · ☐ `strangers`

**Stage 5:** ☐ `FaceCropper.decode` · ☐ `FaceCropper.is_small_face` · ☐ `FaceCropper.cut` · ☐ `Identifier.identify` · ☐ `PeopleStore.add` · ☐ `PeopleStore.delete`

**Stage 6a:** ☐ `Bundle.save` · ☐ `Bundle.load` · ☐ `RunRepository.compare_k` · ☐ `RequestRepository.add` · ☐ `RequestRepository.results_by_day` · ☐ `hash_password` · ☐ `check_password`

**Stage 6b:** ☐ `IdController.handle` · ☐ `IdController.identify` · ☐ `IdController.deploy` · ☐ `IdServer.serve_client` · ☐ `IdClient.send`

**Stage 7:** ☐ `CameraController.identify_file` · ☐ `TrainController.faces_from_files` · ☐ `TrainController.start_training`

## The finished project

See [`FINISHED.md`](FINISHED.md): how to run it on two machines, the real results and screenshots.
