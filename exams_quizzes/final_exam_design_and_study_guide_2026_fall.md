---
yaml_schema_version: "2.11"
document_version: "3.0"
document_last_updated_date: "2026-12-14"
document_last_updated_time: "15:52:00 CST"
document_monotonicity: "REQUIRED - Ensure document_version and timestamps strictly increment on every update of the target document. Reject regressions."
anti_cwa_cardinal_rule: "ALWAYS ASK, NEVER INFER. Do not hallucinate physical world state, task completion, or implicit preferences. If a state variable is non-inferrable, pause execution and prompt the PI for explicit boolean confirmation."
routing_clearance: "AUTHORIZED EXCLUSIVELY FOR TIER 0 [ARCHITECT] AND TIER 1 [ORCHESTRATOR] NODES."
---

# CIS 531 / CIS 731 (Fall 2026) — Take-Home Final Exam Design & Study Guide (Option A — 300 Points)

**Target Path:** `reference/state/academics/cis531_731/cis531_731_fall2026_final_exam_design_and_study_guide.md`
**Course:** CIS 531 / CIS 731 — Programming Techniques for Data Science and Analytics (Fall 2026)
**Status:** DRAFT v3.0 (LOCKED TO OPTION A — 100 PTS AUTOGRADABLE + 200 PTS FREE-ANSWER + 15 PTS OPT. EC) | **Maintainer:** William H. Hsu
**Grounding Anchors:** `01_course_syllabus.md` through `08_term_project_grading_rubric.md`, `readings_by_lecture.md`, `phase_01.md`–`phase_05.md`, `final_exam_2023_fall.md`, `final_exam_2024_fall.md`, `quiz_1_2024_fall.md`, `quiz_2_2022_fall.md`

---

## 1. Exam Window, Delivery Rules & Grading Weight

* **Total Course Weight:** **300 core points (30% of the 1,000-point course scale)** for both **CIS 531** and **CIS 731** (no separate module quizzes were administered in Fall 2026), plus up to **+15 optional extra credit points**.
* **Availability & Timed Window:**
  * **Scheduled Release:** Monday, December 14, 2026 at 4:10 PM CST (or earlier if published ahead of time).
  * **Hard Submission Cutoff:** Friday, December 18, 2026 at 11:59 PM CST.
  * **Timed Duration Once Started:** **24 hours (1 day)** from start, strictly capped at Friday, December 18, 2026 at 11:59 PM CST.
  * **Latest Start for Full 24 Hours:** Thursday, December 17, 2026 at 11:59 PM CST.
  * **Target Working Time:** Written as an open-book exam designed to take **2–3 hours**.
* **GenAI Kit & Project Grounding Policy (`04_term_project_guidelines.md`):**
  * All 11 core free-answer prompts must be answered with explicit reference to your **Fall 2026 term project** (3x5x5 Data Cube coordinate, Track 1 `ASR` or Track 2 `VDB`, Bronze/Silver/Gold artifacts, tooling, and empirical findings), not generic textbook summaries.
  * If a sub-prompt covers a method your project did not use (e.g., streaming, RAG, or learned `Conv1d`), state explicitly that it was not used and explain how your project addressed that OSEMN stage instead.
  * Follow the course **Generative AI Kit** integrity rules: do not fabricate citations, metrics, or repository artifacts.

---

## 2. Option A Point Allocation Summary (41 Delivered Core Problems = 300 Core Pts)

### Part I — Autogradable Pool (100 Core Points; 30 Drawn from 75-Item Pool)
| Format | Drawn / Pool | Points Each | Subtotal | Scope & Calibration |
| :--- | :---: | :---: | :---: | :--- |
| **True / False (`TF`)** | 20 / 50 | 3 pts | **60 pts** | Core OSEMN, PySpark 3.5+, Sourcing/Medallion, ASR/Streaming, Chunking/VDB/RAG, UMAP/Pipelines, Eval/Stats/Calibration, MLOps/Ethics (minimal Docker) |
| **Multiple Choice (`MC`)** | 10 / 25 | 4 pts | **40 pts** | Single-select and Roman-numeral (`I / II / III`) conceptual & applied questions modeled on Sample Quizzes 1–2, updated strictly to Fall 2026 content |
| **Autogradable Subtotal** | **30 / 75** | — | **100 pts** | **33.33% of 300-pt exam** |

### Part II — Project-Grounded Free-Answer Pool (200 Core Points; 11 Core Prompts + Optional Section G)
| Section / Topic Block | Prompts | Points Each | Section Subtotal | Primary Fall 2026 Alignment (`01`–`08` Syllabus & Phases `1`–`5`) |
| :--- | :---: | :---: | :---: | :--- |
| **Section A: Data Acquisition, Ingestion, Streaming & Corpus Capture** | 2 (`A1`, `A2`) | 15 pts | **30 pts** | Mod 0–4; `05_taxonomy`, `06_sourcing_guide` (Tiers 1–3, Bronze snapshots, PySpark 3.5+, Structured Streaming/watermarks, Whisper ASR, CPU fallback) |
| **Section B: Scrubbing, Embeddings, Semantic Search & RAG** | 2 (`B1`, `B2`) | 15 pts | **30 pts** | Mod 5 & 8; `04_guidelines`, `06_sourcing_guide` (Silver schemas, cleaning/dedup/integrity, chunking & source lineage, `all-MiniLM-L6-v2`, FAISS/Milvus, RAG) |
| **Section C: LLMs, Classification & Exploratory / Manifold Visualization** | 2 (`C1`, `C2`) | 15 pts | **30 pts** | Mod 6–7; `01_syllabus`, `04_guidelines` (few-shot/RAG classifiers, prompt controls, `GenAI.pdf`, Wilke EDA, UMAP sensitivity sweep, drift dashboards) |
| **Section D: Modeling, Evaluation, Statistical Inference & Calibration** | 2 (`D1`, `D2`) | 25 pts | **50 pts** | Mod 8–10; `07_evaluation`, `08_rubric` (`INV-12`/`INV-17` gold vs. silver, IAA/$\kappa$, Macro-F1/WER/nDCG, paired bootstrap $B \ge 10{,}000$, McNemar/Wilcoxon, BH FDR, ECE calibration) |
| **Section E: Results Interpretation, Provenance, Limitations & MLOps/Agentic Trade-Offs** | 2 (`E1`, `E2`) | 20 pts | **40 pts** | Mod 10–13; `04_guidelines`, `08_rubric` ($H_0$ refutation consequences, PS 11 ethics/limitations, `make verify`, MLflow lineage/registry, serving path, PSI/KS drift, CI/gateways) |
| **Section F: Cross-Cutting Synthesis & Architecture Reflection** | 1 (`F1`) | 20 pts | **20 pts** | Mod 11 & 13; `04_guidelines` (end-to-end OSEMN trade-offs, failure-mode diagnosis, hardest invariant, next-iteration priority) |
| **Free-Answer Subtotal** | **11 prompts** | — | **200 pts** | **66.67% of 300-pt exam** |
| **Section G: Optional Extra Credit & Supporting Artifacts** | 1 EC + 1 Upload | **+15 max** / **0** | **+15 max** | Optional extension (distributed/CPU-vs-GPU/gateway trade-offs or special topic) + `0-pt` labeled figure/plot upload slot |

---

## 3. Section-Specific Differentiation (`CIS 531` vs. `CIS 731`)

* **Autogradable Pool (Shared Core):** Draws from the shared OSEMN, PySpark 3.5+, and CPU baseline curriculum (plus high-level awareness of course track rules) so `CIS 531` students are not penalized on graduate-only implementation details.
* **Free-Answer Prompts (Differentiated Where Applicable):**
  * **CIS 531 (Undergraduate):** Ground responses in your Tier 1 Golden Path source, unmodified instructor ontology/schema (`INV-11`), in-memory FAISS baseline, and fixed 1-D convolutional kernels (`[0.25, 0.5, 0.25]`, `[-1, 1]`).
  * **CIS 731 (Graduate):** Additionally address your Tier 2 sourcing/backoff plan, custom ontology & Draft 2020-12 JSON Schema (with competency questions/change log), persisted FAISS (`write_index`/`read_index`) or Milvus setup, and causal learned CPU `torch.nn.Conv1d` comparison against fixed kernels.

---

## 4. Student Study Guide Checklist

1. **PySpark 3.5+ & OSEMN Mechanics:** Review lazy transformations vs. actions, narrow vs. wide transformations, RDDs vs. typed DataFrames + Catalyst optimization, Structured Streaming event-time watermarking, state stores, and checkpointing.
2. **Sourcing & Medallion Hygiene (`05_term_project_taxonomy.md`, `06_term_project_sourcing_guide.md`):** Know your project's 3x5x5 Data Cube cell, Tier 1/2/3 classifications, Bronze/Silver/Gold handoffs, chunk-to-document provenance, and CPU quota-fallback rules.
3. **Representation, Exploration & Modeling:** Review recursive chunking with overlap, sparse (`BM25`) vs. dense (`all-MiniLM-L6-v2`) retrieval, exact (`IndexFlatIP`) vs. approximate (`IVF`/`HNSW`) FAISS search, `scikit-learn` `Pipeline` leakage prevention, UMAP `n_neighbors`/`min_dist` sensitivity sweeps, and generational drift kernels.
4. **Statistical Evaluation & MLOps (`07_term_project_evaluation.md`, `08_term_project_grading_rubric.md`):** Be fluent in `source=gold` vs. `source=silver` separation, Macro-F1 vs. raw Accuracy under imbalance, NIST OpenASR WER, paired bootstrap ($B \ge 10{,}000$), McNemar's test, Wilcoxon signed-rank, Benjamini–Hochberg FDR, 10/15-bin ECE calibration, PS 11 ethics (PII, ecological fallacy, ASR disparity), MLflow lineage/registry, and PSI/KS drift checks.
