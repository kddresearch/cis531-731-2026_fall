# Privacy and Data-Handling Policy (PS 11)

IEEE-CIS Fraud Detection, CIS 731 term project (Genesis Joseph & Tatenda).

Each item is marked **[in place]** (already true and checkable in the repo) or **[proposal]** (not yet agreed with my teammate or the instructor).

## Data layers

| Layer | What it holds | Where | Access |
|---|---|---|---|
| Bronze | The four original Kaggle CSVs (590,540 training transactions) | `fraud/ieee_fraud/bronze/raw/` locally and in Tatenda's Databricks workspace | The two team members only; git-ignored **[in place]** |
| Silver | Scrubbed, merged Parquet splits (train 413,378 / validation 88,581 / test 88,581) | `fraud/ieee_fraud/silver/` | Should be the two team members only. **Audit finding:** these row-level Parquet files are committed to GitHub (they appear in the `mp9-submission` tag archive). Fix **[proposal]**: confirm the repo is private, remove them from git (`git rm --cached`), git-ignore `fraud/ieee_fraud/silver/`, and purge them from history before the repo is shared further |
| Derived evaluation | Gold set (50 IDs + labels), silver pool (1,000 IDs + weak labels) | `MP10/data/` | Team only; the PS 11 copy holds keyed pseudonyms, not IDs **[in place]** |
| Published | Aggregates: metrics, CIs, feature names, figures | `MP10/results.json`, `PS11/figures/`, the reports | Course staff and anyone the repo is shared with **[in place]** |

## Sensitive fields
`card1`–`card6` (card type, category, issuing bank, country), `addr1`, `addr2`, `dist1`, `dist2`, `P_emaildomain`, `R_emaildomain`, `DeviceType`, `DeviceInfo`, `id_30`, `id_31`, `id_33`. Vesta masked the field names and released email *domains* only, but these fields can still act as quasi-identifiers or as proxies for location and income.

## Rules for anything that leaves the team
1. **Aggregates only.** Published outputs report group statistics, not transaction rows **[in place]**.
2. **Field allowlist.** Any example record shown publicly passes through `security/pii_scrubber.prepare_public_record()`: only pseudonym, amount band, day number, true/predicted label and score survive **[in place]**.
3. **Keyed pseudonyms.** `TransactionID` is replaced with an HMAC-SHA256 pseudonym; the key is read from `PS11_PSEUDONYM_KEY` and never committed. A plain hash is not enough, because the IDs are sequential integers and can be hashed exhaustively **[in place]**.
4. **Small cells.** Any reported group with fewer than 10 transactions has its metrics suppressed (`suppress_small_cells`) **[in place]**.
5. **Free text.** Emails, IP addresses and long digit runs are redacted before display **[in place]**. The dataset has no free-text fields today, so this guards future inputs (e.g. analyst notes or LLM outputs).
6. **No redistribution.** The Kaggle rules (B.7) allow non-commercial academic use only. The raw CSVs are git-ignored **[in place]**; the silver Parquet must be removed from GitHub **[proposal, see the audit finding above]**.

## Retention and deletion **[proposal, pending teammate confirmation]**
- Bronze and silver: keep until final grades are posted for the course (end of the Fall 2026 term), then delete local copies and the Databricks tables; record the deletion date in the repo README.
- Derived evaluation files: delete with the silver layer.
- Published aggregates: keep with the repo.
- Pseudonym key: delete together with the silver layer, which makes the published pseudonyms unlinkable.

## What this policy does not cover
- No consent from cardholders exists for this research use beyond the competition's terms.
- We cannot verify how Vesta originally collected or masked the data.
- Demographic attributes are absent, so fairness across people cannot be measured, only across transaction groups.
