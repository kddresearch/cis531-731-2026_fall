# PS 11 Dashboard Storyboard

**Audience:** a fraud-risk manager at a card-not-present payment processor.
**Decision:** should XGBoost advance from research prototype to a supervised shadow-validation phase, or should the team keep the class-weighted logistic-regression baseline?
**So what:** choose on PR-AUC *with its uncertainty*, on whether the probabilities can be trusted at the fraud rate where they will be used, and on how performance shifts across transaction groups, not on one aggregate number.

All five views are drawn by `notebooks/ps11_dashboard.ipynb` from `data/mp10_results.json` (MP 10 `results.json`, Mac run of 2026-12-09) and `data/reliability_bins.json`. Refresh cadence for this prototype: on every notebook run (static snapshot). In production: weekly, when a new week of labelled chargebacks arrives (proposal).

| View | Analytical question | Encoding | Source fields (JSON path) | Uncertainty shown | Decision it informs |
|---|---|---|---|---|---|
| 1. Model performance | Does XGBoost rank fraud better than weighted LR, and is the gap real? | Dot + 95% CI whisker per model and metric. Panel A: test period. Panel B: gold set. Two populations, never mixed. | `project_time_held_out.systems.{X,L}.{pr_auc, pr_auc_ci95, roc_auc, roc_auc_ci95, at_threshold}`; `graded.*.{macro_f1, macro_f1_ci95}`; `paired_comparisons[id=C7,C8].{delta, ci95, p_value, q_value}` | Bootstrap 95% CIs; BH q-values | Advance X only if the PR-AUC gain survives uncertainty |
| 2. Probability reliability | Can a score of 0.8 be read as an 80% fraud chance? | Reliability curve (predicted vs observed), raw vs temperature vs isotonic, diagonal = perfect | `reliability_bins.json → systems.{X,L}.methods.{raw,temperature,isotonic}.bins_10`; ECE from `calibration.{X,L}.{method}.test_period_advisory.{ece_10, ece_15}` | ECE at 10 and 15 bins; points sized by bin count | Whether scores need a calibrator before they drive review queues |
| 3. Cohort disparity | Does performance differ by card type or by period? | Dot + CI per cohort and model, labelled with n and fraud rate | `cohorts_test_period[].{cohort, value, system, n, fraud_rate, pr_auc, pr_auc_ci95}` | Bootstrap 95% CIs | Whether one threshold can serve all card types |
| 4. Feature importance | Which inputs does each model rely on? | Horizontal dot + CI, top 10 features, zero line | `permutation_importance["X@test_period_5000"/"L@test_period_5000"].features[].{feature, mean_drop, ci95}`; `linear_coefficients[]` | 95% range over 30 repeats | Which data feeds must stay reliable; which fields are proxies to watch |
| 5. Sample size and uncertainty | How much labelled data does a trustworthy comparison need? | Line of CI width vs n (log x), gold n = 50 marked | `silver_advisory.ci_width_curves.{X,R5}[].{n, mean_ci95_width}`; `min_detectable_effect.*` | The curve *is* the uncertainty; silver = advisory only | How many labelled cases the next validation round must collect |

**Limitations panel** (shown with every export): data source and rules, the 50-item gold set (not human-adjudicated), silver pool advisory only, model substitutions from MP 10, minimum detectable effect at n = 50, platform-to-platform XGBoost differences, research-prototype status, and the run timestamp.
