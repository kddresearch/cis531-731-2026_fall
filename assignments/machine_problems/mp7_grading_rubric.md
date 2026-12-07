# MP 7: Few-Shot Trope/Genre Classification (GenAI) — Grading Rubric (30 Points Total)

**Course:** CIS 531 / CIS 731 (Fall 2026) | **Instructor:** William H. Hsu  
**Phase:** Phase 3: Scrub & Embed | **Module:** Module 06: GenAI & LLMs (Few-Shot Trope/Genre Classification) | **Team:** Individual

> **Cross-Assignment Policy & Project Adaptation Reference**  
> This rubric specifies only the **MP 7-specific (Module 06 / Phase 3)** technical, methodological, and deliverable criteria. Cross-assignment policies—including 3x5x5 Data Cube project adaptation (across all 15 Category x Media/Topic cells and OSEMN stage compatibility), CIS 531 vs. CIS 731 section differentiation, Generative AI Kit (v1–v3.3) / non-kit / handwritten-work evaluation, spirit-of-the-rule grader discretion, and named-constraint violation reporting—are governed by the course's **Project-Specific Adaptation & Course Policy Rules** (see [Term Project Guidelines](../../admin/syllabus/04_term_project_guidelines.md), [Term Project Taxonomy](../../admin/syllabus/05_term_project_taxonomy.md), [Data Sourcing Guide](../../admin/syllabus/06_term_project_sourcing_guide.md), and [Generative AI Kit v3.3](../../admin/policies/generative_ai_kit_v3.md)).  
> **Grader Reminder on Violations:** Whenever any course constraint or guardrail is violated, state the violated constraint **by its plain human-readable name only (never by internal number or code)** and instruct the student to **contact the grader and the instructor** if there is any concern.

---

## 1. Required MP 7 Deliverables & Lesson Scope

* **Deliverable Bundle (Git tag `mp7-submission`):**
  1. `report.md` (at most 3 pages),
  2. `protocol.md` (committed *prior* to generating experimental results),
  3. Executed Jupyter notebook (`.ipynb`) with visible cell outputs,
  4. `predictions.jsonl` (supporting full reproduction of all reported metrics), and
  5. `GenAI.pdf` audit log (or explicit `"No GenAI Used"` attestation).
* **Module 06 Conceptual Grounding:** Builds on *Speech and Language Processing* (Jurafsky & Martin, 3rd ed. draft, Chs. 6–8: neural networks, large language models, in-context learning, and transformer architecture) and the Hugging Face Transformers *Text Classification* workflow (tokenization, verbalizers/classification outputs, constrained formatting, and metric computation).
* **Explicit Scope Boundaries (What Is Deferred):** Retrieval-conditioned demonstration selection is deferred to **MP 9**; probability calibration, statistical significance testing, and error taxonomy are deferred to **MP 10**. MP 7 reports **macro-F1 with 95% bootstrap confidence intervals** plus per-class precision/recall at the best configuration.

---

## 2. Standard / Default Term Project Track vs. Adapted Project Equivalence

### A. Standard / Default Course Project Details
If a student followed the standard/default course project (or bridged from a skipped upstream non-milestone assignment using the course default), evaluate directly against these exact specifications:
* **VDB Track (Standard Corpus):** Provenance-admitted chunks (lyrics, YA literature, xianxia/wuxia excerpts, or approved public-domain/instructor-provided text chunks carrying explicit `license_class`) indexed in FAISS `IndexFlatIP`, using **8–12 trope/genre labels** from the ontology (**CIS 531:** instructor-provided unmodified ontology schema; **CIS 731:** custom PS 6 ontology).
* **ASR Track (Standard Corpus):** Provenance-admitted speech transcript segments (satellite-radio caller analytics / local Whisper ASR baseline over whitelisted or demo streams) indexed in FAISS `IndexFlatIP`, using **8–12 labels** drawn from the instructor-provided `asr_label_set.yaml`.
* **Held-Out Graded Evaluation Set:** Graded metrics computed strictly via `compute_graded_metric` against the instructor-provided `eval_mp7.jsonl`. Any metrics computed on development splits use `compute_dev_metric` (`grading_eligible=False`) and are advisory only.

### B. Project-Adapted Submissions (Including Non-`M` OSEMN Stage Elections)
If a student adapted MP 7 to their designated 3x5x5 term project:
* Map their declared 8–12 domain classes, serialized/embedded chunk records, and approved held-out evaluation split onto the exact same 30-point criteria below.
* If the student claimed an **`O` (Obtain)**, **`S` (Scrub)**, **`E` (Explore)**, or **`N` (iNterpret)** OSEMN stage rather than **`M` (Model)**, confirm that their submission implements a valid **`M`-stage** three-classifier benchmark compatible with their pipeline's schema/interfaces—even if input records are mocked or bridged rather than provisioned live from upstream stages yet.

---

## 3. Scoring Breakdown (30 Points Total)

| Part | Evaluation Category (MP 7 Residual Scope) | Raw Weight | Normalized (30 pts) |
| :--- | :--- | :---: | :---: |
| **Part 1A** | Protocol Lock & 8–12 Label Space (`protocol.md` committed pre-results, shot sweep `k in {0, 1, 3, 5, 8}`, `>= 5` seeds, 95% bootstrap CI method) | 15 pts | **4.5 pts** |
| **Part 1B** | Prompt Specification & In-Context Learning Failure-Mode Controls (template, verbalizers, constrained decoding, parser; majority-label bias, demonstration-position bias with permutation, label leakage) | 15 pts | **4.5 pts** |
| **Part 2A** | Three-Classifier Unified Interface & Output Validity (embedding-prototype, FAISS `IndexFlatIP` kNN, fixed-demonstration few-shot LLM; probability/label checks) | 25 pts | **7.5 pts** |
| **Part 2B** | Shot-Sweep Rigor, Statistical Reporting & Evaluation Source Separation (macro-F1 mean +/- std & 95% bootstrap CI, best-config per-class P/R, `compute_graded_metric` vs. advisory dev, `predictions.jsonl` reproducibility) | 25 pts | **7.5 pts** |
| **Part 2C** | Reproducibility, Model Provenance & Quota Log (pinned CPU DevContainer, exact model ID & revision hash, quota/usage log, verified CPU execution) | 15 pts | **4.5 pts** |
| **Part 2D / Part 3** | Generative AI Audit & Compliance (`GenAI.pdf` or `"No GenAI Used"` attestation; compliance with course guardrails and provenance rules) | 5 pts | **1.5 pts** |
| **TOTAL** | **Total MP 7 Score** | **100 pts** | **30.0 pts** |

---

## 4. Residual Grading Criteria & Anchor Tiers

### Part 1A: Protocol Lock & Label Space (4.5 Points)
* **Full Marks (3.5–4.5 pts):** `protocol.md` is complete, included in `report.md`, and committed before results generation; explicitly locks an 8–12 label space (standard VDB/ASR label set or project-adapted equivalent conforming to section schema rules), the full shot sweep $k \in \{0, 1, 3, 5, 8\}$, at least 5 random seeds, and the 95% bootstrap confidence interval procedure.
* **Partial Credit (1.5–3.0 pts):** Protocol is present and largely coherent, but has minor omissions (e.g., missing pre-results commit evidence, fewer than 5 seeds or partial $k$ sweep, slight label-count deviation, or underspecified bootstrap resampling method).
* **Insufficient (0.0–1.0 pt):** Missing `protocol.md`, incoherent label/sweep/seed definition, or unmitigated violation of track/schema/provenance rules (named explicitly in feedback).

### Part 1B: Prompt Specification & In-Context Learning Failure-Mode Controls (4.5 Points)
* **Full Marks (3.5–4.5 pts):** Clearly specifies the exact prompt template, class-balanced demonstration format, label verbalizers, constrained decoding or strict formatting constraints, and output parser; analyzes and implements concrete, verifiable controls for all three required in-context learning failure modes: **(1) majority-label bias**, **(2) demonstration-position bias** (explicitly including **demonstration-order permutation** across runs/seeds), and **(3) label leakage**.
* **Partial Credit (1.5–3.0 pts):** Prompt template and parser are specified, but one or more failure-mode controls are generic, unimplemented, or omit explicit demonstration-order permutation.
* **Insufficient (0.0–1.0 pt):** Missing prompt template/parser specification or fails to address the required bias and label-leakage controls.

### Part 2A: Three-Classifier Unified Interface & Output Validity (7.5 Points)
* **Full Marks (5.5–7.5 pts):** Implements all three classifiers behind a single unified `Classifier` interface over provenance-admitted chunks: **(i) embedding-prototype**, **(ii) kNN over the FAISS `IndexFlatIP` exemplar index**, and **(iii) fixed-demonstration few-shot LLM prompting**. Enforces output validity on `predict_proba`: all predicted probabilities are non-negative, row sums equal `1.0` within `1e-6`, and every predicted label belongs strictly to the declared label space (for the grader to check by hand or automatically).
* **Partial Credit (2.5–5.0 pts):** Implements two of three classifiers, uses inconsistent interfaces across classifiers, or only partially enforces probability bounds, row-sum tolerance, or label-space membership.
* **Insufficient (0.0–2.0 pts):** Missing core classifiers, non-functional pipeline, or invalid probability distributions / hallucinated out-of-space labels.

### Part 2B: Shot-Sweep Rigor & Evaluation Source Separation (7.5 Points)
* **Full Marks (5.5–7.5 pts):** Executes the full $k \in \{0, 1, 3, 5, 8\}$ sweep across $\ge 5$ random seeds; reports **macro-F1 (mean $\pm$ std over seeds and 95% bootstrap CI)** per classifier and shot count plus **per-class precision and recall** at the best configuration; computes graded metrics strictly via `compute_graded_metric` on the held-out evaluation set while isolating any dev-split or silver-pool metrics via `compute_dev_metric` (`grading_eligible=False`); every reported metric is reproducible directly from `predictions.jsonl` (for the grader to check by hand or automatically).
* **Partial Credit (2.5–5.0 pts):** Reports shot-sweep metrics and CIs, but omits best-configuration per-class precision/recall, exhibits minor discrepancies against `predictions.jsonl`, or blurs advisory dev-split metrics with graded metrics.
* **Insufficient (0.0–2.0 pts):** Missing shot-sweep results, numbers cannot be reproduced from `predictions.jsonl`, or violates Evaluation Source Separation.

### Part 2C: Reproducibility, Model Provenance & Quota Log (4.5 Points)
* **Full Marks (3.5–4.5 pts):** Documents the pinned environment matching course manifest/digest requirements, records the exact instruction-tuned model identifier and commit/revision hash, logs API/compute token or request usage versus quota with CPU fallback readiness, and confirms clean execution on the pinned CPU DevContainer baseline without requiring a GPU (for the grader to check by hand or automatically).
* **Partial Credit (1.5–3.0 pts):** Documents runtime and model choices, but omits commit/revision hash, quota figures, or explicit CPU-baseline execution verification.
* **Insufficient (0.0–1.0 pt):** Unpinned runtime, missing model identifier/quota log, or code requires GPU hardware and fails on the CPU baseline.

### Part 2D / Part 3: Generative AI Audit & Compliance (1.5 Points)
* **Full Marks (1.5 pts):** Includes a compliant `GenAI.pdf` interaction log (whether via Generative AI Kit v2/v3 tollbooth prompts or transparent non-kit/interactive querying) or an explicit `"No GenAI Used"` statement, with zero guardrail circumvention or invalid provenance.
* **Partial / Zero Credit (0.0–0.75 pts):** Missing `GenAI.pdf` or non-use statement, incomplete audit trail omitting human inputs ("the Toll"), or a guardrail/provenance violation (state the violated constraint **by name, never by number or code**, and instruct the student to contact the grader and instructor).

---

## 5. Canvas Comment Feedback Table Template

```html
<table style="width: 100%; border-collapse: collapse; font-family: 'Aptos', sans-serif; font-size: 14px;">
  <thead>
    <tr style="background-color: #4b2e83; color: white;">
      <th style="padding: 10px; border: 1px solid #ddd; text-align: left;">Evaluation Category</th>
      <th style="padding: 10px; border: 1px solid #ddd; text-align: center;">Max Pts</th>
      <th style="padding: 10px; border: 1px solid #ddd; text-align: center;">Awarded</th>
      <th style="padding: 10px; border: 1px solid #ddd; text-align: left;">Specific Evaluative Feedback &amp; Notes</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="padding: 8px; border: 1px solid #ddd;"><strong>Part 1A: Protocol Lock &amp; Label Space</strong></td>
      <td style="padding: 8px; border: 1px solid #ddd; text-align: center;">4.5</td>
      <td style="padding: 8px; border: 1px solid #ddd; text-align: center;">[SCORE]</td>
      <td style="padding: 8px; border: 1px solid #ddd;">[Feedback on protocol.md timing, 8–12 label space (standard or project-adapted), k sweep, >=5 seeds, and 95% bootstrap CI]</td>
    </tr>
    <tr style="background-color: #f9f9f9;">
      <td style="padding: 8px; border: 1px solid #ddd;"><strong>Part 1B: Prompt Specification &amp; Failure-Mode Controls</strong></td>
      <td style="padding: 8px; border: 1px solid #ddd; text-align: center;">4.5</td>
      <td style="padding: 8px; border: 1px solid #ddd; text-align: center;">[SCORE]</td>
      <td style="padding: 8px; border: 1px solid #ddd;">[Feedback on prompt template, verbalizers, constrained decoding/parser, majority-label bias, position bias with permutation, and label leakage]</td>
    </tr>
    <tr>
      <td style="padding: 8px; border: 1px solid #ddd;"><strong>Part 2A: Three-Classifier Interface &amp; Output Validity</strong></td>
      <td style="padding: 8px; border: 1px solid #ddd; text-align: center;">7.5</td>
      <td style="padding: 8px; border: 1px solid #ddd; text-align: center;">[SCORE]</td>
      <td style="padding: 8px; border: 1px solid #ddd;">[Feedback on prototype, FAISS IndexFlatIP kNN, and fixed-demo few-shot LLM under one Classifier interface; probability/sum/label checks]</td>
    </tr>
    <tr style="background-color: #f9f9f9;">
      <td style="padding: 8px; border: 1px solid #ddd;"><strong>Part 2B: Shot-Sweep Rigor &amp; Evaluation Source Separation</strong></td>
      <td style="padding: 8px; border: 1px solid #ddd; text-align: center;">7.5</td>
      <td style="padding: 8px; border: 1px solid #ddd; text-align: center;">[SCORE]</td>
      <td style="padding: 8px; border: 1px solid #ddd;">[Feedback on macro-F1 mean/std/95% CI, best-config per-class P/R, held-out vs. advisory dev separation, and predictions.jsonl reproducibility]</td>
    </tr>
    <tr>
      <td style="padding: 8px; border: 1px solid #ddd;"><strong>Part 2C: Reproducibility, Model Provenance &amp; Quota Log</strong></td>
      <td style="padding: 8px; border: 1px solid #ddd; text-align: center;">4.5</td>
      <td style="padding: 8px; border: 1px solid #ddd; text-align: center;">[SCORE]</td>
      <td style="padding: 8px; border: 1px solid #ddd;">[Feedback on pinned CPU DevContainer, exact model ID &amp; revision hash, quota/fallback log, and CPU execution]</td>
    </tr>
    <tr style="background-color: #f9f9f9;">
      <td style="padding: 8px; border: 1px solid #ddd;"><strong>Part 2D / Part 3: Generative AI Audit &amp; Compliance</strong></td>
      <td style="padding: 8px; border: 1px solid #ddd; text-align: center;">1.5</td>
      <td style="padding: 8px; border: 1px solid #ddd; text-align: center;">[SCORE]</td>
      <td style="padding: 8px; border: 1px solid #ddd;">[Feedback on GenAI.pdf or non-use attestation; if any constraint was violated, state the constraint by name only—never by number or code—and instruct the student to contact the grader and the instructor]</td>
    </tr>
    <tr style="background-color: #4b2e83; color: white; font-weight: bold;">
      <td style="padding: 10px; border: 1px solid #ddd;">TOTAL SCORE</td>
      <td style="padding: 10px; border: 1px solid #ddd; text-align: center;">30.0</td>
      <td style="padding: 10px; border: 1px solid #ddd; text-align: center;">[TOTAL]/30</td>
      <td>Final MP 7 Assessment &amp; Readiness for PS 8 / MP 9</td>
    </tr>
  </tbody>
</table>
```
