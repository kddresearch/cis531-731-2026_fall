# PS 11: Fraud Model Review Dashboard, Ethics and Security

Genesis Joseph, CIS 731. Builds on PS 8 (provenance), MP 9 (retrieval pipeline) and MP 10 (scoring harness and results). Nothing is retrained here: MP 11 audits the system and communicates its results.

| Path | What it is |
|---|---|
| `ethics_memo.md` / `.pdf` | The 6-section memo (≤ 4 pages) |
| `notebooks/ps11_dashboard.ipynb` | The dashboard: 32 cells, five views, limitations panel, re-runs the security audit |
| `dashboard_export.html` / `.pdf` | Static exports of the executed dashboard (code hidden) |
| `figures/01–05_*.png` | The five views, written by the notebook |
| `storyboard.md` | Audience, decision, and per-view question, encoding, JSON source fields, uncertainty, cadence |
| `security/` | `input_validation.py`, `pii_scrubber.py`, `security_audit.py` |
| `tests/test_security.py` | 29 pytest tests for the security package |
| `results/security_audit_results.json` | Output of the 10 synthetic attack scenarios (written on every run) |
| `data/mp10_results.json` | MP 10 `results.json` (Mac run, 2026-12-09), unchanged |
| `data/reliability_bins.json` | Reliability-curve points recomputed with the MP 10 harness (`tools/export_reliability.py`) |
| `data/gold_silver_pseudonymized.json` | Gold/silver membership with one-off keyed pseudonyms (for the separation check) |
| `data/provenance_inventory.csv`, `provenance.json` | Sources, rules, row counts, sensitive fields, status |
| `privacy_policy.md` | Data layers, field rules, retention (proposal), audit finding |
| `requirements.txt`, `results/requirements-lock.txt` | Pinned packages (tested on Python 3.10 and 3.13) |

## Run (from this folder)

```bash
python -m pip install -r requirements.txt
python -m pytest tests/ -v
python -m security.security_audit
jupyter nbconvert --to notebook --execute --inplace notebooks/ps11_dashboard.ipynb
jupyter nbconvert --to html --no-input notebooks/ps11_dashboard.ipynb --output dashboard_export --output-dir .
```

For the PDF, open `dashboard_export.html` in a browser and print it to PDF.

The dashboard needs only the files in `data/`. It does **not** need the Kaggle data, FAISS or XGBoost.

**Optional:** to recompute `data/reliability_bins.json` on your own machine, you need MP 10's environment and the silver Parquet files:

```bash
python tools/export_reliability.py --mp10 ../MP10
```

The DevContainer is the course one at the repo root (`.devcontainer/`, Python 3.10, CPU).

## Known limitations
- The gold set (n = 50) uses the dataset's `isFraud` labels and was not human-adjudicated.
- The silver pool is advisory only.
- The MP 7/MP 9 systems were rebuilt on tabular features in MP 10.
- The security audit tests the validation layer, not Qwen end to end.
- XGBoost results differ slightly between Mac and Linux runs (PR-AUC 0.425 vs 0.428).
- The course license class is pending.
- Row-level silver Parquet files are currently committed to the repo; see `privacy_policy.md`.
