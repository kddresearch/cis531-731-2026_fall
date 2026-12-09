# PS 11 Ethics Memo: Fraud Model Review Dashboard

**Genesis Joseph, CIS 731.** Repository: [github.com/genesisJoseph/cis531-731-2026_fall](https://github.com/genesisJoseph/cis531-731-2026_fall) · tag: [ps11-submission](https://github.com/genesisJoseph/cis531-731-2026_fall/tree/ps11-submission) · code in `PS11/`

**Bottom line.** XGBoost ranks fraud slightly better than class-weighted logistic regression (PR-AUC 0.425 vs 0.407 on 20,000 time-held-out transactions), but the gap (+0.018, 95% CI [−0.002, 0.038], q = 0.30) is not established. Raw scores over-predict fraud until calibrated, and debit-card fraud is far harder to rank than credit-card fraud. The dashboard therefore recommends **shadow validation only**, not deployment.

This memo separates **findings** (measured, in `data/mp10_results.json` or `results/`) from **proposals** (not yet implemented or agreed).

## 1. Provenance, rights and privacy audit

**Source and rights (findings).**
- **Origin:** the data is the Kaggle competition `ieee-fraud-detection`, from Vesta's real card-not-present e-commerce transactions. The four CSVs are pinned by size and SHA-256, with files dated 2019-12-11 (PS 8).
- **Size:** 590,540 labelled training transactions, 3.5% fraud.
- **Data-use rule (verified today):** Kaggle rule B.7 says the data may be used "for non-commercial purposes only … and for academic research and education." Both team members accepted the rules.
- **Pending:** the course license class and whitelist ID are not assigned (PS 8 risk R5), so `provenance.json` records them as `null` rather than guessing.

**Sensitive attributes.**
- **What they are:** card fields (`card1`–`card6`: type, category, issuing bank, country), `addr1`/`addr2`, `dist1`/`dist2`, the email domains, and device fields (`DeviceInfo`, `id_30`, `id_31`, `id_33`).
- **Why they still matter:** Vesta masked the field names and released email *domains* only. But these fields remain quasi-identifiers and proxies for location and income, and 8 of our 25 model features are among them.

**Audit finding: data exposure.** The row-level silver Parquet splits (413,378 / 88,581 / 88,581 rows) are committed to the GitHub repo. They appear in the `mp9-submission` tag archive. That contradicts PS 8's "not redistributed", and it is a rule-B.7 risk if the repo is or becomes public.
- **Proposal:** confirm the repo is private, then `git rm --cached` the files, git-ignore `fraud/ieee_fraud/silver/`, and purge them from history.

**Controls now in code (findings).** `security/pii_scrubber.py` and its tests:
- **Allowlisted public records:** only a pseudonym, an amount band, a day number, the label and the score survive.
- **Keyed pseudonyms:** HMAC-SHA256 with the key held outside git. A plain hash is reversible here, because IDs are sequential integers.
- **Free-text redaction:** emails, IP addresses and long numbers are removed.
- **Small-cell suppression:** groups under 10 rows are blanked.

The PS 11 copy of the gold and silver IDs is pseudonymized with a one-off key, used only to check that the two sets share no IDs (overlap = 0). Retention and deletion periods are **proposals** in `privacy_policy.md`, pending my teammate's agreement.

## 2. Representational harm and group-level claims

**Cohort disparity (finding, View 3)**, PR-AUC on the test period:

| Group | n | Fraud rate | XGBoost | Weighted LR |
|---|---|---|---|---|
| Credit cards | 4,796 | 6.6% | 0.529 [0.475, 0.587] | 0.513 [0.462, 0.568] |
| Debit / other | 15,204 | 2.6% | 0.345 [0.299, 0.397] | 0.319 [0.279, 0.370] |
| Early half | 10,000 | 3.3% | 0.440 [0.388, 0.496] | 0.412 [0.365, 0.468] |
| Late half | 10,000 | 3.9% | 0.412 [0.361, 0.469] | 0.409 [0.357, 0.459] |

The credit-vs-debit gap (about 0.18) is far larger than the intervals; the early-vs-late gap is not.

**How not to read this:**
- **Ecological fallacy.** These are *transaction* groups. A lower PR-AUC on debit cards says nothing about any debit-card holder. Part of the gap is arithmetic: PR-AUC rises with the base rate (6.6% vs 2.6%).
- **Selection bias.** The data is one processor's CNP traffic from one period (about 2017–18), not all card payments.
- **Survivorship and censoring.** Fraud labels exist only for transactions that were approved and later reported. Fraud blocked upstream, or never reported, is absent ([Dhama et al.](https://arxiv.org/html/2605.29272)), so models learn the fraud that *got through*.
- **Proxy harm.** XGBoost's second most important feature is `R_emaildomain` (PR-AUC drop 0.101). A model can learn to treat users of certain email providers or devices as suspicious. That is a representational harm to those groups, even with no protected attribute in the data.
- **No demographic fairness claim is possible.** The data has no demographic attributes, so we cannot measure fairness across people, only across transaction groups.

**Generational and period claims.** The test period spans only part of one year (early vs late, 3.3% vs 3.9% fraud), so the data supports no claim about trends across years or customer generations. We make none.

## 3. LLM and pipeline risks

**Finding in our own pipeline (MP 9, `mp9.ipynb`).** The Qwen prompt asked for `fraud` or `legitimate`, but the example labels it showed were the integers `0`/`1`. The parser then did `0 if prediction == "legitimate" else 1`. So *any* other answer was counted as **fraud**: `"Legitimate."`, `"0"`, an empty string, or text produced by an injected instruction. This silently inflates false positives, and an attacker who can make the model ramble gets transactions flagged.

**Defenses implemented (`security/`):**
- `validate_model_output` accepts only the two labels and otherwise **abstains**, sending the case to human review.
- `sanitize_retrieved_context` serializes neighbours as delimited data and quarantines instruction-like text.
- `validate_transaction` enforces the schema, types and ranges.
- `validate_probability` rejects scores outside [0, 1].
- `validate_source_ids` rejects explanations that cite neighbours the retriever never returned (hallucinated attribution).

**Executed evidence (finding).** `results/security_audit_results.json` runs 10 synthetic attack scenarios: prompt injection, corrupt amount, invalid label, a legacy-parser comparison, hallucinated source, sensitive data, unexpected field, missing field, invalid probability and a valid control. **10 passed, 0 failed.** `tests/test_security.py` runs **29 tests, all passing**.

**What this does not prove.**
- The audit tests the validation layer, not Qwen itself. The LLM was not re-run, so end-to-end injection resistance is untested.
- Delimiters and pattern-matching lower the risk; they cannot guarantee a model ignores hostile text.

**Miscalibration (finding, View 2).** Class weighting makes raw scores over-predict fraud: ECE-10 is 0.162 (X) and 0.251 (L) on the test period, the same at 15 bins. Isotonic calibration fitted on validation brings it to 0.003 and 0.002. On the 50% balanced gold set, the same calibrator *raises* ECE to 0.37, because a calibrator only holds at the fraud rate it was fitted on.

**Poisoned inputs.** The silver pool's weak labels agree with the true label only 67.4% of the time, so silver data is kept advisory (`grading_eligible=False`, enforced by MP 10's `deal` contracts and re-checked in the dashboard).

**Reproducibility risk (finding).** The same MP 10 code and seed gave XGBoost PR-AUC 0.425 on my Mac and 0.428 on Linux. That moved the C8 interval across zero. Results near a decision boundary must be reported with their platform.

## 4. Audience, decision and storyboard

**Audience:** a fraud-risk manager who owns review-queue capacity.

**Decision:** advance XGBoost to *shadow validation* (scored in parallel, no customer impact), or keep the LR baseline.

**So what:** choose on PR-AUC *with uncertainty*, on calibrated probabilities, and on per-group performance, not on accuracy. On imbalanced data, a model that says "legitimate" every time scores 95% accuracy (MP 10 counterexample).

| View | Question | Evidence (finding) |
|---|---|---|
| 1. Performance | Is XGBoost better? | PR-AUC 0.425 vs 0.407; C8 q = 0.30; gold C7 Δ = −0.013. Not established |
| 2. Reliability | Can scores be read as probabilities? | Only after isotonic calibration (ECE 0.16–0.25 → ≈0.003) |
| 3. Cohorts | Does one threshold fit all? | Debit PR-AUC ≈0.33 vs credit ≈0.52 |
| 4. Features | What does each model rely on? | X: C1, R_emaildomain, C11; LR: C14, C1 (coefficients −2.86, +1.99) |
| 5. Sample size | How much data is needed? | n = 50 resolves gaps ≥ 0.16 only; CI width 0.28 |

`storyboard.md` gives each view's encoding, exact JSON paths, uncertainty display and refresh cadence.

## 5. Dashboard prototype and limitations panel

`notebooks/ps11_dashboard.ipynb` has 32 cells and passes Restart & Run All on CPU. It:
- loads MP 10's `results.json` and validates that the required sections are present;
- checks gold/silver separation;
- draws the five views in a colour-blind-safe palette with distinct marker shapes, 95% CIs on every estimate, and explicit population labels (graded gold vs advisory test period vs advisory silver);
- re-runs the security audit;
- prints a **limitations and provenance panel** with every export: source and rule, pending license class, the 50-item gold set (labels = `isFraud`, not human-adjudicated), silver advisory status, the minimum detectable effect at n = 50, known biases, the absence of demographic data, the MP 10 model substitutions (the MP 7/MP 9 systems were rebuilt on tabular features), the platform difference, the data-exposure finding, research-prototype status and the run timestamp.

Exports: `dashboard_export.html` and `dashboard_export.pdf`.

**Limitations of the prototype:**
- It is a static snapshot, not a live service.
- The reliability-curve points were recomputed on Linux. They differ from the Mac run by at most 0.001 ECE, and the dashboard shows this difference.

**Recommendations (proposals):**
1. Shadow-validate XGBoost only.
2. Publish calibrated scores only, and re-fit the calibrator when the fraud rate shifts.
3. Monitor debit and credit separately.
4. Collect at least ~200 human-reviewed cases before a go/no-go decision; halving the interval takes about 4× the data.
5. Keep `security/` in front of any LLM step.

## 6. GenAI audit

I used ChatGPT under GenAI Kit v3.3 to:
- write the security package, tests, reliability export, dashboard notebook and the documentation;
- look up and quote the Kaggle data rule;
- draft this memo.

I chose the project framing and provided the MP 10 results from my own run. I checked every number against `data/mp10_results.json` and the executed audit. The AI flagged two things I then verified: the MP 9 parsing flaw, and the Parquet files committed to GitHub. No labels were created by AI. The full prompt log is in `GenAI.pdf`.
