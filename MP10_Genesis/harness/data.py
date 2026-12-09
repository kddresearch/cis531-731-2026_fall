"""Loads the team's IEEE-CIS silver parquet splits, builds features, and makes
the MP 10 sets. Every sample uses seed 42, so the sets are the same on every run.

Sets (no row is in two sets):
  from the TRAIN split   proto_exemplars 50 (25/25), knn_pool 500 (250/250),
                         lr_train 10,000 (5,000/5,000; also fits the featurizer)
  model_train 50,000 most recent TRAIN rows (natural rate) for the project models
  val_thresh  20,000 VALIDATION rows (natural rate): threshold + calibrator fitting
  test_period 20,000 TEST rows (natural rate): time-held-out, advisory
  from the VALIDATION split
                         gold 50 (25/25)     graded, labels = dataset isFraud
                         calib 2,000 (1,000/1,000)  fit / check calibrators
                         silver 1,000        weak labels from 3 labeling functions,
                                             source="silver", grading_eligible=False
"""
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
HERE = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.environ.get("MP10_DATA_DIR", HERE / ".." / ".." / "fraud" / "ieee_fraud" / "silver"))
FEATURES = json.loads((DATA_DIR / "top_features_whitelist.json").read_text())
META = ["TransactionID", "TransactionDT", "isFraud"]


def load_split(name):
    return pd.read_parquet(DATA_DIR / f"ieee_{name}_split_merged.parquet",
                           columns=META + [c for c in FEATURES if c not in META])


def balanced(df, n_per_class, seed=SEED, exclude=()):
    df = df[~df.TransactionID.isin(set(exclude))]
    parts = [df[df.isFraud == c].sample(n_per_class, random_state=seed) for c in (0, 1)]
    return pd.concat(parts).sort_values("TransactionDT").reset_index(drop=True)


class Featurizer:
    """Numeric: fill train median, signed log1p, standardize.
    Text/categorical: frequency in the training sample (0 if unseen/missing), standardize."""

    def fit(self, df):
        self.num_ = [c for c in FEATURES if pd.api.types.is_numeric_dtype(df[c])]
        self.cat_ = [c for c in FEATURES if c not in self.num_]
        self.median_ = df[self.num_].median()
        self.freq_ = {c: df[c].value_counts(normalize=True) for c in self.cat_}
        raw = self._raw(df)
        self.mu_, self.sd_ = raw.mean(0), raw.std(0) + 1e-9
        return self

    def _raw(self, df):
        num = df[self.num_].fillna(self.median_).to_numpy(float)
        num = np.sign(num) * np.log1p(np.abs(num))
        cat = np.column_stack([df[c].map(self.freq_[c]).fillna(0).to_numpy(float)
                               for c in self.cat_])
        return np.hstack([num, cat])

    def transform(self, df):
        return ((self._raw(df) - self.mu_) / self.sd_).astype(np.float32)

    @property
    def names(self):
        return self.num_ + self.cat_


# ------------------------- weak supervision for the silver pool -------------------
def make_labeling_functions(train):
    base = train.isFraud.mean()
    em = train.groupby("P_emaildomain").isFraud.agg(["mean", "size"])
    em = em[em["size"] >= 100]
    cd = train.groupby("card1").isFraud.agg(["mean", "size"])
    cd = cd[cd["size"] >= 50]
    c1_hi = float(train.C1.quantile(0.95))

    def lf_email(r):
        if r.P_emaildomain not in em.index:
            return -1
        m = em.loc[r.P_emaildomain, "mean"]
        return 1 if m >= 2 * base else (0 if m <= 0.75 * base else -1)

    def lf_card(r):
        if r.card1 not in cd.index:
            return -1
        m = cd.loc[r.card1, "mean"]
        return 1 if m >= 2 * base else (0 if m <= 0.5 * base else -1)

    def lf_c1(r):
        return 1 if r.C1 >= c1_hi else (0 if r.C1 <= 1 else -1)

    return [lf_email, lf_card, lf_c1]


def silver_labels(df, lfs):
    """Majority vote of the non-abstaining LFs (-1 = abstain). Ties abstain."""
    votes = np.array([[lf(r) for lf in lfs] for r in df.itertuples()])
    out = []
    for v in votes:
        v = v[v >= 0]
        n1, n0 = (v == 1).sum(), (v == 0).sum()
        out.append(1 if n1 > n0 else (0 if n0 > n1 else -1))
    return np.array(out), votes


def build_sets():
    train, val = load_split("train"), load_split("validation")
    proto = balanced(train, 25)
    pool = balanced(train, 250, exclude=proto.TransactionID)
    lr_tr = balanced(train, 5000, exclude=pd.concat([proto, pool]).TransactionID)
    gold = balanced(val, 25)
    # natural-rate validation rows are drawn BEFORE the balanced sets, so they keep
    # the true fraud rate (the balanced sets would otherwise use up most validation frauds)
    val_thresh = (val[~val.TransactionID.isin(set(gold.TransactionID))]
                  .sample(20_000, random_state=SEED).sort_values("TransactionDT").reset_index(drop=True))
    calib = balanced(val, 1000, exclude=pd.concat([gold, val_thresh]).TransactionID)
    used = pd.concat([gold, val_thresh, calib]).TransactionID
    cand = balanced(val, 1200, exclude=used)          # balanced candidates, then weak-label
    lab, votes = silver_labels(cand, make_labeling_functions(train))
    cand = cand.assign(silver_label=lab)
    silver = cand[cand.silver_label >= 0].sample(1000, random_state=SEED).sort_values(
        "TransactionDT").reset_index(drop=True)
    feat = Featurizer().fit(lr_tr)
    # project sets (Amendment 1): natural fraud rate, time order kept
    taken = pd.concat([proto, pool]).TransactionID
    model_train = (train[~train.TransactionID.isin(set(taken))]
                   .sort_values("TransactionDT").tail(50_000).reset_index(drop=True))
    test = load_split("test")
    test_period = test.sample(20_000, random_state=SEED).sort_values("TransactionDT").reset_index(drop=True)
    return dict(train_rate=float(train.isFraud.mean()), proto=proto, pool=pool,
                lr_train=lr_tr, gold=gold, calib=calib, silver=silver,
                model_train=model_train, val_thresh=val_thresh, test_period=test_period,
                silver_coverage=float((lab >= 0).mean()), featurizer=feat)
