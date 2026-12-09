"""Unit tests for metrics, contracts, calibrators and statistics.
They use small synthetic arrays only, so they run without the parquet data."""
import sys
from pathlib import Path

import deal
import numpy as np
import pytest
from sklearn.metrics import average_precision_score, f1_score, roc_auc_score

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from harness import metrics as M                                    # noqa: E402
from harness import stats as S                                      # noqa: E402
from harness.calibration import IsotonicCalibrator, TemperatureScaler  # noqa: E402
from harness.models import KNNRetrievalClassifier, LinearModel, PrototypeClassifier, XGBModel  # noqa: E402
from harness.scoring import compute_advisory_metric, compute_graded_metric, evaluate  # noqa: E402

rng = np.random.default_rng(0)
Y3 = rng.integers(0, 3, 200)
P3 = np.where(rng.random(200) < 0.6, Y3, rng.integers(0, 3, 200))


# ---------------- classification metrics ----------------
@pytest.mark.parametrize("avg", ["micro", "macro", "weighted"])
def test_f1_matches_sklearn(avg):
    cm = M.confusion_matrix(Y3, P3, 3)
    ours = {"micro": M.micro_f1, "macro": M.macro_f1, "weighted": M.weighted_f1}[avg](cm)
    assert ours == pytest.approx(f1_score(Y3, P3, average=avg), abs=1e-12)


def test_micro_f1_equals_accuracy_single_label():
    cm = M.confusion_matrix(Y3, P3, 3)
    assert M.micro_f1(cm) == pytest.approx(M.accuracy(cm))


def test_confusion_sums_to_n():
    assert M.confusion_matrix(Y3, P3, 3).sum() == len(Y3)


def test_vectorized_macro_f1_matches_loop():
    y, p = rng.integers(0, 2, 60), rng.integers(0, 2, 60)
    idx = rng.integers(0, 60, (50, 60))
    fast = S.binary_macro_f1_rows(y, p, idx)
    slow = [S.macro_f1_from_preds(y[i], p[i]) for i in idx]
    assert np.allclose(fast, slow)


# ---------------- retrieval metrics ----------------
def test_retrieval_hand_example():
    rel = [0, 1, 1, 0, 1]
    assert M.precision_at_k(rel, 3) == pytest.approx(2 / 3)
    assert M.recall_at_k(rel, 5, n_relevant=6) == pytest.approx(3 / 6)
    assert M.reciprocal_rank(rel) == pytest.approx(0.5)
    dcg = 1 / np.log2(3) + 1 / np.log2(4)
    idcg = 1 + 1 / np.log2(3) + 1 / np.log2(4)
    assert M.ndcg_at_k(rel, 3) == pytest.approx(dcg / idcg)


def test_ndcg_perfect_and_empty():
    assert M.ndcg_at_k([1, 1, 1], 3) == pytest.approx(1.0)
    assert M.ndcg_at_k([0, 0, 0], 3) == 0.0
    assert M.reciprocal_rank([0, 0]) == 0.0


def test_pr_auc_and_roc_auc_match_sklearn_with_ties():
    y = rng.integers(0, 2, 400)
    s = np.round(rng.random(400) + 0.4 * y, 2)          # rounding creates tied scores
    assert M.pr_auc(y, s) == pytest.approx(average_precision_score(y, s), abs=1e-12)
    assert M.roc_auc(y, s) == pytest.approx(roc_auc_score(y, s), abs=1e-12)


def test_best_threshold_separates_clean_data():
    y = np.r_[np.zeros(50), np.ones(50)]
    s = np.r_[np.full(50, 0.2), np.full(50, 0.9)]
    assert 0.2 < M.best_f1_threshold(y, s) <= 0.9


# ---------------- calibration ----------------
def test_ece_zero_when_perfectly_calibrated():
    p = np.repeat([0.2, 0.8], 50)
    y = np.r_[np.r_[np.ones(10), np.zeros(40)], np.r_[np.ones(40), np.zeros(10)]]
    assert M.ece(p, y, 10) == pytest.approx(0.0)
    assert M.ece(p, y, 15) == pytest.approx(0.0)


def test_ece_bounded():
    p = rng.random(300)
    y = rng.integers(0, 2, 300)
    assert 0 <= M.ece(p, y, 10) <= 1


def test_temperature_softens_overconfident_scores():
    z = rng.normal(0, 1, 2000)
    y = (rng.random(2000) < 1 / (1 + np.exp(-z))).astype(int)
    over = 1 / (1 + np.exp(-3 * z))                 # 3x too confident
    ts = TemperatureScaler().fit(over, y)
    assert ts.T_ == pytest.approx(3.0, rel=0.2)
    assert M.ece(ts.transform(over), y, 10) < M.ece(over, y, 10)


def test_isotonic_is_monotone_and_bounded():
    p = rng.random(500)
    y = (rng.random(500) < p).astype(int)
    out = IsotonicCalibrator().fit(p, y).transform(np.sort(p))
    assert np.all(np.diff(out) >= -1e-12) and out.min() >= 0 and out.max() <= 1


# ---------------- statistics ----------------
def test_bh_known_example():
    q, rej = S.benjamini_hochberg([0.01, 0.04, 0.03, 0.005, 0.20, 0.50])
    # sorted p: .005 .01 .03 .04 .20 .50 -> p*m/rank: .03 .03 .06 .06 .24 .50 (already monotone)
    assert q == pytest.approx([0.03, 0.06, 0.06, 0.03, 0.24, 0.50])
    assert rej == [True, False, False, True, False, False]


def test_mcnemar_counts():
    y = np.array([1, 1, 1, 0, 0, 0])
    a = np.array([1, 1, 0, 0, 0, 1])
    b = np.array([0, 1, 1, 0, 1, 1])
    r = S.mcnemar_exact(y, a, b)
    # A right/B wrong at items 0 and 4; A wrong/B right at item 2
    assert (r["b"], r["c"]) == (2, 1) and r["p_value"] == pytest.approx(1.0)


def test_paired_bootstrap_identical_systems():
    y = rng.integers(0, 2, 40)
    r = S.paired_bootstrap(y, y, y, B=500)
    assert r["delta"] == 0 and r["ci95"] == [0.0, 0.0]


# ---------------- harness contracts ----------------
def _toy():
    X = rng.normal(size=(60, 4)).astype(np.float32)
    y = (X[:, 0] > 0).astype(int)
    return X, y


@pytest.mark.parametrize("model", [PrototypeClassifier(), KNNRetrievalClassifier(5), LinearModel(),
                                   XGBModel(n_estimators=20)])
def test_evaluate_outputs_satisfy_contracts(model):
    X, y = _toy()
    r = evaluate(model.fit(X, y), X, y)
    assert sum(map(sum, r["confusion"])) == len(y)
    assert np.allclose(np.sum(r["proba"], 1), 1, atol=1e-6)
    assert all(0 <= r[k] <= 1 for k in ("accuracy", "macro_f1", "micro_f1", "weighted_f1",
                                        "ece_10", "ece_15", "pr_auc", "roc_auc"))
    assert compute_graded_metric(r) == r["macro_f1"]


def test_length_mismatch_rejected():
    X, y = _toy()
    with pytest.raises(deal.PreContractError):
        evaluate(PrototypeClassifier().fit(X, y), X, y[:10])


def test_silver_cannot_be_graded():
    X, y = _toy()
    m = PrototypeClassifier().fit(X, y)
    with pytest.raises(deal.PreContractError):
        evaluate(m, X, y, source="silver")                  # grading_eligible defaults to True
    adv = evaluate(m, X, y, source="silver", grading_eligible=False)
    with pytest.raises(deal.PreContractError):
        compute_graded_metric(adv)
    assert compute_advisory_metric(adv) == adv["macro_f1"]


def test_bad_probabilities_rejected():
    class Broken(PrototypeClassifier):
        def predict_proba(self, X):
            return np.full((len(X), 2), 0.7)                 # rows sum to 1.4
    X, y = _toy()
    with pytest.raises(deal.PostContractError):
        evaluate(Broken().fit(X, y), X, y)


def test_threshold_and_advisory_test_period():
    X, y = _toy()
    m = LinearModel().fit(X, y)
    r = evaluate(m, X, y, source="test_period", grading_eligible=False, threshold=0.9)
    assert r["threshold"] == 0.9 and sum(map(sum, r["confusion"])) == len(y)
    with pytest.raises(deal.PreContractError):
        compute_graded_metric(r)


def test_paired_bootstrap_scores_sign():
    y = rng.integers(0, 2, 300)
    good = y + rng.normal(0, 0.3, 300)
    bad = rng.random(300)
    r = S.paired_bootstrap_scores(y, good, bad, M.pr_auc, B=300)
    assert r["delta"] > 0 and r["ci95"][0] > 0
