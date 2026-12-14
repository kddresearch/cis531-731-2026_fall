<!--
 Template Note: This file serves as the canonical instantiation for phase_05.md.
 Generic Templatized Link Formats (Relative GFM):
 - Module directory/file link: `../../modules/module_09/` or `../../modules/module_09/module_09.md`
 - Lecture markdown link: `../../lectures/lecture_28.md`
 - Sibling phase link: `../../phases/phase_04/`
 
Note: The assigned readings for Phase 5 are the union of readings from Modules 09 through 13.
-->

# CIS 531/731: Programming Techniques for Data Science and Analytics

| Phase | Description | Modules | Date Range | Assigned Reading(s) |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 5:** Evaluate & Deploy | Inferential statistics & ASR/gold-standard evaluation, model interpretation/calibration/multiple testing, ethics & data storytelling, MLOps/MLflow/Docker deployment, and special topics (agentic systems & synthesis) | [`Module 09`](../../modules/module_09/) - [`Module 13`](../../modules/module_13/) | Mon 02 Nov - Fri 11 Dec 2026 | [James et al., *ISLP* (2023)](https://www.statlearning.com/resources-python); [NIST *OpenASR 2020 Plan*](https://www.nist.gov/document/openasr20-challenge-evaluation-plan); [scikit-learn *Precision-Recall*](https://scikit-learn.org/stable/auto_examples/model_selection/plot_precision_recall.html); [scikit-learn *Metrics and Scoring*](https://scikit-learn.org/stable/modules/model_evaluation.html); [Sentence Transformers *Semantic Search*](https://sbert.net/examples/sentence_transformer/applications/semantic-search/README.html); [Last, *Technical Writing Essentials*](https://pressbooks.bccampus.ca/technicalwriting/); [Wilkinson et al., *FAIR Principles*](https://www.nature.com/articles/sdata201618); [Wilke, *Fundamentals of Data Visualization*](https://clauswilke.com/dataviz/); [Jupyter Notebook Documentation](https://jupyter-notebook.readthedocs.io/); [ML-Ops.org, *MLOps Principles*](https://ml-ops.org/content/mlops-principles); [MLflow Tracking Guide](https://mlflow.org/docs/latest/ml/tracking/); [FastAPI Docker Deployment](https://fastapi.tiangolo.com/deployment/docker/); [Winters et al., *Software Engineering at Google*](https://abseil.io/resources/swe-book/html/toc.html); [Docker Get Started](https://docs.docker.com/get-started/); [LiteLLM Proxy Docs](https://docs.litellm.ai/docs/proxy/virtual_keys); [Bifrost AI Gateway Overview](https://docs.getbifrost.ai/overview); [scikit-learn *Text Examples Gallery*](https://scikit-learn.org/stable/auto_examples/index.html) |

---

## 📖 Phase Overview & Objectives

* **Core Pedagogical Theme:** Transitioning from exploration and modeling into rigorous statistical/ASR evaluation, probability calibration and multiple-testing control, ethical data storytelling and FAIR provenance, containerized MLOps deployment, and special topics/course synthesis across the OSEMN lifecycle (Evaluate & Deploy; note Fall Break Mon 23 Nov – Fri 27 Nov 2026).
* **Included Modules:**
  * [`Module 09`](../../modules/module_09/): Evaluate: Inferential Statistics & ASR Evaluation (Lectures 28–30, Mon 02 Nov – Fri 06 Nov 2026)
  * [`Module 10`](../../modules/module_10/): Interpret: Applying Models, Calibration & Multiple Testing (Lectures 31–33, Mon 09 Nov – Fri 13 Nov 2026)
  * [`Module 11`](../../modules/module_11/): Presenting Results: Ethics & Data Storytelling (Lectures 34–36, Mon 16 Nov – Fri 20 Nov 2026)
  * [`Module 12`](../../modules/module_12/): PaaS/IaaS, MLOps/AIOps & Drift Monitoring (Lectures 37–39, Mon 30 Nov – Fri 04 Dec 2026)
  * [`Module 13`](../../modules/module_13/): Special Topics: Agentic AI Systems & Testing (Lectures 40–42, Mon 07 Dec – Fri 11 Dec 2026)
* **Phase Deliverables / Milestones:** `PS 8` preparation and student-built gold-standard construction in Lecture 30; `MP 9` submission and `MP 10` release in Lecture 33; `PS 11` preparation ahead of Fall Break in Lecture 36; `HW 12` release and term project completion preparations in Lecture 39; extra-credit presentations, `HW 12` final closeout, and course synthesis in Lectures 40–42.

---

## 🗂️ Phase Structure (Included Modules)

| Module Directory | Topic / Description | Lectures | Date Range | Assigned Reading |
| :--- | :--- | :--- | :--- | :--- |
| [`module_09/`](../../modules/module_09/) | **Evaluate: Inferential Statistics & ASR Evaluation:** Prediction vs. inference, non-parametric bootstrap confidence intervals, Word Error Rate (WER) & NIST OpenASR evaluation, transcript normalization, and student-annotated gold-standard construction (`INV-17`, capped at $\le 50$ objects or 2 hours) with `PS 8` readiness. | Lectures 28–30 | Mon 02 Nov - Fri 06 Nov 2026 | [James et al., *ISLP* (2023)](https://www.statlearning.com/resources-python); [NIST *OpenASR 2020 Plan*](https://www.nist.gov/document/openasr20-challenge-evaluation-plan); [scikit-learn *Precision-Recall*](https://scikit-learn.org/stable/auto_examples/model_selection/plot_precision_recall.html) |
| [`module_10/`](../../modules/module_10/) | **Interpret: Applying Models, Calibration & Multiple Testing:** Multiple hypothesis testing and Benjamini–Hochberg FDR control, precision/recall/F1/ROC-AUC, Platt scaling and isotonic calibration, cost-sensitive thresholding, semantic search similarity diagnostics, and `MP 9` / `MP 10` milestone transition. | Lectures 31–33 | Mon 09 Nov - Fri 13 Nov 2026 | [James et al., *ISLP* (2023)](https://www.statlearning.com/resources-python); [scikit-learn *Metrics and Scoring*](https://scikit-learn.org/stable/modules/model_evaluation.html); [Sentence Transformers *Semantic Search*](https://sbert.net/examples/sentence_transformer/applications/semantic-search/README.html) |
| [`module_11/`](../../modules/module_11/) | **Presenting Results: Ethics & Data Storytelling:** Ethical data presentation, uncertainty communication, reproducible notebooks, FAIR principles and provenance tracking, open-access publishing, dashboard design and limitations panel workshop, and `PS 11` preparation. | Lectures 34–36 | Mon 16 Nov - Fri 20 Nov 2026 | [Last, *Technical Writing Essentials*](https://pressbooks.bccampus.ca/technicalwriting/); [Wilkinson et al., *FAIR Principles*](https://www.nature.com/articles/sdata201618); [Wilke, *Fundamentals of Data Visualization*](https://clauswilke.com/dataviz/) |
| [`module_12/`](../../modules/module_12/) | **PaaS/IaaS, MLOps/AIOps & Drift Monitoring:** MLOps principles, PaaS vs. IaaS trade-offs, concept/data drift detection, continuous monitoring, MLflow tracking/lineage/model registry, Docker + FastAPI microservice containerization, resource bounding, and `HW 12` preparation. | Lectures 37–39 | Mon 30 Nov - Fri 04 Dec 2026 | [ML-Ops.org, *MLOps Principles*](https://ml-ops.org/content/mlops-principles); [MLflow Tracking Guide](https://mlflow.org/docs/latest/ml/tracking/); [FastAPI Docker Deployment](https://fastapi.tiangolo.com/deployment/docker/) |
| [`module_13/`](../../modules/module_13/) | **Special Topics: Agentic AI Systems & Testing:** Agentic workflow architecture, Google software engineering & CI testing practices, API gateway governance (LiteLLM / Bifrost), responsive analytics routing, extra-credit presentations, course synthesis, and `HW 12` closeout. | Lectures 40–42 | Mon 07 Dec - Fri 11 Dec 2026 | [Winters et al., *Software Engineering at Google*](https://abseil.io/resources/swe-book/html/toc.html); [Docker Get Started](https://docs.docker.com/get-started/); [LiteLLM Proxy Docs](https://docs.litellm.ai/docs/proxy/virtual_keys) |
````[cite: 10, 11, 15, 16, 17, 18, 19, 20]
