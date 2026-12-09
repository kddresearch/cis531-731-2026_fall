"""Bootstrap CIs, paired bootstrap test, exact McNemar, Benjamini-Hochberg."""
import numpy as np
from scipy.stats import binomtest

from . import metrics as M


def macro_f1_from_preds(y, p, n_labels=2):
    return M.macro_f1(M.confusion_matrix(y, p, n_labels))


def binary_macro_f1_rows(y, p, idx):
    """Vectorized binary macro-F1 for many resamples at once.
    idx: (B, n) row indices. Same formula as metrics.macro_f1 (tested to match)."""
    yy, pp = y[idx].astype(bool), p[idx].astype(bool)
    out = 0.0
    for pos_y, pos_p in ((yy, pp), (~yy, ~pp)):           # class 1, then class 0
        tp = (pos_y & pos_p).sum(1)
        fp = (~pos_y & pos_p).sum(1)
        fn = (pos_y & ~pos_p).sum(1)
        denom = 2 * tp + fp + fn
        out = out + np.where(denom > 0, 2 * tp / np.maximum(denom, 1), 0.0)
    return out / 2


def bootstrap_ci(values_fn, n, B=2000, seed=42, alpha=0.05):
    """Percentile CI. values_fn(idx) -> statistic on resampled rows idx."""
    rng = np.random.default_rng(seed)
    stats = np.array([values_fn(rng.integers(0, n, n)) for _ in range(B)])
    lo, hi = np.percentile(stats, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    return float(lo), float(hi)


def paired_bootstrap(y, pred_a, pred_b, B=10_000, seed=42, n_labels=2):
    """Delta = macroF1(A) - macroF1(B). Both systems are scored on the SAME
    resampled items each round (that is what makes it paired).
    p-value: shift method, P(|Delta* - Delta_hat| >= |Delta_hat|)."""
    y, pred_a, pred_b = map(np.asarray, (y, pred_a, pred_b))
    n = len(y)
    d_hat = macro_f1_from_preds(y, pred_a, n_labels) - macro_f1_from_preds(y, pred_b, n_labels)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, (B, n))
    if n_labels == 2:
        d = binary_macro_f1_rows(y, pred_a, idx) - binary_macro_f1_rows(y, pred_b, idx)
    else:
        d = np.array([macro_f1_from_preds(y[i], pred_a[i], n_labels)
                      - macro_f1_from_preds(y[i], pred_b[i], n_labels) for i in idx])
    lo, hi = np.percentile(d, [2.5, 97.5])
    p = float(np.mean(np.abs(d - d_hat) >= abs(d_hat) - 1e-12))
    return {"delta": float(d_hat), "ci95": [float(lo), float(hi)], "p_value": p, "B": B}


def mcnemar_exact(y, pred_a, pred_b):
    """b = A right & B wrong, c = A wrong & B right. Exact binomial test on b vs c."""
    y, pred_a, pred_b = map(np.asarray, (y, pred_a, pred_b))
    ra, rb = pred_a == y, pred_b == y
    b, c = int((ra & ~rb).sum()), int((~ra & rb).sum())
    p = 1.0 if b + c == 0 else float(binomtest(b, b + c, 0.5).pvalue)
    return {"b": b, "c": c, "p_value": p}


def benjamini_hochberg(pvals, alpha=0.05):
    """Step-up BH. Returns q-values (adjusted p) and reject flags in input order."""
    p = np.asarray(pvals, float)
    m = len(p)
    order = np.argsort(p)
    ranked = p[order] * m / np.arange(1, m + 1)
    q_sorted = np.minimum.accumulate(ranked[::-1])[::-1]
    q = np.empty(m)
    q[order] = np.minimum(q_sorted, 1.0)
    return q.tolist(), (q <= alpha).tolist()


def paired_bootstrap_scores(y, score_a, score_b, stat, B=10_000, seed=42):
    """Paired bootstrap for a score-based metric (e.g. PR-AUC): Delta = stat(A) - stat(B)
    on the same resampled rows. p-value by the shift method, as in paired_bootstrap."""
    y, score_a, score_b = map(np.asarray, (y, score_a, score_b))
    n = len(y)
    d_hat = stat(y, score_a) - stat(y, score_b)
    rng = np.random.default_rng(seed)
    d = np.empty(B)
    for b in range(B):
        i = rng.integers(0, n, n)
        d[b] = stat(y[i], score_a[i]) - stat(y[i], score_b[i])
    lo, hi = np.percentile(d, [2.5, 97.5])
    p = float(np.mean(np.abs(d - d_hat) >= abs(d_hat) - 1e-12))
    return {"delta": float(d_hat), "ci95": [float(lo), float(hi)], "p_value": p, "B": B}
