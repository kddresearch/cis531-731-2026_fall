"""Post-hoc calibrators for the positive (fraud) probability."""
import numpy as np
from scipy.optimize import minimize_scalar
from sklearn.isotonic import IsotonicRegression

EPS = 1e-6


def _logit(p):
    p = np.clip(np.asarray(p, float), EPS, 1 - EPS)
    return np.log(p / (1 - p))


class TemperatureScaler:
    """p_cal = sigmoid(logit(p) / T). One number T, fitted by minimizing log loss.
    T > 1 softens over-confident scores, T < 1 sharpens timid ones."""

    def fit(self, p, y):
        z, y = _logit(p), np.asarray(y, float)

        def nll(t):
            q = np.clip(1 / (1 + np.exp(-z / t)), EPS, 1 - EPS)
            return -np.mean(y * np.log(q) + (1 - y) * np.log(1 - q))

        self.T_ = float(minimize_scalar(nll, bounds=(0.05, 50), method="bounded").x)
        return self

    def transform(self, p):
        return 1 / (1 + np.exp(-_logit(p) / self.T_))


class IsotonicCalibrator:
    """Monotone step function from score to observed fraud rate."""

    def fit(self, p, y):
        self.iso_ = IsotonicRegression(y_min=0, y_max=1, out_of_bounds="clip").fit(p, y)
        return self

    def transform(self, p):
        return np.clip(self.iso_.predict(np.asarray(p, float)), 0, 1)
