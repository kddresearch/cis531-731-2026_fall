"""evaluate(model, X, y): the one scoring function every result goes through.

deal contracts (checked on every call):
  pre    X and y have the same, non-zero length
  pre    silver data can never be marked grading-eligible
  post   every bounded metric lies in [0, 1]
  post   every probability row sums to 1 within 1e-6
  ensure confusion-matrix entries sum to n
  ensure the returned grading flag equals the one passed in
compute_graded_metric() only accepts grading-eligible (gold) results.
"""
import deal
import numpy as np

from . import metrics as M

BOUNDED = ("accuracy", "micro_f1", "macro_f1", "weighted_f1", "ece_10", "ece_15",
           "pr_auc", "roc_auc")


def _bounded_ok(r):
    return all(0.0 <= r[k] <= 1.0 for k in BOUNDED)


def _proba_ok(r):
    p = np.asarray(r["proba"])
    return bool(np.all(p >= 0) and np.allclose(p.sum(1), 1.0, atol=1e-6))


@deal.pre(lambda model, X, y, **kw: len(X) == len(y) > 0, message="X and y must be non-empty and the same length")
@deal.pre(lambda model, X, y, source="gold", grading_eligible=True, **kw:
          not (source == "silver" and grading_eligible),
          message="silver data is advisory only (grading_eligible must be False)")
@deal.post(_bounded_ok, message="a bounded metric left [0, 1]")
@deal.post(_proba_ok, message="probability rows must sum to 1 within 1e-6")
@deal.ensure(lambda model, X, y, result, **kw: int(np.sum(result["confusion"])) == len(y),
             message="confusion matrix must sum to n")
@deal.ensure(lambda model, X, y, result, source="gold", grading_eligible=True, **kw:
             result["grading_eligible"] == grading_eligible)
def evaluate(model, X, y, *, source="gold", grading_eligible=True, n_labels=2, threshold=None):
    """threshold=None uses the model's own predict(); a number applies p(fraud) >= threshold."""
    y = np.asarray(y).astype(int)
    proba = np.asarray(model.predict_proba(X), float)
    pred = (np.asarray(model.predict(X)).astype(int) if threshold is None
            else (proba[:, 1] >= threshold).astype(int))
    cm = M.confusion_matrix(y, pred, n_labels)
    return {
        "n": int(len(y)), "source": source, "grading_eligible": bool(grading_eligible),
        "confusion": cm.tolist(),
        "accuracy": M.accuracy(cm), "micro_f1": M.micro_f1(cm),
        "macro_f1": M.macro_f1(cm), "weighted_f1": M.weighted_f1(cm),
        "per_class": M.per_class_table(cm),
        "ece_10": M.ece(proba[:, 1], y, 10), "ece_15": M.ece(proba[:, 1], y, 15),
        "pr_auc": M.pr_auc(y, proba[:, 1]), "roc_auc": M.roc_auc(y, proba[:, 1]),
        "threshold": threshold,
        "pred": pred.tolist(), "proba": proba.tolist(),
    }


@deal.pre(lambda result: result["grading_eligible"] is True and result["source"] == "gold",
          message="only adjudicated gold results can be graded")
def compute_graded_metric(result):
    return result["macro_f1"]


@deal.pre(lambda result: result["grading_eligible"] is False,
          message="advisory metrics are for non-graded (silver) results")
def compute_advisory_metric(result):
    return result["macro_f1"]
