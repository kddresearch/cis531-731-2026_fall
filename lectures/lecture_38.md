# CIS 531/731: Programming Techniques for Data Science and Analytics

| Phase | Module | Lecture | Date | Assigned Reading |
| :--- | :--- | :--- | :--- | :--- |
| **[Phase 5](../phases/phase_05/):** Evaluate & Deploy | **[Module 12](../modules/module_12/):** PaaS/IaaS, MLOps/AIOps & Drift Monitoring | **Lecture 38:** MLflow Tracking, Lineage & Model Registry | Wed 02 Dec 2026 | [MLflow Documentation: *MLflow Tracking*](https://mlflow.org/docs/latest/ml/tracking/) |

---

## Slide 1: MLflow Tracking, Lineage & Model Registry
### CIS 531/731 - Lecture 38
- **Experiment Tracking:** Logging parameters, metrics, tags, and artifacts systematically using MLflow.
- **Assigned Reading:** [MLflow Documentation: *MLflow Tracking*](https://mlflow.org/docs/latest/ml/tracking/)
- **Data & Code Lineage:** Tracing every deployed model back to its exact training dataset, Git commit, and configuration.
- **Model Registry Workflows:** Managing model versioning, staging/promotion aliases, and archiving in production teams.
- **Artifact Storage Backends:** Configuring secure, scalable storage for model weights and evaluation plots.
- **Collaborative Experimentation:** Enabling multi-developer visibility across shared lab training runs.

**Speaker Notes:**
In Lecture 37 we talked about MLOps principles and why versioning code, data, and models together is non-negotiable. Today we put that into practice with MLflow—an open-source tracking and registry platform that replaces ad-hoc spreadsheets and mystery `.pkl` files with an auditable system of record.

---

## Slide 2: The Experimentation Chaos Problem
### Why Ad-Hoc Model Tracking Breaks Down
- **Filename Versioning Anti-Pattern:** Files like `rf_model_v2_final_BEST_fixed.pkl` reveal nothing about preprocessing steps, split seeds, or exact training metrics.
- **Lost Negative Results:** When failed hyperparameter sweeps are overwritten in notebooks, teammates waste hours repeating dead-end experiments.
- **Audit & Reproducibility Failures:** Without automated logging, answering *"Which dataset version and commit produced the model currently serving users?"* becomes guesswork.

**Speaker Notes:**
Almost every researcher has experienced getting a great F1 score on Tuesday afternoon, tweaking three cells in a notebook on Wednesday, and being completely unable to reproduce Tuesday's number on Thursday. Systematic experiment tracking eliminates that memory tax by recording every run automatically—including the runs that fail.

---

## Slide 3: MLflow Tracking Core Concepts
### Experiments, Runs, Params, Metrics & Artifacts
- **Experiments & Runs:** An **Experiment** groups related runs for a modeling task (e.g., `churn_xgboost_baseline`); each **Run** represents one concrete execution of a training or evaluation script.
- **Structured Run Metadata:**
  - **Parameters (`params`):** Immutable key-value inputs (learning rate, `max_depth`, feature set name, random seed).
  - **Metrics (`metrics`):** Numeric outputs logged once or per epoch/step (`val_f1`, `rmse`, `train_loss`).
  - **Tags (`tags`):** Searchable labels (author, dataset split, Git branch, problem track).
- **Artifacts:** Arbitrary output files tied to the run—serialized models, confusion matrices, ROC curves, feature-importance plots, and schema JSONs.

**Speaker Notes:**
Think of an MLflow Experiment as a lab notebook volume and each Run as a timestamped experimental entry. Keeping parameters, step-wise metrics, tags, and output plots attached to the same immutable Run ID lets you filter, sort, and compare dozens of candidate models in seconds through the UI or Python API.

---

## Slide 4: Systematic Logging in Python
### Explicit Logging vs. `autolog()` Discipline
- **Explicit Run Context:** Wrap training inside `with mlflow.start_run(run_name="..."):` and log explicitly via `mlflow.log_params()`, `mlflow.log_metric()`, and `mlflow.log_artifact()`.
- **Framework Autologging:** `mlflow.sklearn.autolog()` or `mlflow.pytorch.autolog()` automatically captures estimator hyperparameters, training metrics, and model artifacts with minimal boilerplate.
- **Best Practice:** Pair `autolog()` with explicit logging for **custom business/evaluation metrics**, held-out test scores, diagnostic plots, and data-split identifiers so nothing critical is missed.

**Speaker Notes:**
Autologging is a great productivity boost during exploratory runs, especially with scikit-learn, XGBoost, and PyTorch. However, never rely solely on `autolog()` for production or capstone pipelines: explicitly log your held-out test metrics, random seeds, dataset fingerprints, and error-analysis figures so every evaluation gate is crystal clear.

---

## Slide 5: End-to-End Data & Code Lineage
### Connecting Every Model to Exact Inputs and Source Code
- **Code Provenance:** Record the exact **Git commit SHA**, repository URI, and dirty-working-tree warning automatically on every run—never train release candidates from uncommitted local edits.
- **Data Provenance:** Log dataset inputs via `mlflow.data` (recording source URI, row/column counts, schema, and cryptographic content hash / DVC version) rather than just a mutable filename like `train.csv`.
- **Environment Provenance:** Persist exact dependency manifests (`requirements.txt` / `conda.yaml`) alongside the run so the model can be reloaded deterministically months later.

**Speaker Notes:**
A filename like `data/train.csv` is not lineage—if someone overwrites that file next week, your run record points to the wrong bytes. True lineage requires binding the run to an immutable Git commit SHA, a dataset digest or versioned snapshot, and the exact library environment used at fit time.

---

## Slide 6: Backend & Artifact Store Architecture
### Separating Structured Metadata from Heavy Binary Blobs
- **Backend Store (Metadata):** Stores experiments, runs, parameters, metrics, tags, and registry records. Local dev uses file/SQLite (`sqlite:///mlflow.db`); shared team deployments use **PostgreSQL** or MySQL.
- **Artifact Store (Large Files):** Stores model weights, checkpoints, datasets, and plots on scalable object/shared storage (**AWS S3, GCS, Azure Blob, MinIO, or secured NFS**)—never inside the relational database.
- **Security & Access Hygiene:** Keep credentials out of source code (use IAM roles or environment variables), enforce least-privilege read/write buckets, and avoid storing unencrypted PII in logged artifacts.

**Speaker Notes:**
One of the cleanest architectural decisions in MLflow is decoupling metadata from heavy artifacts. Your relational database stays fast and queryable for comparing thousands of runs, while gigabyte-scale model weights and plots live in cheap, versioned object storage like S3 or MinIO with proper access controls.

---

## Slide 7: MLflow Model Packaging & Signatures
### Self-Describing Models Across Serving Targets
- **Standard `MLmodel` Format:** Packages serialized weights, loader metadata ("flavors" like `python_function`, `sklearn`, `pytorch`), and dependency files into one portable directory.
- **Model Signatures (`infer_signature`):** Explicitly declares expected input column names/dtypes/shapes and output schema—catching feature mismatches at inference time before silent garbage predictions occur.
- **Input Examples & Pre-Deploy Validation:** Attach a sanitized `input_example` so MLflow validates serialization and inference round-trips automatically prior to promotion.

**Speaker Notes:**
The `pyfunc` flavor plus an explicit model signature is what bridges data science training and software engineering deployment. Downstream serving code—like the FastAPI container we will build on Friday—can load any registered model through a uniform interface and validate incoming payloads against its declared schema automatically.

---

## Slide 8: Model Registry Workflows
### Versioning, Promotion Aliases & Controlled Rollback
- **Centralized Model Registry:** Promotes selected run artifacts into named **Registered Models** with monotonically incrementing version numbers (`v1`, `v2`, `v3`, ...).
- **Alias-Driven Promotion (`@champion` / `@challenger`):** Modern MLflow workflows use mutable **aliases** (e.g., `@staging`, `@champion`, `@challenger`) and **model version tags** (e.g., `validation_status=passed`) rather than rigid hardcoded stage names.
- **Governance & Archiving:** Require automated evaluation checks and human approval before moving `@champion` to a new version; retain prior versions archived for instant rollback if production drift spikes.

**Speaker Notes:**
In an enterprise or research-lab pipeline, production services should not hardcode a raw run ID from a developer's laptop. Instead, the inference service pulls `models:/my_model@champion`. When a new model passes offline benchmarks and shadow testing, you advance the `@champion` alias—and if something goes wrong in production, rolling back is a single metadata switch.

---

## Slide 9: Collaborative Experimentation in Shared Teams
### Multi-Developer Visibility Without Metric Chaos
- **Shared Tracking Server:** Point all teammates to one central `MLFLOW_TRACKING_URI` so every baseline, ablation, and error plot is visible in a single dashboard.
- **Naming & Tagging Conventions:** Standardize experiment names (`project_track_phase`), run names (`author_model_date`), and required tags (`dataset_version`, `baseline=true/false`) to make cross-run comparison effortless.
- **Preventing Selection Bias:** Log **all** benchmark runs—including baselines and negative ablations—so teams and reviewers see the true search space rather than cherry-picked best runs.

**Speaker Notes:**
Shared tracking changes how teams collaborate. Instead of pasting screenshots of accuracy numbers into Slack or Teams, a teammate drops a link to an MLflow run comparison view where anyone can inspect the exact diff in hyperparameters, Git commits, and validation plots.

---

## Slide 10: Wrap-Up & Transition to Lecture 39
### From Registered Artifacts to Containerized Services
- **Core Takeaways:** MLflow Tracking captures reproducible runs; Git + dataset digests provide lineage; split backend/artifact stores scale cleanly; Model Registry aliases govern safe promotion and rollback.
- **Hands-On Action Item:** Ensure your term project or HW 12 training script logs parameters, metrics, signature, and Git commit hash into a clean MLflow run.
- **Next Up (Fri 04 Dec — Lecture 39):** **Service Containerization & Wrap-Up**—wrapping registered ML models into resource-bounded **FastAPI + Docker** microservices and closing Module 12 / HW 12 prep.

**Speaker Notes:**
By the end of today, you have a versioned, schema-validated model sitting cleanly in the Model Registry. On Friday in Lecture 39, we complete the deployment loop by packaging that model inside a FastAPI microservice and a resource-bounded Docker container, then tying all of Module 12 together for HW 12 and your final term project milestone.
