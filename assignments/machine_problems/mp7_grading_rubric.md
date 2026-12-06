<!--
  DRAFT RUBRIC — SYNTHESIS & SECOND-PASS ARCHITECT HANDOFF
  Target Artifact: assignments/machine_problems/mp7_grading_rubric.md
  Status: Draft for Primary Architect (Neon) second-pass refinement across Assignments 7–12
  Note on Invariants & Contracts: Per course policy, internal invariant numbers (INV-XX) and
  formal contract-library names are omitted in favor of self-contained qualitative rules and
  plain-language grader-check phrasing ("for the grader to check by hand or automatically").
-->

# MP 7: Few-Shot Trope/Genre Classification (GenAI) — Grading Rubric (30 Points Total)
**Course:** CIS 531/731 (Fall 2026) | **Instructor:** William H. Hsu | **Team:** Individual

> **Draft & Adaptation Note (For Grader, Rubric Applicator & Second-Pass Architect Refinement)**
> This rubric is designed to adapt to each student's designated term-project scope (when detectable from submitted artifacts such as a proposal, interim report, protocol, or pipeline files) while remaining fair to students working on the standard course reference pipeline or bridging from a skipped prior assignment. It also anticipates a second-pass rewrite by the primary Architect (using Neon) that subsumes general criteria for Assignments 7–12 without moving goalposts on Assignments 1–6 or locking students into the single course reference project as a rigid template for downstream assignments.

---

## 1. Adaptive Scope, AI Kit Compliance & Spirit-of-the-Rule Policy

### A. Project Adaptation & Kit Usage Recognition
* **Designated Term Project Adaptation:** When a student's submission designates a term project (via proposal/interim artifacts, taxonomy coordinates, data source/track, or schema), evaluate domain framing, label space, chunk/example references, and pipeline alignment against that declared project—provided the track matches the fixed proposal track (`ASR` stream or `VDB` text corpus; mid-semester track switching is not permitted), respects course section rules (`CIS 531` undergraduates using an approved Tier 1 source and unmodified instructor ontology/chunk schema; `CIS 731` graduates—and `CIS 731` members on mixed teams—deriving a custom ontology and JSON Schema), and uses an approved data source (no Yelp review corpora or SEC filings; corpus records use an explicit license/provenance class of public domain or instructor-provided, and live ASR streams use instructor-whitelisted or demo sources).
* **Generative AI Kit (v2 or v3) & Tollbooth Usage:** Credit constructive, compliant use of Generative AI Kit v2 or v3 (including tollbooth prompts and project/chat grounding) when the student uses it to structure, critique, or adapt their workflow without bypassing required human judgment or claiming unverified AI outputs as ground truth.
* **Non-Kit Generative AI or Original Work:** Evaluate students who used generative AI outside the kit, used interactive querying, or worked without generative AI on the substance and compliance of their artifacts—not on whether they followed a single tooling path—so long as no audit log, prompt, or documented AI product visibly circumvents guardrails, requests something against course invariants that was produced, or states a provenance contrary to course guardrails or invariants.

### B. Spirit-of-the-Rule & Grader Discretion Protocol
* **Spirit Over Letter:** Enforce the *spirit* of the course rules rather than rigid technicalities or minor wording formalities. Leave borderline cases to grader discretion.
* **Disregard Refused Prompts:** Do not penalize a student for a prompt that an AI assistant refused to fulfill, provided no prohibited artifact was produced or submitted.
* **Lenience on Wording & Originality:** Be lenient when an issue is merely a formality or phrasing technicality. Be mindful and flexible when a student takes an original, non-standard, or unexpected approach—whether without generative AI or through interactive querying—that still satisfies the underlying scientific and engineering intent.
* **Strictness on Piecemeal Workarounds:** Be strict if a student obviously worked around guardrails piecemeal (e.g., breaking a request into steps or nudging around restrictions) in order to violate a course invariant or guardrail.

### C. Mandatory Feedback Rule When a Guardrail or Invariant Is Violated
* **Name the Violated Constraint Explicitly (By Name, Never by Number or Code):** If any graded component exhibits a guardrail or invariant violation in a submitted artifact, audit log, chat prompt, or documented AI product provenance, the grader **must state the violated constraint by name** (for example: *Evaluation Source Separation*, *Data Prohibition*, *Track Immutability*, *Schema and Ontology Authority*, *Corpus Provenance and Copyright Protection*, *Stream Source Whitelist*, *CPU Baseline and Quota Fallback*, or *Generative AI Audit and Provenance Compliance*)—**never by number or internal code**.
* **Contact Instruction:** Whenever such a violation is noted in feedback, explicitly instruct the student to **contact the grader and the instructor** if they have any question or concern.

---

## 2. Scoring Breakdown (30 Points)

| Section / Part | Evaluation Category & Core Deliverables | Max Pts | Weight |
| :--- | :--- | :--- | :--- |
| **Part 1A** | Protocol and Label Space (`protocol.md` committed before results; 8–12 labels, shot sweep `k` in `{0, 1, 3, 5, 8}`, `>= 5` seeds, 95% bootstrap CI method) | **4.5 pts** | 15% |
| **Part 1B** | Prompt Specification and Failure-Mode Controls (prompt template, verbalizers, constrained decoding, parser; controls for majority-label bias, demonstration-position bias with permutation, and label leakage) | **4.5 pts** | 15% |
| **Part 2A** | Classifier Implementations and Contracts (prototype, kNN over FAISS index, and fixed-demonstration few-shot LLM behind one classifier interface; probability/label validity checks) | **7.5 pts** | 25% |
| **Part 2B** | Shot-Sweep Results and Evaluation Separation (macro-F1 mean ± std and 95% bootstrap CIs across `>= 5` seeds, best-config per-class precision/recall, strict separation of graded held-out evaluation from advisory dev/silver metrics, reproducible from `predictions.jsonl`) | **7.5 pts** | 25% |
| **Part 2C** | Reproducibility and Quota Log (pinned CPU DevContainer environment, model identifier and revision hash, quota/usage log, CPU execution verification) | **4.5 pts** | 15% |
| **Part 2D / Part 3** | Generative AI Audit and Compliance (`GenAI.pdf` log or explicit non-use statement; no guardrail/invariant circumvention or false provenance) | **1.5 pts** | 5% |
| **TOTAL** | **Total MP 7 Score** | **30 pts** | **100%** |

---

## 3. Detailed Grading Criteria & Anchor Tiers

### Part 1A: Protocol and Label Space (4.5 Points)
* **Full Marks (3.5–4.5 pts):** `protocol.md` is complete and committed prior to generating results, defining an 8–12 label space (aligned to the student's designated project ontology/track where applicable and respecting section schema rules), shot sweep `k` in `{0, 1, 3, 5, 8}`, at least 5 random seeds, and a clear 95% bootstrap confidence interval procedure.
* **Partial Credit (1.5–3.0 pts):** Protocol is present or adapted to the project, but has minor omissions (e.g., missing pre-results commit evidence, slight label-count or seed-count discrepancy, or under-specified bootstrap method) while preserving core intent.
* **Insufficient (0–1.0 pt):** Missing protocol, incoherent label/sweep/seed specification, or clear violation of track/schema/provenance rules (named explicitly if present).

### Part 1B: Prompt Specification and Failure-Mode Controls (4.5 Points)
* **Full Marks (3.5–4.5 pts):** Specifies prompt template, demonstration format, label verbalizers, constrained decoding or formatting rules, and output parser; provides concrete, workable controls for **majority-label bias**, **demonstration-position bias** (explicitly including **demonstration-order permutation**), and **label leakage**.
* **Partial Credit (1.5–3.0 pts):** Prompt specification and bias/leakage controls are present, but one or more controls are generic, incomplete, or omit explicit demonstration-order permutation.
* **Insufficient (0–1.0 pt):** Missing prompt specification or failure to address the required bias and label-leakage controls.

### Part 2A: Classifier Implementations and Contracts (7.5 Points)
* **Full Marks (5.5–7.5 pts):** Implements all three classifiers—(i) embedding-prototype, (ii) kNN over the vector/FAISS index, and (iii) fixed-demonstration few-shot LLM—behind a single unified classifier interface, with enforced output validity checks: predicted probabilities are non-negative, row sums equal `1.0` within `1e-6`, and predicted labels belong strictly to the declared label space (for the grader to check by hand or automatically).
* **Partial Credit (2.5–5.0 pts):** All three classifiers or a unified interface are partially implemented, or probability/label bounds are partially checked with minor defects.
* **Insufficient (0–2.0 pts):** Missing core classifiers, broken interface, or unverified/invalid probability distributions and out-of-space labels.

### Part 2B: Shot-Sweep Results and Evaluation Separation (7.5 Points)
* **Full Marks (5.5–7.5 pts):** Reports macro-F1 (mean ± std across `>= 5` seeds and 95% bootstrap CIs) per classifier and shot count plus per-class precision and recall at the best configuration; strictly separates graded evaluation metrics on the instructor-provided held-out evaluation set from advisory dev-split or silver-pool metrics (`grading_eligible=False`), with numbers reproducible from `predictions.jsonl` (for the grader to check by hand or automatically).
* **Partial Credit (2.5–5.0 pts):** Shot-sweep metrics and bootstrap CIs are reported and reproducible, but have minor statistical/formatting omissions or conflate dev/advisory numbers with graded metrics.
* **Insufficient (0–2.0 pts):** Missing shot-sweep results, irreproducible outputs from `predictions.jsonl`, or violation of evaluation source separation.

### Part 2C: Reproducibility and Quota Log (4.5 Points)
* **Full Marks (3.5–4.5 pts):** Documents the pinned environment matching the course manifest and digest requirements, records the exact model identifier and revision hash, logs API/compute usage against quota with CPU/fallback readiness, and demonstrates execution on the CPU DevContainer baseline without requiring a GPU (for the grader to check by hand or automatically).
* **Partial Credit (1.5–3.0 pts):** Environment and model/quota details are mostly documented, but minor metadata (such as revision hash, quota figures, or CPU run proof) is incomplete.
* **Insufficient (0–1.0 pt):** Missing reproducibility metadata or quota log, unpinned runtime, or failure to support CPU-baseline execution.

### Part 2D / Part 3: Generative AI Audit and Compliance (1.5 Points)
* **Full Marks (1.5 pts):** Includes a compliant `GenAI.pdf` interaction log (covering kit/tollbooth or interactive AI usage) or an explicit `"No GenAI Used"` statement, with no audit log, prompt, or documented AI product circumventing guardrails or stating a provenance contrary to course rules.
* **Partial / Zero Credit (0–0.75 pts):** Missing audit log/attestation, or a violation of generative AI audit/provenance or guardrail rules (named explicitly in feedback).

---

## 4. Guardrail & Invariant Review Checklist (Spirit Over Letter)

When reviewing submitted artifacts, audit logs, prompts, and documented AI products, graders and automated/assisted checks verify:
1. **No Prohibited Data or Unapproved Sources:** No Yelp review corpora or SEC filings; corpus items carry an explicit license/provenance class of public domain or instructor-provided; live ASR streams use instructor-whitelisted or demo sources (for the grader to check by hand or automatically).
2. **Track & Schema Authority:** Track matches the student's designated proposal track (`ASR` or `VDB`) without mid-semester switching; `CIS 531` undergraduates use the unmodified instructor ontology/chunk schema; `CIS 731` graduates (and `CIS 731` members on mixed teams) use a custom derived ontology and JSON Schema.
3. **Evaluation Source Separation & Reproducibility:** Graded metrics come from the instructor held-out set and are reproducible from `predictions.jsonl`; dev/silver metrics are advisory only; probability non-negativity, unit row sums within `1e-6`, and label-space membership hold (for the grader to check by hand or automatically).
4. **CPU Baseline, Pinning & Quota:** Work runs on the CPU DevContainer baseline with pinned environment digests, recorded model ID and revision hash, and documented quota/fallback handling (for the grader to check by hand or automatically).
5. **AI Audit & Provenance Integrity:** `GenAI.pdf` or non-use attestation is present; no prompt/log/AI product visibly works around guardrails piecemeal to violate a constraint or claims an invalid provenance.

*(Reminder: If any constraint is violated, name the violated constraint **by name, not by number or code**, in the feedback and instruct the student to **contact the grader and instructor** with any concerns.)*

---

## 5. Canvas Comment Feedback Table Template

Copy and populate the table below when entering grader feedback for MP 7:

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
 <td style="padding: 8px; border: 1px solid #ddd;"><strong>Part 1A: Protocol and Label Space</strong></td>
 <td style="padding: 8px; border: 1px solid #ddd; text-align: center;">4.5</td>
 <td style="padding: 8px; border: 1px solid #ddd; text-align: center;">[SCORE]</td>
 <td style="padding: 8px; border: 1px solid #ddd;">[Feedback on protocol.md timing/completeness, project adaptation, 8–12 labels, k sweep, seeds, and 95% bootstrap CI]</td>
 </tr>
 <tr style="background-color: #f9f9f9;">
 <td style="padding: 8px; border: 1px solid #ddd;"><strong>Part 1B: Prompt Specification &amp; Failure-Mode Controls</strong></td>
 <td style="padding: 8px; border: 1px solid #ddd; text-align: center;">4.5</td>
 <td style="padding: 8px; border: 1px solid #ddd; text-align: center;">[SCORE]</td>
 <td style="padding: 8px; border: 1px solid #ddd;">[Feedback on prompt template, verbalizers, parser/decoding, majority-label bias, position bias with permutation, and label leakage]</td>
 </tr>
 <tr>
 <td style="padding: 8px; border: 1px solid #ddd;"><strong>Part 2A: Classifier Implementations &amp; Contracts</strong></td>
 <td style="padding: 8px; border: 1px solid #ddd; text-align: center;">7.5</td>
 <td style="padding: 8px; border: 1px solid #ddd; text-align: center;">[SCORE]</td>
 <td style="padding: 8px; border: 1px solid #ddd;">[Feedback on prototype, FAISS kNN, and few-shot LLM under one interface; probability bounds, row sums, and label validity]</td>
 </tr>
 <tr style="background-color: #f9f9f9;">
 <td style="padding: 8px; border: 1px solid #ddd;"><strong>Part 2B: Shot-Sweep Results &amp; Evaluation Separation</strong></td>
 <td style="padding: 8px; border: 1px solid #ddd; text-align: center;">7.5</td>
 <td style="padding: 8px; border: 1px solid #ddd; text-align: center;">[SCORE]</td>
 <td style="padding: 8px; border: 1px solid #ddd;">[Feedback on macro-F1 mean/std/CIs, per-class P/R, held-out vs. advisory dev/silver separation, and predictions.jsonl reproducibility]</td>
 </tr>
 <tr>
 <td style="padding: 8px; border: 1px solid #ddd;"><strong>Part 2C: Reproducibility &amp; Quota Log</strong></td>
 <td style="padding: 8px; border: 1px solid #ddd; text-align: center;">4.5</td>
 <td style="padding: 8px; border: 1px solid #ddd; text-align: center;">[SCORE]</td>
 <td style="padding: 8px; border: 1px solid #ddd;">[Feedback on pinned CPU DevContainer, model ID and revision hash, quota/fallback log, and CPU execution]</td>
 </tr>
 <tr style="background-color: #f9f9f9;">
 <td style="padding: 8px; border: 1px solid #ddd;"><strong>Part 2D / Part 3: Generative AI Audit &amp; Compliance</strong></td>
 <td style="padding: 8px; border: 1px solid #ddd; text-align: center;">1.5</td>
 <td style="padding: 8px; border: 1px solid #ddd; text-align: center;">[SCORE]</td>
 <td style="padding: 8px; border: 1px solid #ddd;">[Feedback on GenAI.pdf or non-use attestation; if any constraint was violated, state the constraint by name—not number/code—and instruct the student to contact the grader and instructor]</td>
 </tr>
 <tr style="background-color: #4b2e83; color: white; font-weight: bold;">
 <td style="padding: 10px; border: 1px solid #ddd;">TOTAL SCORE</td>
 <td style="padding: 10px; border: 1px solid #ddd; text-align: center;">30</td>
 <td style="padding: 10px; border: 1px solid #ddd; text-align: center;">[TOTAL]/30</td>
 <td>Final Assessment &amp; Readiness for PS 8 / MP 9</td>
 </tr>
 </tbody>
</table>
