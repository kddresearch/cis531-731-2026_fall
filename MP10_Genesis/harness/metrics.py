"""Metrics written out by hand (no sklearn), so the formulas in the report
are the formulas that run. Labels are integers 0..L-1."""
import numpy as np


def confusion_matrix(y_true, y_pred, n_labels):
    """cm[i, j] = number of items with true label i predicted as j."""
    cm = np.zeros((n_labels, n_labels), dtype=int)
    for t, p in zip(y_true, y_pred):
        cm[int(t), int(p)] += 1
    return cm


def _per_class(cm):
    tp = np.diag(cm).astype(float)
    fp = cm.sum(axis=0) - tp           # predicted as c, but not c
    fn = cm.sum(axis=1) - tp           # truly c, but missed
    with np.errstate(divide="ignore", invalid="ignore"):
        prec = np.where(tp + fp > 0, tp / (tp + fp), 0.0)
        rec = np.where(tp + fn > 0, tp / (tp + fn), 0.0)
        f1 = np.where(prec + rec > 0, 2 * prec * rec / (prec + rec), 0.0)
    return tp, fp, fn, prec, rec, f1


def accuracy(cm):
    return float(np.trace(cm) / cm.sum())


def macro_f1(cm):
    """Plain average of the per-class F1 scores (every class counts the same)."""
    return float(_per_class(cm)[5].mean())


def weighted_f1(cm):
    """Per-class F1 weighted by how many true items each class has."""
    support = cm.sum(axis=1)
    return float((_per_class(cm)[5] * support).sum() / support.sum())


def micro_f1(cm):
    """Pool TP/FP/FN over classes first. For single-label tasks this equals accuracy."""
    tp, fp, fn, *_ = _per_class(cm)
    p = tp.sum() / (tp.sum() + fp.sum())
    r = tp.sum() / (tp.sum() + fn.sum())
    return float(2 * p * r / (p + r)) if p + r > 0 else 0.0


def per_class_table(cm):
    tp, fp, fn, prec, rec, f1 = _per_class(cm)
    return [{"label": i, "precision": float(prec[i]), "recall": float(rec[i]),
             "f1": float(f1[i]), "support": int(cm[i].sum())} for i in range(len(cm))]


# ---------------- retrieval (relevance = retrieved item has the query's label) -----
def precision_at_k(rel, k):
    """rel: 0/1 list in ranked order."""
    return float(np.sum(rel[:k]) / k)


def recall_at_k(rel, k, n_relevant):
    return float(np.sum(rel[:k]) / n_relevant) if n_relevant > 0 else 0.0


def reciprocal_rank(rel):
    hits = np.flatnonzero(np.asarray(rel) > 0)
    return float(1.0 / (hits[0] + 1)) if len(hits) else 0.0


def ndcg_at_k(rel, k, n_relevant=None):
    """Binary nDCG: DCG = sum rel_i / log2(i+1); ideal = all relevant on top."""
    rel = np.asarray(rel[:k], dtype=float)
    disc = 1.0 / np.log2(np.arange(2, len(rel) + 2))
    dcg = float((rel * disc).sum())
    n_ideal = k if n_relevant is None else min(k, n_relevant)
    idcg = float(disc[:n_ideal].sum()) if n_ideal > 0 else 0.0
    return dcg / idcg if idcg > 0 else 0.0


# ---------------- ranking quality from scores (the proposal's main metrics) --------
def pr_auc(y_true, score):
    """Average precision = area under the precision-recall curve, step-wise:
    AP = sum_n (R_n - R_{n-1}) * P_n over distinct score thresholds (as sklearn)."""
    y = np.asarray(y_true, float)
    s = np.asarray(score, float)
    if y.sum() == 0:
        return 0.0
    order = np.argsort(-s, kind="mergesort")
    y, s = y[order], s[order]
    last = np.r_[np.flatnonzero(np.diff(s)), len(s) - 1]   # last row of each distinct score
    tp = np.cumsum(y)[last]
    fp = (last + 1) - tp
    prec = tp / (tp + fp)
    rec = tp / y.sum()
    return float(np.sum(np.diff(np.r_[0.0, rec]) * prec))


def roc_auc(y_true, score):
    """P(random fraud scores above random legit), ties count half (Mann-Whitney)."""
    from scipy.stats import rankdata
    y = np.asarray(y_true).astype(bool)
    n1, n0 = y.sum(), (~y).sum()
    if n1 == 0 or n0 == 0:
        return 0.5
    r = rankdata(score)
    return float((r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def best_f1_threshold(y_true, score):
    """Threshold that maximizes F1 for the fraud class (chosen on validation only)."""
    y = np.asarray(y_true).astype(bool)
    best = (0.0, 0.5)
    for t in np.unique(np.round(score, 4)):
        p = score >= t
        tp = (p & y).sum()
        f1 = 2 * tp / (p.sum() + y.sum()) if (p.sum() + y.sum()) else 0.0
        if f1 > best[0]:
            best = (float(f1), float(t))
    return best[1]


# ---------------- calibration -------------------------------------------------------
def ece(prob_pos, y_true, n_bins=10):
    """Expected Calibration Error for the positive class, equal-width bins.
    ECE = sum_b (n_b / n) * |mean confidence_b - fraction positive_b|."""
    prob_pos = np.asarray(prob_pos, float)
    y_true = np.asarray(y_true, float)
    edges = np.linspace(0, 1, n_bins + 1)
    idx = np.clip(np.digitize(prob_pos, edges[1:-1], right=True), 0, n_bins - 1)
    total = 0.0
    for b in range(n_bins):
        m = idx == b
        if m.any():
            total += m.mean() * abs(prob_pos[m].mean() - y_true[m].mean())
    return float(total)


def reliability_bins(prob_pos, y_true, n_bins=10):
    prob_pos = np.asarray(prob_pos, float)
    y_true = np.asarray(y_true, float)
    edges = np.linspace(0, 1, n_bins + 1)
    idx = np.clip(np.digitize(prob_pos, edges[1:-1], right=True), 0, n_bins - 1)
    out = []
    for b in range(n_bins):
        m = idx == b
        out.append({"bin": b, "count": int(m.sum()),
                    "confidence": float(prob_pos[m].mean()) if m.any() else None,
                    "observed": float(y_true[m].mean()) if m.any() else None})
    return out
