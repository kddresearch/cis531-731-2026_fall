"""Recompute the MP 10 reliability-curve points (not stored in MP 10's results.json,
which keeps only ECE) and save them for the PS 11 dashboard.

Uses the MP 10 harness unchanged: same sets, same models, same calibrators, seed 42.
Run once from the PS11 folder:
    python tools/export_reliability.py --mp10 ../MP10
Writes data/reliability_bins.json. Needs the MP 10 environment (faiss, xgboost, parquet data).
"""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("--mp10", default="../MP10", help="folder that contains MP 10's harness/")
ap.add_argument("--out", default="data/reliability_bins.json")
args = ap.parse_args()
sys.path.insert(0, str(Path(args.mp10).resolve()))

from harness import data, models                      # noqa: E402  (MP 10 code)
from harness import metrics as M                       # noqa: E402
from harness.calibration import IsotonicCalibrator, TemperatureScaler  # noqa: E402

SEED = 42
sets = data.build_sets()
f = sets["featurizer"]
X = {k: f.transform(sets[k]) for k in ("proto", "pool", "model_train", "val_thresh", "test_period", "calib", "gold")}
y = {k: sets[k].isFraud.to_numpy() for k in X}

sysm = {"P": models.PrototypeClassifier().fit(X["proto"], y["proto"]),
        "R5": models.KNNRetrievalClassifier(5).fit(X["pool"], y["pool"]),
        "L": models.LinearModel().fit(X["model_train"], y["model_train"]),
        "X": models.XGBModel().fit(X["model_train"], y["model_train"])}

rng = np.random.default_rng(SEED)                      # same split of the calibration rows as MP 10
perm = rng.permutation(len(y["calib"]))
fit_i, chk_i = perm[:1000], perm[1000:]

out = {"source": "recomputed with the MP 10 harness (seed 42)",
       "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
       "systems": {}}
for s, m in sysm.items():
    if s in ("L", "X"):     # project models: fit on validation (natural rate), check on test period
        pf, yf = m.predict_proba(X["val_thresh"])[:, 1], y["val_thresh"]
        pe, ye = m.predict_proba(X["test_period"])[:, 1], y["test_period"]
        where = "test_period (n=20,000, natural fraud rate)"
    else:                   # MP 7/MP 9 systems: balanced calibration halves
        pc = m.predict_proba(X["calib"])[:, 1]
        pf, yf, pe, ye = pc[fit_i], y["calib"][fit_i], pc[chk_i], y["calib"][chk_i]
        where = "balanced calibration holdout (n=1,000)"
    ts = TemperatureScaler().fit(pf, yf)
    iso = IsotonicCalibrator().fit(pf, yf)
    entry = {"evaluated_on": where, "temperature_T": ts.T_, "methods": {}}
    for name, fn in (("raw", lambda p: p), ("temperature", ts.transform), ("isotonic", iso.transform)):
        q = fn(pe)
        entry["methods"][name] = {
            "ece_10": M.ece(q, ye, 10), "ece_15": M.ece(q, ye, 15),
            "bins_10": M.reliability_bins(q, ye, 10), "bins_15": M.reliability_bins(q, ye, 15)}
    out["systems"][s] = entry

Path(args.out).write_text(json.dumps(out, indent=1))
print("wrote", args.out, {s: round(v["methods"]["raw"]["ece_10"], 3) for s, v in out["systems"].items()})
