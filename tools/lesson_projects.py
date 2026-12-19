"""Writes the "In your project" table of every lesson from the real code of the projects.

Every file, function and theory chapter named here is checked against the project's solution/
before anything is written, so the tables cannot point at code that does not exist.

    python tools/lesson_projects.py
"""
import re
from pathlib import Path

HUB = Path(__file__).resolve().parent.parent
NAMES = {"03": "03_CreditDefault", "06": "06_HotelCancel", "09": "09_MatchPredict", "10": "10_SpamClassifier",
         "12": "12_PhishGuard", "13": "13_WineGrader", "14": "14_FaceID"}
SHORT = {k: v[3:] for k, v in NAMES.items()}
P12 = "phishguard/"

# lesson -> [(project, theory chapter, {file: [names]})];  "Class.method" or "function"
ROWS = {
    "01_what_is_learning": [
        ("10", "01_data_and_split", {"model/data.py": ["stratified_split", "overlap"]}),
        ("06", "02_time_split", {"ml/time_split.py": ["TimeSplit.split", "random_indexes"]}),
        ("09", "01_data_and_time", {"ml/matches.py": ["split_years"]}),
        ("12", "02_data_and_domain_split", {P12 + "ml/dataset.py": ["domain_split", "shared_domains"]}),
        ("03", "01_data", {"ml/preprocess.py": ["split"]}),
        ("13", "01_data_and_honesty", {"ml/folds.py": ["stratified_holdout"]}),
        ("14", "01_faces_as_numbers", {"ml/dataset.py": ["split_per_person"]}),
    ],
    "02_feature_scaling": [
        ("13", "02_scaling_and_distance", {"ml/scaler.py": ["StandardScaler", "MinMaxScaler", "make_scaler"],
                                           "ml/tuning.py": ["scaled_folds"]}),
        ("12", "03_features", {P12 + "ml/scaler.py": ["Scaler.fit", "Scaler.transform"]}),
        ("03", "02_features", {"ml/preprocess.py": ["signed_log", "Preprocessor.fit", "Preprocessor.transform"]}),
        ("06", "03_features", {"ml/encoder.py": ["Encoder.fit", "Encoder.transform"]}),
        ("14", "01_faces_as_numbers", {"ml/cropper.py": ["normalise"]}),
        ("10", "03_tfidf", {"model/features.py": ["FeatureEngineer.tfidf_row"]}),
    ],
    "03_confusion_matrix_metrics": [
        ("10", "06_metrics_threshold_cv", {"model/metrics.py": ["confusion", "precision_recall", "f1"]}),
        ("12", "06_threshold_metrics", {P12 + "ml/evaluator.py": ["confusion", "metrics"]}),
        ("06", "06_metrics_threshold", {"ml/evaluator.py": ["confusion", "metrics"]}),
        ("03", "04_threshold_and_tuning", {"ml/metrics.py": ["confusion", "precision_recall"]}),
        ("13", "05_honest_evaluation", {"ml/scores.py": ["confusion", "per_class", "macro_f1"]}),
        ("14", "06_unknown_and_not_a_face", {"ml/evaluator.py": ["accuracy", "per_person"]}),
        ("09", "04_scoring_probabilities", {"ml/evaluator.py": ["accuracy", "report", "by_group"]}),
    ],
    "04_threshold_roc": [
        ("10", "06_metrics_threshold_cv", {"model/threshold.py": ["ThresholdSelector.choose"],
                                           "model/metrics.py": ["roc_curve", "auc"]}),
        ("12", "06_threshold_metrics", {P12 + "ml/evaluator.py": ["choose_threshold", "auc"]}),
        ("06", "06_metrics_threshold", {"ml/evaluator.py": ["cost", "best_threshold", "auc"]}),
        ("03", "04_threshold_and_tuning", {"ml/threshold.py": ["ThresholdPicker.pick"],
                                           "ml/metrics.py": ["roc_curve", "auc"]}),
        ("14", "06_unknown_and_not_a_face", {"ml/reject.py": ["choose_t_prob", "choose_t_face"]}),
    ],
    "05_cross_validation_leakage": [
        ("13", "05_honest_evaluation", {"ml/folds.py": ["stratified_kfold"], "ml/evaluation.py": ["nested_cv", "optimistic"],
                                        "ml/loader.py": ["find_duplicates"]}),
        ("10", "06_metrics_threshold_cv", {"model/comparator.py": ["stratified_folds", "ModelComparator.cross_validate"]}),
        ("12", "02_data_and_domain_split", {P12 + "ml/tuning.py": ["domain_folds", "cross_validate"],
                                            P12 + "data/repositories.py": ["DatasetRepository.leaking_domains"]}),
        ("06", "01_leakage", {"ml/leak_check.py": ["LeakCheck.scan", "drop_leaks"],
                              "ml/compare.py": ["random_vs_time"]}),
        ("09", "05_tuning", {"ml/tuning.py": ["grid_elo", "grid_lr"]}),
        ("03", "04_threshold_and_tuning", {"ml/preprocess.py": ["Preprocessor.fit"], "ml/tuning.py": ["grid_logistic"]}),
        ("14", "05_training_callbacks_tuning", {"ml/dataset.py": ["split_per_person", "choose_strangers"]}),
    ],
    "06_text_preprocessing": [
        ("10", "02_text_to_tokens", {"model/email_parser.py": ["parse"],
                                     "model/tokenizer.py": ["load_stopwords", "Tokenizer.words", "Tokenizer.tokens"]}),
        ("12", "01_url_parsing", {P12 + "ml/parser.py": ["UrlParser.parse"]}),
    ],
    "07_tfidf": [
        ("10", "03_tfidf", {"model/features.py": ["FeatureEngineer.fit", "FeatureEngineer.tfidf_row", "FeatureEngineer.transform"]}),
    ],
    "08_vectors_cosine": [
        ("14", "06_unknown_and_not_a_face", {"ml/nearest.py": ["NearestNeighbour.distances"]}),
        ("13", "02_scaling_and_distance", {"ml/metrics.py": ["weighted_minkowski"]}),
    ],
    "11_naive_bayes": [
        ("10", "04_naive_bayes", {"model/naive_bayes.py": ["NBClassifier.fit", "NBClassifier.scores",
                                                           "NBClassifier.predict_proba", "NBClassifier.weights"]}),
    ],
    "12_logistic_regression": [
        ("12", "04_logistic", {P12 + "ml/logistic.py": ["LogisticRegression.gradients", "LogisticRegression.update",
                                                        "LogisticRegression.fit"]}),
        ("10", "05_logistic", {"model/logreg.py": ["LogRegClassifier.forward", "LogRegClassifier.backward", "LogRegClassifier.step"]}),
        ("06", "04_logistic", {"ml/models.py": ["LogisticGD.forward", "LogisticGD.backward"]}),
        ("03", "03_logistic_gd", {"ml/models.py": ["sigmoid", "LogisticGD.forward", "LogisticGD.backward"]}),
        ("09", "02_elo", {"ml/elo.py": ["expected", "EloRater.update", "logistic_loss"]}),
    ],
    "13_trees_forests": [
        ("12", "05_callbacks_tuning_forest", {P12 + "ml/forest.py": ["RandomForestModel.fit", "RandomForestModel.importances"]}),
    ],
    "14_svm_calibration": [
        ("09", "04_scoring_probabilities", {"ml/evaluator.py": ["calibration", "brier"]}),
    ],
    "15_knn": [
        ("13", "03_knn_vote_and_imbalance", {"ml/knn.py": ["vote", "KNNClassifier.predict", "KNNClassifier.explain"],
                                             "ml/metrics.py": ["powered"]}),
        ("14", "06_unknown_and_not_a_face", {"ml/nearest.py": ["NearestNeighbour.predict_proba"]}),
    ],
    "16_kdtree": [
        ("13", "04_kdtree", {"ml/kdtree.py": ["KDTreeIndex.make", "KDTreeIndex.search"], "ml/index.py": ["LinearIndex.query"],
                             "ml/prune.py": ["curve"]}),
    ],
    "17_feature_weights": [
        ("13", "06_tuning_weights_callbacks", {"ml/weights.py": ["learn_weights"],
                                               "ml/fold_distances.py": ["FoldDistances.changed", "FoldDistances.score"]}),
        ("03", "06_fairness_and_reasons", {"ml/explainer.py": ["Explainer.reasons"]}),
        ("06", "04_logistic", {"ml/explainer.py": ["Explainer.contributions", "Explainer.reasons"]}),
        ("10", "04_naive_bayes", {"model/explainer.py": ["Explainer.top_reasons"]}),
        ("12", "04_logistic", {P12 + "ml/logistic.py": ["LogisticRegression.contributions"],
                               P12 + "ml/explainer.py": ["Explainer.explain"]}),
    ],
    "18_url_features_entropy": [
        ("12", "03_features", {P12 + "ml/parser.py": ["UrlParser.parse", "registrable_domain"],
                               P12 + "ml/features.py": ["entropy"], P12 + "ml/features_text.py": ["CharEntropy"],
                               P12 + "ml/extractor.py": ["FeatureExtractor.extract"]}),
    ],
    "19_images_as_numbers": [
        ("14", "01_faces_as_numbers", {"ml/cropper.py": ["FaceCropper.cut", "normalise"], "ml/dataset.py": ["load_olivetti"]}),
    ],
    "20_neurons_softmax": [
        ("14", "04_softmax", {"ml/softmax.py": ["softmax", "SoftmaxClassifier.forward"]}),
        ("09", "03_softmax_gd", {"ml/softmax.py": ["softmax", "SoftmaxGD.forward"]}),
        ("13", "07_softmax_and_network", {"ml/softmax.py": ["SoftmaxClassifier.forward"]}),
        ("06", "05_network", {"ml/models.py": ["MLP.forward"]}),
        ("03", "05_network", {"ml/models.py": ["SmallMLP.forward"]}),
    ],
    "21_backprop_optimizers": [
        ("03", "05_network", {"ml/models.py": ["SmallMLP.backward", "Classifier.step"]}),
        ("06", "05_network", {"ml/models.py": ["MLP.backward", "Model.step"]}),
        ("13", "07_softmax_and_network", {"ml/mlp.py": ["NeuralNetClassifier.backward"], "ml/netfit.py": ["sgd_step"]}),
        ("14", "04_softmax", {"ml/softmax.py": ["SoftmaxClassifier.backward", "SoftmaxClassifier.step"]}),
        ("09", "03_softmax_gd", {"ml/softmax.py": ["SoftmaxGD.backward", "SoftmaxGD.step"]}),
    ],
    "24_training_in_practice": [
        ("06", "05_network", {"ml/callbacks.py": ["EarlyStopping.on_epoch_end", "EarlyStopping.restore"], "ml/trainer.py": ["Trainer.fit"]}),
        ("03", "05_network", {"ml/callbacks.py": ["EarlyStopping.restore"], "ml/tuning.py": ["grid_network"]}),
        ("12", "05_callbacks_tuning_forest", {P12 + "ml/callbacks.py": ["ReduceLR", "Checkpoint"]}),
        ("13", "07_softmax_and_network", {"ml/netfit.py": ["class_weights", "train_net"]}),
        ("14", "05_training_callbacks_tuning", {"ml/trainer.py": ["Trainer.fit"], "ml/tuning.py": ["grid_search"]}),
        ("09", "05_tuning", {"ml/callbacks.py": ["EarlyStopping.restore"], "ml/tuning.py": ["grid_lr"]}),
        ("10", "05_logistic", {"model/callbacks.py": ["EarlyStopping", "Checkpoint"]}),
    ],
    "25_face_detection_haar": [
        ("14", "06_unknown_and_not_a_face", {"ml/cropper.py": ["FaceCropper.find_face", "FaceCropper.is_small_face"]}),
    ],
    "31_tcp_framing": [
        ("06", "07_server_security", {"server/server.py": ["BookingServer.read_line", "BookingServer.client"],
                                      "controllers/reservations_controller.py": ["ReservationsController.send"]}),
        ("03", "07_system_security", {"server/credit_server.py": ["CreditServer.serve_client"],
                                      "controllers/credit_client.py": ["CreditClient.exchange"]}),
        ("09", "07_system_security", {"server/match_server.py": ["MatchServer.serve_client"],
                                      "controllers/match_client.py": ["MatchClient.exchange"]}),
        ("10", "07_server_security", {"server/socket_server.py": ["SocketServer.serve_client"],
                                      "presenter/scan_client.py": ["ScanClient.send"]}),
        ("12", "07_server_security", {P12 + "server/socket_server.py": ["SocketServer.serve_client"],
                                      P12 + "controllers/scan_client.py": ["ScanClient.send"]}),
        ("13", "08_two_machines_security", {"server/grade_server.py": ["GradeServer.serve_client"],
                                            "controllers/grade_client.py": ["GradeClient.send"]}),
        ("14", "07_server_privacy_security", {"server/id_server.py": ["IdServer.serve_client"],
                                              "controllers/id_client.py": ["IdClient.send"]}),
    ],
    "32_threads_locks": [
        ("10", "07_server_security", {"server/protocol.py": ["ModelHolder.get", "ModelHolder.swap"],
                                      "server/socket_server.py": ["SocketServer.client_thread"]}),
        ("06", "07_server_security", {"server/server.py": ["BookingServer.welcome"],
                                      "controllers/train_controller.py": ["TrainController.start"]}),
        ("03", "07_system_security", {"data_access/db.py": ["Database.write"],
                                      "server/credit_server.py": ["CreditServer.client_thread"]}),
        ("09", "07_system_security", {"server/controller.py": ["MatchController.deploy"]}),
        ("12", "07_server_security", {P12 + "data/database.py": ["Database.get"]}),
        ("13", "08_two_machines_security", {"server/grade_server.py": ["GradeServer.client_thread"]}),
        ("14", "07_server_privacy_security", {"controllers/train_controller.py": ["TrainController.start_training"]}),
    ],
    "33_databases": [
        ("03", "07_system_security", {"data_access/repositories.py": ["ScoreRepository.save_many", "UserRepository.fails_since"]}),
        ("06", "07_server_security", {"data_access/repositories.py": ["BookingRepository.forecast", "UserRepository.set_fails"]}),
        ("09", "07_system_security", {"data_access/repositories.py": ["RatingRepository.replace_all", "PredictionRepository.mine"]}),
        ("10", "07_server_security", {"data_access/feedback_repo.py": ["FeedbackRepository.error_rate_last_week"],
                                      "data_access/key_repo.py": ["KeyRepository.role_of"]}),
        ("12", "07_server_security", {P12 + "data/repositories.py": ["ScanRepository.daily_stats", "KeyRepository.role_of"]}),
        ("13", "08_two_machines_security", {"data_access/wine_repository.py": ["WineRepository.duplicates", "WineRepository.approve"]}),
        ("14", "07_server_privacy_security", {"data_access/repositories.py": ["RequestRepository.results_by_day"],
                                              "data_access/people_store.py": ["PeopleStore.delete"]}),
    ],
    "34_pca_eigenfaces": [
        ("14", "02_pca_gram_trick", {"ml/pca.py": ["PCA.fit", "PCA.recon_error", "PCA.explained"],
                                     "ml/power_iteration.py": ["top_eigen"]}),
    ],
    "35_elo_ratings": [
        ("09", "02_elo", {"ml/elo.py": ["expected", "EloRater.update", "logistic_loss"]}),
    ],
    "36_monte_carlo": [
        ("09", "06_monte_carlo", {"ml/simulator.py": ["GroupStage.advance", "KnockoutStage.advance", "TournamentSimulator.run"]}),
    ],
    "37_fairness_by_group": [
        ("03", "06_fairness_and_reasons", {"ml/fairness.py": ["by_group", "gap"]}),
        ("09", "04_scoring_probabilities", {"ml/evaluator.py": ["by_group", "calibration"]}),
    ],
    "38_passwords_keys_tls": [
        ("03", "07_system_security", {"server/auth.py": ["hash_password", "Auth.locked", "Auth.login"],
                                      "server/credit_server.py": ["CreditServer.client_thread"]}),
        ("06", "07_server_security", {"server/auth.py": ["hash_password", "Auth.login"],
                                      "server/server.py": ["BookingServer.welcome"]}),
        ("09", "07_system_security", {"server/auth.py": ["hash_password", "Auth.locked", "Auth.login"],
                                      "server/match_server.py": ["MatchServer.client_thread"]}),
        ("10", "07_server_security", {"server/keys.py": ["new_key", "key_hash"],
                                      "server/socket_server.py": ["SocketServer.client_thread"]}),
        ("12", "07_server_security", {P12 + "server/keys.py": ["new_key", "key_hash"],
                                      P12 + "server/socket_server.py": ["SocketServer.client_thread"]}),
        ("13", "08_two_machines_security", {"server/keys.py": ["new_key", "key_hash"],
                                            "server/grade_server.py": ["GradeServer.client_thread"]}),
        ("14", "07_server_privacy_security", {"server/auth.py": ["hash_password", "check_password"],
                                              "server/id_server.py": ["IdServer.client_thread"]}),
    ],
}

STUDENT = {"03": "Kosai", "06": "Eran", "09": "Dani", "10": "Laith", "12": "Liraz", "13": "Seif", "14": "Ryan"}

SEE = ("**you** = you write it in that stage of `04_build/` · **given** = it comes ready-made in `starter/`, and you\n"
       "must still be able to explain it. To see it working, follow your project's `07_guide/run_it.md`.\n")
NONE = ("No project of this year uses this. It stays here as background: it is useful to know, and a good "
        "question to be ready for in the defence (\"why didn't you use ...?\").")


def has(text, name):
    if "." not in name:
        return re.search(rf"^(def|class) {name}\b", text, re.M) or re.search(rf"^{name} = ", text, re.M)
    cls, meth = name.split(".")
    body = re.search(rf"^class {cls}\b.*?(?=^class |\Z)", text, re.M | re.S)
    return body and re.search(rf"^    def {meth}\b", body.group(0), re.M)


def tasks(folder):
    """{"path::Class.method": stage} - the functions the student writes (tools/tasks/<project>.txt)."""
    found, stage = {}, None
    for line in (HUB / "tools" / "tasks" / f"{folder}.txt").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            stage = line[3:].split("|")[0].strip()
        elif "::" in line and not line.startswith("#"):
            found[line.split("|")[0].strip()] = stage
    return found


def who(todo, path, name):
    """'stage 3' when the student writes it, 'given' when it comes ready-made."""
    if f"{path}::{name}" in todo:
        return f"you, stage {todo[f'{path}::{name}']}"
    parts = sorted({s for k, s in todo.items() if k.startswith(f"{path}::{name}.")})
    return f"you, stage {', '.join(parts)} - in part" if parts else "given"


def row(num, theory, files):
    folder = NAMES[num]
    todo = tasks(folder)
    parts, given = [], False
    for path, names in files.items():
        text = (HUB / folder / "solution" / path).read_text(encoding="utf-8")
        marks = []
        for n in names:
            assert has(text, n), f"{folder}/{path}: no {n}"
            marks.append(f"`{n}` ({who(todo, path, n)})")
            given = given or marks[-1].endswith("(given)")
        parts.append(f"`{path}` → " + ", ".join(marks))
    chapter = HUB / folder / "01_theory" / f"{theory}.md"
    assert chapter.exists(), chapter
    parts.append(f"theory [`{theory}`](../../{folder}/01_theory/{theory}.md)")
    if given:
        parts.append(f"given code explained: [`given_code`](../../{folder}/07_guide/given_code.md)")
    return f"| [{SHORT[num]}](../../{folder}/START_HERE.md) | " + " · ".join(parts) + " |"


def table(lesson):
    rows = ROWS.get(lesson)
    if not rows:
        return NONE + "\n"
    return ("| Project | Where |\n|---|---|\n" + "\n".join(row(*r) for r in rows) + "\n\n" + SEE)


def stages():
    """{(project, lesson number): stage} from the lesson table in every START_HERE.md."""
    found = {}
    for num, folder in NAMES.items():
        for line in (HUB / folder / "START_HERE.md").read_text(encoding="utf-8").splitlines():
            if line.startswith("|") and "lessons/" in line:
                stage = line.rstrip(" |").rsplit("|", 1)[1].strip()
                for n in re.findall(r"lessons/(\d\d)_", line):
                    found.setdefault((num, n), stage)
    return found


def for_line(lesson, where):
    rows = ROWS.get(lesson)
    if not rows:
        return "background - no project this year"
    people = []
    for num, _, _ in rows:
        stage = where.get((num, lesson[:2]))
        people.append(f"{STUDENT[num]} ({SHORT[num]}" + (f" stage {stage})" if stage else ")"))
    return " · ".join(people)


def main():
    where = stages()
    for lesson_dir in sorted((HUB / "lessons").glob("[0-9][0-9]_*")):
        md = lesson_dir / "LESSON.md"
        text = md.read_text(encoding="utf-8")
        m = re.search(r"^(## [^\n]*In your project\n)(.*?)(?=^## )", text, re.M | re.S)
        if not m:
            continue
        new = text[:m.start(2)] + "\n" + table(lesson_dir.name) + "\n" + text[m.end(2):]
        new = re.sub(r"^> \*\*For:\*\* .*?(?= &nbsp;·&nbsp;|$)", "> **For:** " + for_line(lesson_dir.name, where),
                     new, count=1, flags=re.M)
        md.write_text(new, encoding="utf-8")
        print("  wrote", lesson_dir.name, len(ROWS.get(lesson_dir.name, [])), "projects")


if __name__ == "__main__":
    main()
