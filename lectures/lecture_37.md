# CIS 531/731: Programming Techniques for Data Science and Analytics

| Phase | Module | Lecture | Date | Assigned Reading |
| :--- | :--- | :--- | :--- | :--- |
| **[Phase 5](../phases/phase_05/):** Evaluate & Deploy | **[Module 12](../modules/module_12/):** PaaS/IaaS, MLOps/AIOps & Drift Monitoring | **Lecture 37:** PaaS/IaaS, MLOps/AIOps & Drift Monitoring | Mon 30 Nov 2026 | [ML-Ops.org, *“MLOps Principles”*](https://ml-ops.org/content/mlops-principles) |

---

## Slide 1: PaaS/IaaS, MLOps/AIOps & Drift Monitoring
### CIS 531/731 - Lecture 37
- **MLOps Core Principles:** Moving machine learning models from local scripts and notebooks to robust, automated production pipelines.
- **Assigned Reading:** [ML-Ops.org, *“MLOps Principles”*](https://ml-ops.org/content/mlops-principles)
- **Infrastructure Abstraction:** Weighing Platform-as-a-Service (PaaS) vs. Infrastructure-as-a-Service (IaaS) trade-offs for AI workloads.
- **Concept & Data Drift:** Detecting silent model degradation caused by shifting real-world distributions.
- **Continuous Monitoring:** Implementing automated health checks and endpoint telemetry logging.
- **Reproducible Deployments:** Enforcing environment parity across development, staging, and production clusters.

**Speaker Notes:**
Welcome to Module 12, the capstone engineering module of Phase 5 (Evaluate & Deploy). Up to this point, you have built, validated, and analyzed models locally. Today we cross the boundary from an offline script that worked once on your laptop to a production ML system that must stay accurate, observable, and reproducible weeks or months after launch.

---

## Slide 2: Why MLOps? From Local Scripts to Production Pipelines
### Bridging the Notebook-to-Production Gap
- **The Prototype Trap:** Local Jupyter notebooks hide implicit execution order, unpinned libraries, hardcoded local paths, and manual data prep steps.
- **The Three Axes of Change:** Traditional DevOps tracks **code**; MLOps must version and automate **code + data + models** together.
- **CI / CD / CT Loop:** Extending Continuous Integration (CI) and Continuous Delivery (CD) with **Continuous Training (CT)** so pipelines re-validate and retrain cleanly when data evolves.

**Speaker Notes:**
Most ML failures in industry are not caused by choosing the wrong neural architecture—they come from brittle glue code, silent data pipeline changes, and manual handoffs between data scientists and deployment engineers. MLOps exists because a trained model is a composite artifact: its behavior depends jointly on source code, training data snapshots, feature transformations, and hyperparameters.

---

## Slide 3: MLOps Core Principles
### Automation, Versioning, Testing & Reproducibility
- **Iterative-Incremental Automation:** Replace manual click-and-run workflows with repeatable, pipeline-driven training, validation, and release stages.
- **End-to-End Versioning:** Track code commits, dataset snapshots, feature schemas, hyperparameters, and serialized model binaries as immutable units.
- **Multi-Layer Testing:** Combine software unit/integration tests with **data validation tests** (schema, nulls, ranges) and **model quality gates** (minimum metric thresholds, latency budgets, slice checks).

**Speaker Notes:**
Per the ML-Ops.org *MLOps Principles* reading, maturity is not all-or-nothing. You start by automating the highest-risk manual steps: validating incoming data before training, gating deployment on automated evaluation metrics rather than gut feel, and ensuring any production prediction can be traced back to the exact code and dataset that produced the model.

---

## Slide 4: Infrastructure Abstraction — IaaS vs. PaaS for AI Workloads
### Balancing Control, Cost, and Operational Overhead
- **Infrastructure-as-a-Service (IaaS):** Raw cloud VMs, bare-metal GPU nodes, and self-managed Kubernetes (e.g., AWS EC2, GCP Compute Engine, Beocat/Slurm clusters). Maximizes hardware/CUDA control and custom networking, at the cost of OS patching, driver maintenance, and scaling ops.
- **Platform-as-a-Service (PaaS) & Managed ML:** Managed app hosts and ML platforms (e.g., Cloud Run, Azure App Service, SageMaker, Vertex AI). Abstracts OS, autoscaling, and routing for faster shipping, with higher per-unit cost and tighter vendor boundaries.
- **Workload Selection Rule:** Choose **PaaS** for rapid API deployment, bursty inference, and small teams; choose **IaaS** for specialized multi-GPU training, strict data-residency compliance, or predictable high-utilization cost optimization.

**Speaker Notes:**
Students often assume that spinning up raw GPU VMs is always "more serious engineering." In practice, every hour spent debugging NVIDIA driver mismatches or systemd daemons is an hour not spent improving your data or model. Use PaaS when managed scaling and fast iteration dominate; drop down to IaaS when custom accelerators, cost at steady scale, or strict infrastructure constraints justify the maintenance burden.

---

## Slide 5: MLOps vs. AIOps in Modern Data Platforms
### Complementary Operational Disciplines
- **MLOps (Ops *for* ML):** Engineering practices and tooling that build, test, deploy, monitor, and govern machine learning models reliably in production.
- **AIOps (AI *for* IT Ops):** Applying ML, anomaly detection, and log correlation to infrastructure telemetry—automating root-cause analysis, alert deduplication, and capacity forecasting.
- **Convergence Point:** Deployed ML endpoints emit structured logs, latency traces, and GPU utilization metrics that feed AIOps alerting and autoscaling systems.

**Speaker Notes:**
These two acronyms are routinely confused in job postings and vendor pitches. Keep the direction clear: MLOps applies software operations discipline to manage machine learning systems, whereas AIOps applies machine learning to manage IT infrastructure. In production, they meet at the observability layer—your ML serving tier emits metrics that your infrastructure monitoring layer uses to trigger alerts or scale replicas.

---

## Slide 6: Concept Drift vs. Data Drift
### Why Accurate Models Silently Degrade After Deployment
- **Data (Covariate) Drift — $P(X)$ Changes:** The distribution of incoming features shifts (e.g., seasonal customer behavior, new sensor calibration, demographic expansion) while the underlying input-to-output mapping stays constant.
- **Concept Drift — $P(Y \mid X)$ Changes:** The real-world relationship between features and target changes (e.g., new fraud tactics, shifting consumer preferences, evolving language/slang).
- **Upstream Schema & Pipeline Drift:** Silent ETL failures—renamed columns, unit swaps (miles vs. km), timezone bugs, or sudden spikes in missing values—often masquerade as statistical drift.

**Speaker Notes:**
Unlike a broken web button that throws an HTTP 500 error, a drifting ML model keeps returning HTTP 200 with confident predictions that are quietly wrong. Always check upstream schema and null-rate changes first—more than half of real-world "drift alerts" turn out to be broken upstream data pipelines rather than genuine shifts in human behavior.

---

## Slide 7: Detecting Drift Quantitatively
### Statistical & Label-Delayed Monitoring Methods
- **Feature Distribution Tests:** Monitor numeric features with **Population Stability Index (PSI)**, **Kolmogorov-Smirnov (KS)** tests, or **Wasserstein distance**; monitor categorical features with **Chi-Squared** or **Jensen-Shannon divergence**.
- **Prediction & Confidence Drift:** When ground-truth labels arrive weeks later (e.g., loan default, churn), track shifts in predicted class ratios and output probability histograms as early proxies.
- **Sliding-Window Ground Truth:** Once delayed labels arrive, compute rolling precision/recall/RMSE across time windows and critical subpopulations to trigger controlled retraining.

**Speaker Notes:**
Notice the practical constraint in production: you rarely get ground-truth labels instantaneously at inference time. That is why drift monitoring runs in layers—input schema validation immediately, feature and prediction distribution checks continuously, and rolling performance evaluation as soon as delayed ground-truth labels join back into your telemetry store.

---

## Slide 8: Continuous Monitoring & Endpoint Telemetry
### System Health Checks Paired With ML Observability
- **Automated Health Probes:** Expose lightweight `/health` (liveness: is the process alive?) and `/ready` (readiness: is the model loaded in memory and able to serve?) endpoints for load balancers and orchestrators.
- **Service Telemetry (Golden Signals):** Log request throughput (QPS), tail latency (**p50, p95, p99**), HTTP 4xx/5xx error rates, CPU/RAM saturation, and GPU memory utilization.
- **Inference Telemetry:** Record structured request IDs, model version tags, feature summary stats, prediction outputs, and fallback/timeout events to an append-only log for downstream auditing.

**Speaker Notes:**
Averages hide user pain—always track p95 and p99 inference latency alongside median latency so garbage-collection pauses or cold-start model loads stand out immediately. Tag every inference log record with the exact deployed model version so you can compare canary and baseline models side-by-side without ambiguity.

---

## Slide 9: Reproducible Deployments & Environment Parity
### Eliminating "Works on My Machine" Across Dev, Staging & Prod
- **Strict Dependency Pinning:** Lock Python versions, wheel hashes (`requirements.txt` / lockfiles), OS system libraries, and CUDA toolkits identically across environments.
- **Immutable Artifacts & Config-as-Code:** Build the deployment artifact once and promote the *exact* same artifact from dev to staging to production, varying only externalized environment configuration (secrets, endpoints, resource limits).
- **Safe Rollout Patterns:** Use **shadow deployments** (mirror live traffic without affecting users) and **canary releases** (route 5–10% of traffic to the new model) with automated rollback triggers.

**Speaker Notes:**
Environment parity means you never rebuild or manually `pip install` packages on a production server. Build once, test the identical artifact in staging against realistic traffic payloads, roll it out behind a shadow or canary gate, and keep one-click rollback ready if latency or prediction distributions diverge.

---

## Slide 10: Wrap-Up & Transition to Lecture 38
### From Principles to Concrete Tracking & Governance
- **Core Takeaways:** MLOps versions code + data + models; PaaS vs. IaaS trades control for ops speed; drift monitoring and health checks turn silent decay into observable events.
- **Design Check for Your Term Project:** Identify one data-drift signal, one latency/health metric, and one environment-parity guarantee your project deployment requires.
- **Next Up (Wed 02 Dec — Lecture 38):** **MLflow Tracking, Lineage & Model Registry**—implementing systematic experiment logging, artifact storage backends, and versioned model promotion.

**Speaker Notes:**
Before Wednesday's class, read the MLflow Tracking guide. Today we established *what* a reliable ML deployment must monitor and preserve; on Wednesday we will make that concrete in Python by logging parameters, metrics, datasets, and versioned model artifacts into MLflow.