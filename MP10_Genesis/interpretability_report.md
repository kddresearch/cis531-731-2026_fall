# MP 10: Scoring Harness, Interpretability, Calibration and Power

**Genesis Joseph, CIS 731 (solo).** Repository: [YOUR_REPO_URL](YOUR_REPO_URL) · tag: [mp10-submission](YOUR_REPO_URL/tree/mp10-submission) · code in `frauddetection/MP10/`

**My role and focus.** In our IEEE-CIS fraud term project (with Tatenda), my part is **Model and Interpret**: class-weighted logistic regression (**L**) vs. **XGBoost (X)** on a time-held-out period, judged mainly by **PR-AUC**. This MP builds the harness for that comparison. It also scores the MP 7 vs. MP 9 systems from our team MP 9, as the MP 10 rubric requires:
- **P**, the MP 7 fixed-demonstration baseline: the nearest class prototype over 50 fixed exemplars;
- **R3 / R5 / R10**, the MP 9 top-k retrieval: a FAISS `IndexFlatIP` majority vote over 500 exemplars.

All systems use the same 25 features as our MP 9 whitelist and run on CPU only. MP 9 used Qwen and Jina embeddings, but those vector files are not in the repo, so P and R are rebuilt on standardized features.

**Data, all from our time-ordered splits:**
- **L and X** are trained on the 50,000 most recent TRAIN rows (4.5% fraud).
- **Thresholds and calibrators** are chosen on 20,000 VALIDATION rows (3.4% fraud).
- **The time-held-out evaluation** uses 20,000 TEST rows (3.6% fraud). It is advisory, with `grading_eligible=False`.
- **The graded set** is `data/gold_adjudicated.jsonl`: 50 validation transactions, 25 fraud and 25 legitimate. The labels are the dataset's `isFraud`, so nothing needed adjudicating, and AI assigned no labels.

## 1. Metric derivations

**F1 from a confusion matrix.** For each class c:
- precision P_c = TP/(TP+FP);
- recall R_c = TP/(TP+FN);
- F1_c = 2·P_c·R_c/(P_c+R_c).

**Macro-F1** is the plain average of the F1_c values. **Weighted-F1** weights each F1_c by its class's share of true items. **Micro-F1** adds up TP, FP and FN over all classes first; for one label per item it equals accuracy.

**Worked on XGBoost's gold confusion matrix** [[25, 0], [12, 13]] (rows = true legitimate/fraud):

| Class | Precision | Recall | F1 |
|---|---|---|---|
| Legitimate | 25/37 = 0.676 | 25/25 = 1.000 | 0.806 |
| Fraud | 13/13 = 1.000 | 13/25 = 0.520 | 0.684 |

- Macro-F1 = (0.806 + 0.684)/2 = **0.745**.
- Weighted-F1 = 0.745, the same, because gold is 25/25.
- Micro-F1 = 38/50 = **0.760**.

All three match `sklearn` exactly (`part1.formula_check_X`). On the unbalanced counterexample below they come apart: for system B, weighted 0.880 vs. macro 0.621.

**Retrieval** (relevant = the exemplar has the query's label; the pool has 250 of each class):
- P@k = (relevant in top k)/k
- Recall@k = (relevant in top k)/250
- MRR = the average of 1/(rank of the first relevant result)
- nDCG@k = DCG/IDCG, with DCG = Σ rel_i / log2(i+1)

Worked on gold query g00, whose top-5 relevance is [0, 1, 1, 1, 1]:
- P@5 = 0.80
- R@5 = 4/250 = 0.016
- RR = 1/2
- nDCG@5 = (0.631 + 0.5 + 0.431 + 0.387)/2.949 = **0.661**

Averaged over the 50 gold queries:

| k | P@k [95% CI] | Recall@k | nDCG@k |
|---|---|---|---|
| 3 | 0.673 [0.587, 0.747] | 0.008 | 0.665 |
| 5 | 0.644 [0.564, 0.716] | 0.013 | 0.648 |
| 10 | 0.626 [0.558, 0.690] | 0.025 | 0.633 |

MRR is 0.771 [0.684, 0.854].

**PR-AUC** (my project's main metric) is average precision: AP = Σ_n (R_n − R_{n−1})·P_n over the score thresholds. Our hand version matches `sklearn` exactly, ties included (tested).

**Imbalance rank reversal.** Take 100 transactions: 95 legitimate, 5 fraud.
- **A** always says "legitimate": confusion [[95, 0], [5, 0]], accuracy **0.95**, macro-F1 **0.487**.
- **B** catches 4 of the 5 frauds with 15 false alarms: confusion [[80, 15], [1, 4]], accuracy **0.84**, macro-F1 **0.621**.

Accuracy prefers A and macro-F1 prefers B. This is why my proposal ruled out accuracy for fraud.

## 2. Harness and contracts

`harness/scoring.py` defines `evaluate(model, X, y, source, grading_eligible, threshold)`. Every number in this report goes through it.

The `deal` contracts check, on every call, that:
- X and y have the same, non-zero length;
- silver data cannot be marked grading-eligible;
- all bounded metrics (accuracy, the three F1s, ECE-10, ECE-15, PR-AUC and ROC-AUC) lie in [0, 1];
- every probability row sums to 1 within 1e-6;
- the confusion matrix sums to n;
- the returned grading flag equals the one passed in.

`compute_graded_metric` accepts only gold. Silver and test-period results go only through `compute_advisory_metric`.

**Tests:** 26 pytest tests pass (`tests/`). They cover:
- the F1s, PR-AUC and ROC-AUC against `sklearn`;
- the retrieval metrics against hand values;
- ECE = 0 for perfect calibration;
- the temperature scaler recovering T ≈ 3;
- isotonic monotonicity;
- known BH and McNemar cases;
- every contract violation raising, including for XGBoost.

**Inference design** (`preregistration.md`, fixed before testing; Amendment 1 added L, X and C7–C8 *before* any XGBoost result existed):
- **Project hypothesis.** H0: PR-AUC(X) = PR-AUC(L) on the test period; H1: they differ.
- **Rubric hypothesis.** H0: macro-F1(R5) = macro-F1(P) on gold.
- **Why a paired bootstrap** (B = 10,000): both systems score the same rows, and neither macro-F1 nor PR-AUC has a simple variance formula. The bootstrap only assumes the rows are independent and represent the population.
- **Exact McNemar** (shown alongside, for the gold comparisons) uses only the discordant pairs b and c. It is exact because b + c < 25 here.
- **Why not Wilcoxon:** the signed-rank test needs continuous, symmetric per-item differences, and our per-item outcomes are 0/1.
- **The family of m = 8** is corrected with Benjamini–Hochberg at α = 0.05: sort the p-values, compare p_(i) with (i/8)·0.05, and reject up to the largest i that passes. q is the adjusted p.

## 3. Interpretability

**Global.** Permutation importance with 30 repeats (`figures/permutation_importance.png`):
- **On the test period** (5,000 rows, scoring = PR-AUC drop), XGBoost relies most on **C1** (0.201, 95% range [0.172, 0.225]), **R_emaildomain** (0.105 [0.086, 0.126]) and **C11** (0.093 [0.062, 0.121]).
- Weighted LR relies almost only on the counts **C14** (0.321 [0.314, 0.326]), **C1** (0.312 [0.300, 0.322]) and **C11** (0.154 [0.123, 0.178]).
- **Linear terms** match this. The largest LR coefficients are C14 (−2.86), C1 (+1.99) and C11 (+0.83): a high C1 or C11 count with a low C14 raises the fraud log-odds.
- **The difference:** XGBoost also uses the email domain and the time-delta D features. That non-linear signal is what LR cannot use.
- **On gold** (n = 50, scoring = macro-F1), the intervals are wide. Only C14 and D2 for L clearly exceed 0, and for R5 card5, card6 and id_33. Gold is too small for stable importances, which is why I add the test period.

<img src="figures/permutation_importance.png" width="78%">

**Local.** XGBoost misclassifies **12** gold items, all of them **missed frauds**, with p(fraud) between 0.14 and 0.48. For each of them, `results.json → local_explanations` gives three explanations:
- **Retrieval:** the 5 nearest training exemplars, with similarity and label.
- **TreeSHAP:** XGBoost's per-feature contributions toward the error.
- **Linear:** the LR terms toward the error.

The file covers 19 items in total, the union of X's and R5's errors.

What the 12 errors show:
- **They look legitimate.** 8 of the 12 have 3 or more of their 5 nearest exemplars labeled legitimate, at a top similarity of 0.72–0.96. For example, **g48** (p = 0.40) has a nearest neighbor at 0.96 that is legitimate, and XGBoost's push away from fraud comes from **C14, D2 and D10**.
- **The features that most often pull these frauds toward "legitimate"** are R_emaildomain (5 of 12), M5, TransactionAmt and card2 (4 each).
- **LR gets 4 of them right** (g25, g27, g31, g33). There the plain C-count signal was enough.
- **A threshold change won't fix these.** XGBoost scores these frauds low (0.14–0.48), below even 0.5, so they are missed because they look legitimate on our 25 features. For the final report, the fix is new features, not a new threshold.

## 4. Calibration and statistical comparison

The project models are calibrated on validation (natural rate) and checked on the test period. P and R5 use balanced calibration halves. See `figures/reliability.png`.

ECE before and after calibration (10 bins / 15 bins):

| System | Raw | Temperature (T) | Isotonic | Gold: raw → isotonic |
|---|---|---|---|---|
| **X** (test period) | 0.162 / 0.162 | 0.104 / 0.104 (0.58) | **0.004 / 0.004** | 0.180 → 0.363 |
| **L** (test period) | 0.251 / 0.251 | 0.210 / 0.210 (0.68) | **0.002 / 0.003** | 0.090 → 0.361 |
| P (balanced holdout) | 0.067 / 0.075 | 0.057 / 0.076 (0.81) | **0.033 / 0.033** | 0.150 → 0.055 |
| R5 (balanced holdout) | 0.049 / 0.049 | 0.058 / 0.058 (1.26) | 0.057 / 0.057 | 0.180 → 0.187 |

**What the calibration shows:**
<img src="figures/reliability.png" width="100%">

- **Class weighting makes both project models over-predict fraud.** A raw score of 0.9 is right far less often than 90% of the time.
- **Isotonic regression fixes this on the test period** (ECE 0.16–0.25 → 0.004). Temperature scaling only partly helps, because the bend is not a single scale.
- **On balanced gold, the isotonic map makes ECE worse** (0.36). It was fitted for a 3.4% fraud rate, and gold is 50%. A calibrator only holds for the fraud rate it was fitted on.

**Comparisons** (paired bootstrap B = 10,000, Δ = A − B):

| ID | A vs B, metric | Δ | 95% CI | p | q (BH) | McNemar b/c, p |
|---|---|---|---|---|---|---|
| **C8** | **X vs L, PR-AUC, test period** | **+0.021** | **[0.002, 0.040]** | **0.030** | 0.161 | n/a |
| **C7** | **X vs L, macro-F1, gold** | −0.013 | [−0.130, 0.097] | 0.812 | 0.812 | 4/4, 1.00 |
| C2 | R5 vs P (rubric primary) | +0.022 | [−0.119, 0.161] | 0.754 | 0.812 | 6/5, 1.00 |
| C1 | R3 vs P | +0.047 | [−0.097, 0.190] | 0.520 | 0.693 | 7/5, 0.77 |
| C3 | R10 vs P | −0.088 | [−0.220, 0.036] | 0.185 | 0.370 | 3/7, 0.34 |
| C4 | L vs P | +0.087 | [−0.022, 0.205] | 0.141 | 0.370 | 6/2, 0.29 |
| C5 | L vs R5 | +0.064 | [−0.062, 0.200] | 0.343 | 0.549 | 7/4, 0.55 |
| C6 | R10 vs R3 | −0.135 | [−0.267, −0.008] | 0.040 | 0.161 | 2/8, 0.11 |

**My project's comparison on the test period:**

| Measure | XGBoost | Weighted LR |
|---|---|---|
| PR-AUC (95% CI) | **0.428** [0.390, 0.468] | 0.407 [0.368, 0.444] |
| ROC-AUC (95% CI) | 0.867 [0.852, 0.881] | 0.844 [0.828, 0.860] |
| Threshold chosen on validation | 0.76 | 0.91 |
| Fraud recall at that threshold | 0.43 | 0.32 |
| Fraud precision at that threshold | 0.46 | 0.56 |
| Fraud F1 at that threshold | **0.447** | 0.409 |

**Gold macro-F1 for all systems** (95% CI where computed):
- X 0.745 [0.607, 0.870]
- L 0.758 [0.635, 0.860]
- P 0.672
- R3 0.718
- R5 0.694
- R10 0.583

**Conclusion.**
- **XGBoost beats weighted LR on PR-AUC by 0.021.** The CI excludes 0 on its own, but after BH correction across all 8 comparisons q = 0.16, so it is suggestive, not significant.
- **No comparison survives BH.**
- **On the 50-item gold set, the two models cannot be told apart** (C7).

## 5. Power, stability and cohorts

**Silver pool.** 1,000 validation rows labeled by three labeling functions, majority vote with abstain, reusing the weak-supervision idea from my BTS MP 9:
- email-domain fraud rate;
- card1 fraud rate;
- a high C1 count.

These rows are `source="silver"`, `grading_eligible=False`. The vote covered 76% of the candidate rows and agrees with the true label only 67.4% of the time, which is why the pool is used only for power analysis.

**CI width vs n** (macro-F1 95% CI width against the silver labels; `figures/ci_width_vs_n.png`):

| n | 25 | 50 | 100 | 250 | 500 | 1,000 |
|---|---|---|---|---|---|---|
| XGBoost | 0.376 | 0.283 | 0.196 | 0.119 | 0.087 | 0.058 |
| Top-5 retrieval | 0.377 | 0.278 | 0.196 | 0.124 | 0.088 | 0.065 |

The width falls roughly as 1/√n.

**What n ≤ 50 can and cannot support:**
- At n = 50, one system's accuracy is only known to about **±0.12**, and XGBoost's gold macro-F1 CI is **0.26 wide**.
- With the observed X-vs-L discordance, a paired test (α = 0.05, 80% power) can only detect an accuracy difference of about **δ ≈ 0.16**. An unpaired design would need δ ≈ 0.26.
- The real X-vs-L gap is around **0.02 in PR-AUC**. That is why the comparison has to run on the 20,000-row test period: there, the PR-AUC CI width is about 0.08.

**Cohorts on the test period** (PR-AUC with 95% CI; gold cohorts are in `results.json`):

| Cohort | n | Fraud rate | XGBoost | Weighted LR |
|---|---|---|---|---|
| card6 = credit | 4,796 | 6.6% | 0.535 [0.483, 0.592] | 0.513 [0.460, 0.567] |
| card6 = debit/other | 15,204 | 2.6% | 0.344 [0.298, 0.395] | 0.319 [0.279, 0.369] |
| Early half of test period | 10,000 | 3.3% | 0.435 [0.382, 0.493] | 0.412 [0.363, 0.469] |
| Late half of test period | 10,000 | 3.9% | 0.423 [0.370, 0.479] | 0.409 [0.356, 0.459] |

- **XGBoost is ahead by about 0.02 in every cohort**, and both models hold steady from the early to the late half, so there's no sign of strong drift inside the test period.
- **Debit fraud is much harder to rank** (PR-AUC around 0.33), partly because it is rarer. That is a target for the final report.

## 6. GenAI audit

I used ChatGPT under GenAI Kit v3.3 to:
- write the harness, tests, pipeline and notebook from our team MP 9 code and data;
- run the analyses;
- draft this report.

I chose the focus on my Model and Interpret role and checked the numbers against `results.json`. Gold labels are the dataset's `isFraud` values, so no labels were assigned by AI. The full log is in `GenAI.pdf`.

**Reproduce:** run `pip install -r requirements.txt`, then `pytest tests`, then `jupyter nbconvert --execute notebooks/mp10_interpretability.ipynb`. It takes about 35 s on CPU, with seed 42.
