"""The comparison model and the factory. Both models have fit and predict_proba (Strategy)."""
from sklearn.ensemble import RandomForestClassifier

from phishguard.ml.logistic import LogisticRegression


class RandomForestModel:
    name = "random_forest"

    def __init__(self, n_trees=300, max_depth=12, seed=0):
        self.n_trees = n_trees
        self.max_depth = max_depth
        self.forest = RandomForestClassifier(n_estimators=n_trees, max_depth=max_depth,
                                             max_features="sqrt", random_state=seed, n_jobs=-1)

    def fit(self, X, y, **ignored):
        self.forest.fit(X, y)
        return self

    def predict_proba(self, X):
        return self.forest.predict_proba(X)[:, 1]

    def importances(self):
        return self.forest.feature_importances_


def create_model(name, **params):
    """Factory: the name from the settings becomes a model object."""
    if name == "logistic_regression":
        return LogisticRegression(params.get("lr", 0.1), params.get("reg", 0.001))
    if name == "random_forest":
        return RandomForestModel(params.get("n_trees", 300), params.get("max_depth", 12))
    raise ValueError(f"unknown model: {name}")
