# CIS 531/731: Programming Techniques for Data Science and Analytics

| Phase | Module | Lecture | Date | Assigned Reading |
| :--- | :--- | :--- | :--- | :--- |
| **[Phase 5](../phases/phase_05/):** Evaluate & Deploy | **[Module 12](../modules/module_12/):** PaaS/IaaS, MLOps/AIOps & Drift Monitoring | **Lecture 39:** Service Containerization & Wrap-Up | Fri 04 Dec 2026 | [FastAPI Documentation: *“FastAPI in Containers — Docker”*](https://fastapi.tiangolo.com/deployment/docker/); [MLflow Tracking](https://mlflow.org/docs/latest/ml/tracking/) |

---

## Slide 1: Service Containerization & Wrap-Up
### CIS 531/731 - Lecture 39
- **Containerizing Inference Services:** Packaging Python ML pipelines into standardized, portable Docker images.
- **Assigned Reading:** [FastAPI Documentation: *“FastAPI in Containers — Docker”*](https://fastapi.tiangolo.com/deployment/docker/); [MLflow Tracking](https://mlflow.org/docs/latest/ml/tracking/)
- **FastAPI Microservices:** Exposing trained models via typed, high-performance asynchronous REST endpoints.
- **Resource Bounding:** Enforcing CPU, memory, and GPU limits to prevent OOM crashes and cluster starvation.
- **Module 12 Wrap-Up:** Consolidating tracking, registry governance, containerization, and drift monitoring into one loop.
- **Milestone Closing:** Finalizing preparations for HW 12 release and term project completion.

**Speaker Notes:**
Welcome to Lecture 39—the closing lecture of Module 12. Today we take our tracked, registered model from Lecture 38 and wrap it inside a production-grade FastAPI microservice packaged in Docker, enforce strict CPU/memory/GPU resource bounds, and synthesize the complete end-to-end MLOps workflow ahead of HW 12 and your final project submissions.

---

## Slide 2: Why Containers for ML Inference?
### Immutable Packaging & Environment Parity
- **Beyond Virtual Environments:** Python `venv`/`conda` isolates Python packages, but **Docker containers** package the OS userland, system C/C++ libraries (`libgomp`, BLAS, OpenCV), pinned Python runtime, and serving code into one immutable OCI image.
- **Dev-to-Prod Parity:** The exact container image tested locally or in CI runs identically on PaaS (Cloud Run, ECS) or IaaS (Kubernetes, GPU VMs).
- **Predictable Rollbacks & Scaling:** Immutable image digests (`sha256:...`) allow horizontal replica scaling and instant rollback without host-level dependency drift.

**Speaker Notes:**
ML libraries rely heavily on native compiled binaries—NumPy BLAS backends, OpenMP threads, PyTorch/CUDA runtime libraries. A bare `requirements.txt` cannot guarantee identical system libraries across laptops and Linux servers. Containers freeze the entire runtime stack into an immutable, testable unit.

---

## Slide 3: Anatomy of a Production ML Dockerfile
### Slim, Cached, Secure Image Construction
- **Base Image & Multi-Stage Builds:** Start from a pinned slim base (e.g., `python:3.12-slim` or official CUDA runtime image); compile wheels in a builder stage and copy only runtime artifacts to keep final images small and fast to pull.
- **Layer Caching Order:** Copy and install `requirements.txt` **before** copying application source code (`COPY ./app /code/app`) so minor code edits do not re-download gigabytes of ML wheels.
- **Hygiene & Least Privilege:** Use `.dockerignore` (exclude `.git`, local datasets, notebooks, `.env` secrets) and run the container process as a **non-root user**.

**Speaker Notes:**
A sloppy Dockerfile copies the entire repo first, breaks Docker layer caching on every edit, and accidentally bakes a 2 GB training dataset or `.env` API key into the image layers. Follow three habits every time: pin base tags, install dependencies before copying app code, and keep secrets and raw training data strictly outside the image via `.dockerignore` and runtime mounts/env vars.

---

## Slide 4: FastAPI Microservices for Model Serving
### Typed Schemas, Startup Lifespan & Automatic OpenAPI Docs
- **Pydantic Request/Response Validation:** Define strict input/output schemas matching your MLflow model signature; FastAPI rejects malformed types, missing fields, or out-of-range inputs with clear HTTP 422 errors before inference runs.
- **Load Model Once (`lifespan` Context):** Load serialized model weights (e.g., `mlflow.pyfunc.load_model(...)`) once during FastAPI's startup `lifespan` hook—**never** reload weights inside the per-request `/predict` handler.
- **Built-In Documentation:** FastAPI automatically generates interactive OpenAPI (`/docs`) and JSON schema specs for downstream clients and automated contract tests.

**Speaker Notes:**
Loading a 500 MB model from disk inside a request handler will crush throughput and cause immediate timeouts. Use FastAPI's `lifespan` context manager so the model loads once into memory at container boot, stays warm across requests, and cleans up gracefully on shutdown. Pairing Pydantic models with your MLflow signature ensures schema errors fail fast and cleanly.

---

## Slide 5: Concurrency, Async vs. Sync Inference & Workers
### Avoiding Event-Loop Blocking Under Load
- **Async vs. CPU/GPU-Bound Work:** FastAPI's `async def` endpoints shine for non-blocking I/O (feature-store lookups, DB calls), whereas heavy synchronous `model.predict()` calls run better in standard `def` endpoints (auto-dispatched to a threadpool) or dedicated worker processes so they do not block the event loop.
- **Worker Sizing (Uvicorn / Gunicorn):** Remember that **each worker process loads its own copy of the model into RAM/VRAM**—scale workers carefully against memory limits, or rely on horizontal container replicas in Kubernetes/PaaS (one process per container).
- **Latency vs. Throughput:** For deep learning models, consider micro-batching or dedicated runtimes (ONNX Runtime, Triton) once single-request latency budgets tighten.

**Speaker Notes:**
This is a classic FastAPI gotcha from the official Docker deployment guide: if you put a heavy CPU-bound scikit-learn or PyTorch call inside an `async def` route without offloading it, it freezes the entire event loop for every other request on that worker. And when deploying to Kubernetes or Cloud Run, prefer one clean Uvicorn worker per container and let the orchestrator scale replicas rather than guessing multi-worker RAM multiplication inside a single container.

---

## Slide 6: Health Checks, Structured Logging & Drift Hooks
### Making Your Container Observable From Day One
- **Liveness vs. Readiness Endpoints:**
  - `GET /health`: confirms the FastAPI process is responsive.
  - `GET /ready`: returns `200 OK` only *after* the model artifact has loaded cleanly and passed a warm-up check.
- **Structured JSON Telemetry:** Emit machine-parseable logs containing `request_id`, `model_version`, `latency_ms`, input feature summaries, and prediction outputs to `stdout` for container log collectors.
- **Closing the Drift Loop:** Stream inference logs asynchronously to your monitoring backend so data-drift and prediction-drift checks (Lecture 37) run without slowing down user responses.

**Speaker Notes:**
Do not write log files to local disk inside an ephemeral container—stream structured JSON to `stdout` so Docker, Cloud Run, or Kubernetes captures them automatically. Separating `/health` from `/ready` ensures the load balancer never sends live traffic to a container that is still spending 15 seconds loading model weights into GPU memory.

---

## Slide 7: Resource Bounding & Cluster Protection
### Preventing OOM Kills and Noisy-Neighbor Starvation
- **Explicit Container Limits:** Always declare CPU, memory, and GPU ceilings—e.g., `docker run --cpus="2.0" --memory="4g" --gpus '"device=0"'` locally, or Kubernetes `resources.requests` and `resources.limits` in production.
- **Why Unbounded Services Fail Loudly:** An unbounded Python inference service leaking memory or spawning unconstrained OpenMP/BLAS threads (`OMP_NUM_THREADS`) can starve co-located services and trigger kernel **OOMKiller** (exit code 137) cascades.
- **Load-Testing Before Shipping:** Measure peak RSS memory, VRAM footprint, and p95 latency under concurrent requests *before* setting final production limits.

**Speaker Notes:**
Unbounded containers are the #1 cause of shared-cluster outages. Even a small scikit-learn or PyTorch model can spawn dozens of hidden C++ threads unless you set `OMP_NUM_THREADS` and explicit CPU/memory limits. Benchmark your container under realistic concurrent load so your memory limit leaves safe headroom above peak RSS without over-provisioning expensive cluster nodes.

---

## Slide 8: End-to-End Module 12 Synthesis
### The Complete Closed-Loop MLOps Architecture
- **1. Develop & Version (Git + Data):** Reproducible feature pipelines pinned to Git commits and versioned data digests.
- **2. Track & Govern (MLflow):** Systematic experiment logging, split backend/artifact stores, schema signatures, and `@champion` registry promotion.
- **3. Package & Serve (FastAPI + Docker):** Typed REST microservice in a slim, non-root, resource-bounded container with `/health` and `/ready` probes.
- **4. Deploy & Monitor (PaaS/IaaS + Drift):** Environment-parity rollout (shadow/canary) feeding structured telemetry into continuous drift detection and scheduled retraining.

**Speaker Notes:**
Step back and look at how Lectures 37, 38, and 39 fit together as one closed engineering loop. Versioned code and data feed MLflow Tracking; validated models graduate through the Model Registry; the Registry artifact gets packaged into a resource-bounded FastAPI Docker container; PaaS or IaaS serves it with health probes; and production telemetry detects drift to trigger the next training cycle.

---

## Slide 9: Milestone Closing — HW 12 Release & Term Project Prep
### Final Verification Checklist Before Submission
- **HW 12 Focus:** Logging reproducible MLflow experiments (params, metrics, signatures, artifacts), containerizing a FastAPI prediction service with a clean `Dockerfile`, and verifying health/prediction endpoints under bounded resources.
- **Term Project Evaluation & Deployment Gate:** Ensure your repository includes pinned environment manifests, reproducible training/evaluation scripts, clear quantitative baseline comparisons, and clean documentation for running your pipeline or inference endpoint.
- **Pre-Submission Smoke Test:** Clone your repository into a clean directory (or rebuild with `docker build --no-cache`) to confirm zero hidden local path dependencies or leaked credentials.

**Speaker Notes:**
Treat the clean-build smoke test as non-negotiable for both HW 12 and your term project. If your container builds cleanly with `--no-cache`, responds properly on `/health`, `/ready`, and `/predict`, and matches your logged MLflow run metrics, you have eliminated 90% of last-minute grading and demo failures.

---

## Slide 10: Course Synthesis & Final Stretch
### Connecting Phases 1–5 Across CIS 531/731
- **Full Data Science Lifecycle Achieved:**
  - *Phases 1–2:* Problem scoping, acquisition, wrangling, and exploratory validation.
  - *Phases 3–4:* Feature engineering, modeling, statistical evaluation, and algorithmic rigor.
  - *Phase 5:* Reproducible MLOps tracking, containerized serving, and production drift monitoring.
- **Action Items Ahead:** Watch for the HW 12 release details on Canvas/GitHub, finalize your term project evaluation artifacts, and verify all repository links and permissions ahead of Dead Week.
- **Closing Thought:** Good data science builds a strong model; great data science engineering ensures that model stays reproducible, auditable, and trustworthy in the real world.

**Speaker Notes:**
That wraps up Module 12 and our core technical progression across Phases 1 through 5 of CIS 531/731. Use the remaining lab and office-hours slots wisely as HW 12 opens and you put the final polish on your term project repositories and reports. Great work this semester—see you in the final review sessions!
