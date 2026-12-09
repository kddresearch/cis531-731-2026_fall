"""Runs every MP 10 analysis and writes results.json + figures/.
Called by notebooks/mp10_interpretability.ipynb. CPU only, seed 42."""
import json
import platform
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.inspection import permutation_importance
from sklearn.metrics import f1_score

from harness import data, models, scoring
from harness import metrics as M
from harness import stats as S
from harness.calibration import IsotonicCalibrator, TemperatureScaler

ROOT = Path(__file__).resolve().parent
FIG = ROOT / "figures"
SEED = 42
KS = (3, 5, 10)


def _jsonl(path, rows):
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))


def save_sets(sets):
    (ROOT / "data").mkdir(exist_ok=True)
    _jsonl(ROOT / "data" / "gold_adjudicated.jsonl", [
        {"item_id": f"g{i:02d}", "TransactionID": int(r.TransactionID),
         "TransactionDT": int(r.TransactionDT), "label": int(r.isFraud),
         "label_source": "dataset isFraud", "source": "gold", "grading_eligible": True}
        for i, r in enumerate(sets["gold"].itertuples())])
    _jsonl(ROOT / "data" / "silver_pool.jsonl", [
        {"item_id": f"s{i:04d}", "TransactionID": int(r.TransactionID),
         "silver_label": int(r.silver_label), "source": "silver", "grading_eligible": False}
        for i, r in enumerate(sets["silver"].itertuples())])


# ------------------------------------------------------------------ Part 1 checks
def verify_formulas(cm, y, pred):
    """Hand formulas vs sklearn on our own confusion matrix."""
    hand = {"micro_f1": M.micro_f1(cm), "macro_f1": M.macro_f1(cm), "weighted_f1": M.weighted_f1(cm)}
    skl = {k: float(f1_score(y, pred, average=k.split("_")[0])) for k in hand}
    return {"confusion": cm.tolist(), "hand": hand, "sklearn": skl,
            "per_class": M.per_class_table(cm),
            "match": all(abs(hand[k] - skl[k]) < 1e-12 for k in hand)}


def imbalance_counterexample():
    """100 items: 95 legit, 5 fraud. A always says legit; B catches fraud but
    raises false alarms. Accuracy prefers A, macro-F1 prefers B."""
    y = np.array([0] * 95 + [1] * 5)
    a = np.zeros(100, int)
    b = np.array([0] * 80 + [1] * 15 + [1] * 4 + [0] * 1)
    out = {}
    for name, p in (("A_always_legit", a), ("B_fraud_catcher", b)):
        cm = M.confusion_matrix(y, p, 2)
        out[name] = {"confusion": cm.tolist(), "accuracy": M.accuracy(cm), "micro_f1": M.micro_f1(cm),
                     "macro_f1": M.macro_f1(cm), "weighted_f1": M.weighted_f1(cm)}
    return out


def retrieval_block(knn, Xq, yq, n_relevant, B=2000):
    _, idx = knn.search(Xq, max(KS))
    rel = (knn.y_pool_[idx] == yq[:, None]).astype(int)
    per_q = {f"P@{k}": [M.precision_at_k(r, k) for r in rel] for k in KS}
    per_q |= {f"R@{k}": [M.recall_at_k(r, k, n_relevant) for r in rel] for k in KS}
    per_q |= {f"nDCG@{k}": [M.ndcg_at_k(r, k, n_relevant) for r in rel] for k in KS}
    per_q["MRR"] = [M.reciprocal_rank(r) for r in rel]
    out = {}
    for name, v in per_q.items():
        v = np.asarray(v)
        out[name] = {"mean": float(v.mean()),
                     "ci95": list(S.bootstrap_ci(lambda i: v[i].mean(), len(v), B=B, seed=SEED))}
    out["example_query_g00"] = {"relevance_top10": rel[0].tolist(),
                                "P@5": per_q["P@5"][0], "R@5": per_q["R@5"][0],
                                "MRR": per_q["MRR"][0], "nDCG@5": per_q["nDCG@5"][0]}
    return out


# ------------------------------------------------------------------ main
def run_all():
    t0 = time.time()
    FIG.mkdir(exist_ok=True)
    sets = data.build_sets()
    save_sets(sets)
    f = sets["featurizer"]
    keys = ("proto", "pool", "lr_train", "gold", "calib", "silver", "model_train", "val_thresh", "test_period")
    X = {k: f.transform(sets[k]) for k in keys}
    y = {k: sets[k].isFraud.to_numpy() for k in keys if k != "silver"}

    sysm = {"P": models.PrototypeClassifier().fit(X["proto"], y["proto"]),
            "L": models.LinearModel().fit(X["model_train"], y["model_train"]),
            "X": models.XGBModel().fit(X["model_train"], y["model_train"])}
    for k in KS:
        sysm[f"R{k}"] = models.KNNRetrievalClassifier(k).fit(X["pool"], y["pool"])

    # graded evaluation on gold
    graded = {}
    for name, m in sysm.items():
        r = scoring.evaluate(m, X["gold"], y["gold"])
        r["graded_macro_f1"] = scoring.compute_graded_metric(r)
        r["macro_f1_ci95"] = list(S.bootstrap_ci(
            lambda i, p=np.array(r["pred"]): S.macro_f1_from_preds(y["gold"][i], p[i]), 50, seed=SEED))
        graded[name] = r
    pred = {k: np.array(v["pred"]) for k, v in graded.items()}

    part1 = {"formula_check_X": verify_formulas(np.array(graded["X"]["confusion"]), y["gold"], pred["X"]),
             "formula_check_R5": verify_formulas(np.array(graded["R5"]["confusion"]), y["gold"], pred["R5"]),
             "formula_check_P": verify_formulas(np.array(graded["P"]["confusion"]), y["gold"], pred["P"]),
             "retrieval_R_on_gold": retrieval_block(sysm["R5"], X["gold"], y["gold"], n_relevant=250),
             "imbalance_counterexample": imbalance_counterexample()}

    # paired comparisons + BH
    family = [("C1", "R3", "P"), ("C2", "R5", "P"), ("C3", "R10", "P"),
              ("C4", "L", "P"), ("C5", "L", "R5"), ("C6", "R10", "R3"), ("C7", "X", "L")]
    comps = []
    for cid, a, b in family:
        pb = S.paired_bootstrap(y["gold"], pred[a], pred[b], B=10_000, seed=SEED)
        comps.append({"id": cid, "A": a, "B": b, "metric": "macro-F1 on gold", **pb,
                      "mcnemar": S.mcnemar_exact(y["gold"], pred[a], pred[b])})

    # ---------------- project: time-held-out test period (Amendment 1) ----------------
    score = {k: sysm[k].predict_proba(X["test_period"])[:, 1] for k in ("L", "X")}
    project = {"train_rows": len(y["model_train"]),
               "train_fraud_rate": float(y["model_train"].mean()),
               "test_rows": len(y["test_period"]), "test_fraud_rate": float(y["test_period"].mean()),
               "systems": {}}
    for k in ("L", "X"):
        t = M.best_f1_threshold(y["val_thresh"], sysm[k].predict_proba(X["val_thresh"])[:, 1])
        r = scoring.evaluate(sysm[k], X["test_period"], y["test_period"], source="test_period",
                             grading_eligible=False, threshold=t)
        sc = score[k]
        project["systems"][k] = {
            "threshold_from_validation": t,
            "pr_auc": r["pr_auc"], "roc_auc": r["roc_auc"],
            "pr_auc_ci95": list(S.bootstrap_ci(lambda i: M.pr_auc(y["test_period"][i], sc[i]),
                                               len(sc), B=1000, seed=SEED)),
            "roc_auc_ci95": list(S.bootstrap_ci(lambda i: M.roc_auc(y["test_period"][i], sc[i]),
                                                len(sc), B=1000, seed=SEED)),
            "at_threshold": {"confusion": r["confusion"], "macro_f1": r["macro_f1"],
                             "fraud_precision": r["per_class"][1]["precision"],
                             "fraud_recall": r["per_class"][1]["recall"],
                             "fraud_f1": r["per_class"][1]["f1"], "accuracy": r["accuracy"]}}
    c8 = S.paired_bootstrap_scores(y["test_period"], score["X"], score["L"], M.pr_auc, B=10_000, seed=SEED)
    comps.append({"id": "C8", "A": "X", "B": "L", "metric": "PR-AUC on test period", **c8, "mcnemar": None})
    q, rej = S.benjamini_hochberg([c["p_value"] for c in comps])
    for c, qi, ri in zip(comps, q, rej):
        c["q_value"], c["reject_H0_at_0.05"] = qi, ri

    # global interpretability
    names = f.names
    perm = {}
    sub = np.random.default_rng(SEED).choice(len(y["test_period"]), 5000, replace=False)
    jobs = [(s_, "gold", X["gold"], y["gold"], "f1_macro") for s_ in ("X", "L", "R5")]
    jobs += [(s_, "test_period_5000", X["test_period"][sub], y["test_period"][sub], "average_precision")
             for s_ in ("X", "L")]
    for sname, where, Xi, yi, scr in jobs:
        pi = permutation_importance(sysm[sname], Xi, yi, scoring=scr, n_repeats=30, random_state=SEED)
        rows = [{"feature": n, "mean_drop": float(pi.importances_mean[j]),
                 "ci95": [float(np.percentile(pi.importances[j], 2.5)),
                          float(np.percentile(pi.importances[j], 97.5))]}
                for j, n in enumerate(names)]
        perm[f"{sname}@{where}"] = {"scoring": scr, "features": sorted(rows, key=lambda r: -r["mean_drop"])}
    coefs = sorted(({"feature": n, "coef": float(c)} for n, c in zip(names, sysm["L"].lr_.coef_[0])),
                   key=lambda r: -abs(r["coef"]))

    # local explanations: every gold item R5 gets wrong
    knn = sysm["R5"]
    sims, idx = knn.search(X["gold"], 5)
    Xpool_u = knn.X_pool_
    Xg_u = X["gold"] / np.linalg.norm(X["gold"], axis=1, keepdims=True)
    local = []
    err = np.flatnonzero((pred["X"] != y["gold"]) | (pred["R5"] != y["gold"]))
    for i in err:
        nb_lab = knn.y_pool_[idx[i]]
        wrong = nb_lab != y["gold"][i]
        contrib = Xg_u[i] * Xpool_u[idx[i]]                    # per-feature share of each cosine
        push = contrib[wrong].sum(0) - contrib[~wrong].sum(0)  # toward the wrong class
        top = np.argsort(-push)[:3]
        lc = sysm["L"].contributions(X["gold"][i])
        xc = sysm["X"].contributions(X["gold"][i])
        sign = 1 if y["gold"][i] == 0 else -1                  # terms that pushed toward the wrong answer
        ltop = np.argsort(-(sign * lc))[:3]
        xtop = np.argsort(-(sign * xc))[:3]
        local.append({
            "item_id": f"g{i:02d}", "TransactionID": int(sets["gold"].TransactionID[i]),
            "true": int(y["gold"][i]), "pred_X": int(pred["X"][i]), "pred_R5": int(pred["R5"][i]),
            "pred_L": int(pred["L"][i]),
            "wrong_by": [s_ for s_ in ("X", "R5", "L") if pred[s_][i] != y["gold"][i]],
            "p_fraud_X": float(sysm["X"].predict_proba(X["gold"][i:i + 1])[0, 1]),
            "neighbors": [{"pool_TransactionID": int(sets["pool"].TransactionID[j]),
                           "similarity": float(s), "label": int(l)}
                          for j, s, l in zip(idx[i], sims[i], nb_lab)],
            "wrong_label_neighbors": int(wrong.sum()),
            "retrieval_attribution_top3": [{"feature": names[j], "push": float(push[j])} for j in top],
            "xgb_contributions_toward_error_top3": [{"feature": names[j], "contrib": float(xc[j])} for j in xtop],
            "linear_terms_toward_error_top3": [{"feature": names[j], "term": float(lc[j])} for j in ltop]})

    # calibration
    rng = np.random.default_rng(SEED)
    perm_c = rng.permutation(len(y["calib"]))
    fit_i, chk_i = perm_c[:1000], perm_c[1000:]
    calib = {}
    fig, axes = plt.subplots(1, 4, figsize=(15, 3.8))
    for ax, sname in zip(axes, ("P", "R5", "L", "X")):
        m = sysm[sname]
        pc = m.predict_proba(X["calib"])[:, 1]
        pg = m.predict_proba(X["gold"])[:, 1]
        natural = sname in ("L", "X")
        if natural:   # project models: fit on validation, check on the test period (natural fraud rate)
            pv, yv = m.predict_proba(X["val_thresh"])[:, 1], y["val_thresh"]
            pt, yt = m.predict_proba(X["test_period"])[:, 1], y["test_period"]
        cal = {"raw": (lambda p: p)}
        fp_, fy_ = (pv, yv) if natural else (pc[fit_i], y["calib"][fit_i])
        ts = TemperatureScaler().fit(fp_, fy_)
        iso = IsotonicCalibrator().fit(fp_, fy_)
        cal["temperature"], cal["isotonic"] = ts.transform, iso.transform
        res = {"temperature_T": ts.T_, "fitted_on": "validation, natural rate" if natural
               else "balanced calibration half"}
        splits = [("gold_graded", pg, y["gold"])]
        splits += ([("test_period_advisory", pt, yt)] if natural
                   else [("calib_holdout_advisory", pc[chk_i], y["calib"][chk_i])])
        plot_split = splits[1]
        for cname, fn in cal.items():
            res[cname] = {split: {f"ece_{nb}": M.ece(fn(p), yy, nb) for nb in (10, 15)}
                          for split, p, yy in splits}
            rb = M.reliability_bins(fn(plot_split[1]), plot_split[2], 10)
            xs = [b["confidence"] for b in rb if b["count"]]
            ys = [b["observed"] for b in rb if b["count"]]
            ax.plot(xs, ys, marker="o", label=f"{cname} (ECE10={res[cname][plot_split[0]]['ece_10']:.3f})")
        ax.plot([0, 1], [0, 1], "k--", lw=0.8)
        ax.set_title({"P": "Prototype (MP7), balanced", "R5": "Top-5 retrieval (MP9), balanced",
                      "L": "Weighted LR, test period", "X": "XGBoost, test period"}[sname], fontsize=10)
        ax.set_xlabel("predicted fraud probability")
        ax.set_ylabel("observed fraud rate")
        ax.legend(fontsize=7)
        calib[sname] = res
    fig.tight_layout()
    fig.savefig(FIG / "reliability.png", dpi=150)
    plt.close(fig)

    # power: CI width vs n on the silver pool (advisory only)
    ys = sets["silver"].silver_label.to_numpy()
    adv, curves = {}, {}
    fig, ax = plt.subplots(figsize=(5, 3.4))
    for sname in ("X", "R5"):
        adv[sname] = scoring.evaluate(sysm[sname], X["silver"], ys, source="silver", grading_eligible=False)
        ps = np.array(adv[sname]["pred"])
        curve = []
        for n in (25, 50, 100, 250, 500, 1000):
            widths = []
            for _ in range(1 if n == 1000 else 20):
                sub_i = rng.choice(len(ys), n, replace=False)
                bidx = rng.integers(0, n, (1000, n))
                vals = S.binary_macro_f1_rows(ys[sub_i], ps[sub_i], bidx)
                lo, hi = np.percentile(vals, [2.5, 97.5])
                widths.append(hi - lo)
            curve.append({"n": n, "mean_ci95_width": float(np.mean(widths)), "repeats": len(widths)})
        curves[sname] = curve
        ax.plot([c["n"] for c in curve], [c["mean_ci95_width"] for c in curve], marker="o",
                label={"X": "XGBoost", "R5": "top-5 retrieval"}[sname])
    ax.legend()
    ax.axvline(50, ls="--", c="gray", lw=0.8)
    ax.set_xscale("log")
    ax.set_xlabel("evaluation set size n (silver, advisory)")
    ax.set_ylabel("width of 95% CI for macro-F1")
    ax.set_title("CI width shrinks like 1/sqrt(n)")
    fig.tight_layout()
    fig.savefig(FIG / "ci_width_vs_n.png", dpi=150)
    plt.close(fig)

    # minimum detectable effect at n = 50 (paired, alpha .05, power .80)
    n = len(y["gold"])
    corr = {k: (pred[k] == y["gold"]).astype(float) for k in pred}
    d = corr["X"] - corr["L"]
    sd_d = float(d.std(ddof=1)) if d.std() > 0 else 0.0
    p_bar = float(corr["X"].mean())
    mde = {"n": n,
           "single_system_accuracy_ci_halfwidth": 1.96 * np.sqrt(p_bar * (1 - p_bar) / n),
           "paired_accuracy_mde_observed_discordance": 2.8 * sd_d / np.sqrt(n),
           "unpaired_accuracy_mde_p0.7": 2.8 * np.sqrt(2 * 0.7 * 0.3 / n),
           "pair": "X vs L",
           "gold_macro_f1_ci_width_X": graded["X"]["macro_f1_ci95"][1] - graded["X"]["macro_f1_ci95"][0]}

    # cohorts on gold
    g = sets["gold"]
    cohorts = {"card6": np.where(g.card6 == "credit", "credit", "debit/other"),
               "time": np.where(g.TransactionDT <= g.TransactionDT.median(), "early", "late")}
    strat = []
    for cname, lab in cohorts.items():
        for val in np.unique(lab):
            mask = lab == val
            yy = y["gold"][mask]
            for sname in ("X", "L"):
                pp = pred[sname][mask]
                acc = float((pp == yy).mean())
                strat.append({"cohort": cname, "value": str(val), "system": sname, "n": int(mask.sum()),
                              "n_fraud": int(yy.sum()), "accuracy": acc,
                              "accuracy_ci95": list(S.bootstrap_ci(
                                  lambda i, a=(pp == yy).astype(float): a[i].mean(), len(yy), seed=SEED)),
                              "macro_f1": S.macro_f1_from_preds(yy, pp)})

    # cohorts on the time-held-out test period (large n: the project view)
    tp = sets["test_period"]
    tcoh = {"card6": np.where(tp.card6 == "credit", "credit", "debit/other"),
            "time": np.where(tp.TransactionDT <= tp.TransactionDT.median(), "early", "late")}
    strat_test = []
    for cname, lab in tcoh.items():
        for val in np.unique(lab):
            mask = lab == val
            yy = y["test_period"][mask]
            for sname in ("X", "L"):
                sc = score[sname][mask]
                strat_test.append({"cohort": cname, "value": str(val), "system": sname,
                                   "n": int(mask.sum()), "fraud_rate": float(yy.mean()),
                                   "pr_auc": M.pr_auc(yy, sc),
                                   "pr_auc_ci95": list(S.bootstrap_ci(lambda i: M.pr_auc(yy[i], sc[i]),
                                                                      len(yy), B=500, seed=SEED))})

    # global importance figure
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.6))
    for ax, key, xl, ttl in ((axes[0], "X@test_period_5000", "drop in PR-AUC", "XGBoost, test period (n=5,000)"),
                             (axes[1], "L@test_period_5000", "drop in PR-AUC", "Weighted LR, test period (n=5,000)")):
        top = perm[key]["features"][:10][::-1]
        ax.barh([r["feature"] for r in top], [r["mean_drop"] for r in top],
                xerr=np.array([[r["mean_drop"] - r["ci95"][0], r["ci95"][1] - r["mean_drop"]] for r in top]).T,
                color="#4a78a8")
        ax.axvline(0, c="k", lw=0.8)
        ax.set_xlabel(xl + " when shuffled (30 repeats, 95% interval)")
        ax.set_title("Permutation importance: " + ttl, fontsize=10)
    fig.tight_layout()
    fig.savefig(FIG / "permutation_importance.png", dpi=150)
    plt.close(fig)

    def slim(r):
        return {k: v for k, v in r.items() if k != "proba"}

    results = {
        "focus": "individual role: Model and Interpret (weighted LR vs XGBoost, PR-AUC)",
        "base": "team MP 9 (IEEE-CIS fraud, Genesis Joseph & Tatenda); MP 10 solo",
        "seed": SEED,
        "sets": {"gold": 50, "gold_balance": "25 fraud / 25 legit", "proto_exemplars": 50,
                 "knn_pool": 500, "featurizer_fit": 10000, "model_train": 50000, "val_thresh": 20000,
                 "test_period": 20000, "calib": 2000, "silver": 1000,
                 "silver_coverage_of_candidates": sets["silver_coverage"],
                 "silver_agreement_with_true_label_advisory":
                     float((sets["silver"].silver_label == sets["silver"].isFraud).mean()),
                 "train_fraud_rate": sets["train_rate"], "features": names},
        "graded": {k: slim(v) for k, v in graded.items()},
        "part1": part1,
        "paired_comparisons": comps,
        "permutation_importance": perm,
        "linear_coefficients": coefs,
        "local_explanations": local,
        "calibration": calib,
        "project_time_held_out": project,
        "silver_advisory": {"macro_f1_vs_silver": {k: scoring.compute_advisory_metric(v) for k, v in adv.items()},
                            "grading_eligible": False, "ci_width_curves": curves},
        "min_detectable_effect": mde,
        "cohorts": strat,
        "cohorts_test_period": strat_test,
        "environment": {"python": sys.version.split()[0], "platform": platform.platform(),
                        "cpu_only": True, "runtime_seconds": round(time.time() - t0, 1)},
    }
    (ROOT / "results.json").write_text(json.dumps(results, indent=2, default=float))
    return results


if __name__ == "__main__":
    r = run_all()
    print(json.dumps({k: r["graded"][k]["macro_f1"] for k in r["graded"]}, indent=1))
