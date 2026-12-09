"""The three systems compared in MP 10. All follow the sklearn API
(fit / predict / predict_proba / classes_) so evaluate() and
sklearn's permutation_importance can treat them the same way.

  PrototypeClassifier  = MP 7 fixed-demonstration baseline (50 fixed exemplars,
                         nearest class centroid, as in our MP 9 notebook)
  KNNRetrievalClassifier = MP 9 top-k retrieval system (FAISS IndexFlatIP,
                         majority vote of the k nearest exemplars)
  LinearModel          = logistic regression, used for linear-term contributions
"""
import faiss
import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.linear_model import LogisticRegression
from xgboost import XGBClassifier


def _unit(X):
    X = np.ascontiguousarray(X, dtype=np.float32)
    n = np.linalg.norm(X, axis=1, keepdims=True)
    return X / np.where(n > 0, n, 1)


class PrototypeClassifier(ClassifierMixin, BaseEstimator):
    def __init__(self, tau=1.0):
        self.tau = tau

    def fit(self, X, y):
        y = np.asarray(y)
        self.classes_ = np.unique(y)
        Xn = _unit(X)
        self.centroids_ = _unit(np.stack([Xn[y == c].mean(0) for c in self.classes_]))
        return self

    def predict_proba(self, X):
        s = _unit(X) @ self.centroids_.T / self.tau       # cosine to each centroid
        s = np.exp(s - s.max(1, keepdims=True))
        return (s / s.sum(1, keepdims=True)).astype(float)

    def predict(self, X):
        return self.classes_[self.predict_proba(X).argmax(1)]


class KNNRetrievalClassifier(ClassifierMixin, BaseEstimator):
    def __init__(self, k=5):
        self.k = k

    def fit(self, X, y):
        self.y_pool_ = np.asarray(y)
        self.classes_ = np.unique(self.y_pool_)
        self.X_pool_ = _unit(X)
        self.index_ = faiss.IndexFlatIP(self.X_pool_.shape[1])
        self.index_.add(self.X_pool_)
        return self

    def search(self, X, k=None):
        """Returns (similarities, pool indices), best first."""
        return self.index_.search(_unit(X), k or self.k)

    def predict_proba(self, X):
        _, idx = self.search(X)
        n_pos = (self.y_pool_[idx] == 1).sum(1)
        p1 = (n_pos + 0.5) / (self.k + 1.0)                 # vote share, smoothed off 0/1
        return np.column_stack([1 - p1, p1]).astype(float)

    def predict(self, X):
        # ties (possible for even k) go to the legitimate class
        return (self.predict_proba(X)[:, 1] > 0.5).astype(int)


class LinearModel(ClassifierMixin, BaseEstimator):
    """Project baseline: class-weighted logistic regression."""

    def __init__(self, C=1.0, class_weight="balanced"):
        self.C = C
        self.class_weight = class_weight

    def fit(self, X, y):
        self.lr_ = LogisticRegression(C=self.C, class_weight=self.class_weight,
                                      max_iter=3000).fit(X, y)
        self.classes_ = self.lr_.classes_
        return self

    def predict_proba(self, X):
        return self.lr_.predict_proba(X).astype(float)

    def predict(self, X):
        return self.lr_.predict(X)

    def contributions(self, x):
        """Linear term per feature: coef_j * x_j (pushes the fraud log-odds up or down)."""
        return self.lr_.coef_[0] * np.asarray(x, float)


class XGBModel(ClassifierMixin, BaseEstimator):
    """Project advanced model: XGBoost with scale_pos_weight = n_legit / n_fraud.
    Fixed settings (pre-registered), no tuning on the test period."""

    def __init__(self, n_estimators=300, max_depth=4, learning_rate=0.05, subsample=0.8, seed=42):
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.learning_rate = learning_rate
        self.subsample = subsample
        self.seed = seed

    def fit(self, X, y):
        y = np.asarray(y)
        self.classes_ = np.unique(y)
        self.xgb_ = XGBClassifier(
            n_estimators=self.n_estimators, max_depth=self.max_depth,
            learning_rate=self.learning_rate, subsample=self.subsample,
            scale_pos_weight=float((y == 0).sum() / max((y == 1).sum(), 1)),
            tree_method="hist", n_jobs=2, random_state=self.seed, eval_metric="aucpr")
        self.xgb_.fit(X, y)
        return self

    def predict_proba(self, X):
        p1 = self.xgb_.predict_proba(X)[:, 1].astype(float)
        return np.column_stack([1 - p1, p1])

    def predict(self, X):
        return (self.predict_proba(X)[:, 1] >= 0.5).astype(int)

    def contributions(self, x):
        """Per-feature contribution to the fraud log-odds for one row (TreeSHAP)."""
        from xgboost import DMatrix
        c = self.xgb_.get_booster().predict(DMatrix(np.atleast_2d(x)), pred_contribs=True)
        return c[0, :-1]                                   # last column is the bias
