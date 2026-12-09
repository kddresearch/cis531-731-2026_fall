# MP 10 Pre-registration (written before any test outcome was computed)

Genesis Joseph, CIS 731. Base: team MP 9 (IEEE-CIS fraud, with Tatenda).

## Graded set
`data/gold_adjudicated.jsonl`: 50 validation transactions, 25 fraud / 25 legitimate
(seed 42), labels = the dataset's `isFraud`. Only this set is graded.

## Systems
- **P**  MP 7 fixed-demonstration baseline: nearest class prototype over 50 fixed exemplars.
- **R3, R5, R10**  MP 9 top-k retrieval: FAISS `IndexFlatIP` majority vote, k = 3, 5, 10.
- **L**  logistic regression (linear reference).

## Primary hypothesis
- H0: macro-F1(R5) = macro-F1(P) on the gold population.
- H1: macro-F1(R5) ≠ macro-F1(P) (two-sided).

## Test
Paired bootstrap over the 50 gold items, B = 10,000, seed 42; Δ = macro-F1(A) − macro-F1(B),
percentile 95% CI, shift-method p-value. Exact McNemar on accuracy reported alongside
(discordant counts are expected to be < 25).

## Family (m = 6), Benjamini–Hochberg at α = 0.05
| ID | Comparison (A vs B) |
|---|---|
| C1 | R3 vs P |
| C2 | R5 vs P (primary) |
| C3 | R10 vs P |
| C4 | L vs P |
| C5 | L vs R5 |
| C6 | R10 vs R3 (retrieval-depth effect) |

## Other fixed choices
- Permutation importance: 30 repeats, scoring = macro-F1, on gold, for R5 and L.
- Calibration: temperature scaling and isotonic regression fitted on 1,000 calibration rows,
  ECE with 10 and 15 equal-width bins.
- Power curve: silver subsamples n ∈ {25, 50, 100, 250, 500, 1000} (advisory only).
- Cohorts: `card6` (credit vs debit) and transaction time (early vs late half).

---

## Amendment 1 (2026-12-04, written before any XGBoost result was computed)

**Why:** align MP 10 with my individual term-project role (Model and Interpret):
class-weighted logistic regression vs. XGBoost on a time-held-out period, judged
mainly by PR-AUC (term-project proposal).

**Changes**
- **L** becomes *class-weighted* logistic regression (`class_weight="balanced"`), trained on
  50,000 time-ordered TRAIN rows at the natural fraud rate. This replaces the earlier
  balanced-sample L, so C4 and C5 are re-run with the new L (the earlier L results are
  not reported as final).
- **X** is added: XGBoost, `scale_pos_weight` = legit/fraud ratio, same 50,000 rows,
  fixed settings (300 trees, depth 4, learning rate 0.05, subsample 0.8), no tuning on test.
- **Decision threshold** for the time-held-out evaluation is chosen on 20,000 VALIDATION
  rows only (the one that maximizes F1), then applied unchanged to the TEST period.
  Gold (balanced 25/25) uses threshold 0.5.
- **Time-held-out test:** 20,000 rows of the TEST split (natural fraud rate), advisory
  (`source="test_period"`, `grading_eligible=False`); graded results stay on gold.

**Added comparisons (family grows from m = 6 to m = 8, BH over all 8)**
| ID | Comparison | Metric |
|---|---|---|
| C7 | X vs L (project primary) | macro-F1 on gold, paired bootstrap B = 10,000 |
| C8 | X vs L | PR-AUC on the TEST period, paired bootstrap B = 10,000 |

Project hypothesis: H0: PR-AUC(X) = PR-AUC(L) on the test period; H1: they differ.
Permutation importance (30 repeats), local explanations, calibration, the power curve
and the cohorts are also run for X and L.
