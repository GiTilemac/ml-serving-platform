# ROADMAP: ml-serving-platform

Estimates assume about 10 hours a week. "Developer" marks core work the developer writes.

| # | Milestone | Est. | Status |
|---|---|---|---|
| M0 | Setup and demo models | 1 wk | Done |
| M1 | Serving API | 2 wk | Not started |
| M2 | Kubernetes deployment (local) | 2 wk | Not started |
| M3 | Monitoring and drift detection | 2 wk | Not started |
| M4 | Retraining and promotion loop | 2 wk | Not started |
| M5 | Managed cluster on AWS EKS | 1 wk | Not started |
| M6 | Write-up | 1 wk | Not started |
| (opt.) | Serve one of the developer's own models | — | Optional, developer starts it |

Project-specific checks (see CLAUDE.md, "Harness") are added in the milestone that produces their input: model-agnostic test in M1, Kubernetes policy in M2, drift-settings test in M3, promotion-rule tests and DAG import test in M4, cloud-safety checks in M5.

Every milestone's "Done when" also includes a sources-of-truth sweep: check each pair below for agreement, add pairs the milestone created, and turn each inconsistency found into a mechanical check where possible, or log it in `agent-mistakes.md`.

| Pair (same fact in two or more places) | Added in | Checked by |
|---|---|---|
| `pyproject.toml` ↔ `uv.lock` | M0 | CI: `uv sync --locked` |
| MLflow address: `infra/mlflow/compose.yaml` ↔ `demo_models/*.py` ↔ `.claude/skills/where-were-we/scripts/status.sh` ↔ server configuration | M0 | sweep |
| Model's `requirements.txt` in MLflow ↔ packages in its image | M1 | startup version check (to decide) |
| Model names in `demo_models/*.py` ↔ build argument and configuration | M1 | sweep |
| Python version in the Dockerfile ↔ `requires-python` in `pyproject.toml` | M1 | sweep |

## M0: Setup and demo models

- Repository with a uv-managed project (`pyproject.toml`, `uv.lock`), CI, local `kind` cluster, MLflow server (docker-compose or in-cluster).
- Harness: pre-commit hooks mirrored in CI, `agent-mistakes.md` (one log at the repo root, shared with the planning chat for now).
- Free RAM for kind plus Airflow (Airflow installed later, in M4): checked 2026-12-03: 7.6 GB RAM in total (about 4.4 GB available with normal desktop use), 20 GB free disk. Below the ~8 GB estimate for kind plus Airflow. M4 needs lean Airflow Helm values, or other components stopped while Airflow runs.
- Demo models: a public pretrained segmentation checkpoint for driving scenes from the Hugging Face Hub (e.g. a SegFormer fine-tuned on Cityscapes), wrapped as an MLflow pyfunc model with pre- and post-processing inside. A second, very different model to prove the platform is model-agnostic: a small scikit-learn classifier on the public Wine dataset (tabular input instead of images).

Done when: both demo models are registered in MLflow and load in a Python shell, and pre-commit and CI pass.

## M1: Serving API

- Developer: FastAPI service that loads the current champion from the registry, validates input against the model signature, returns predictions; health and readiness endpoints; model name and version in every response.
- Docker image; unit and integration tests (including the model-agnostic test); a load test with latency p50 / p95.
- Comparison: after model-server works, serve `wine-classifier` with MLServer, run the same load test against both, and write half a page on what each offers (for the write-up).

Done when: `docker build` with the model name as build-time configuration, then `docker run`, serves predictions for either demo model, and tests pass in CI.

## M2: Kubernetes deployment (local)

- Deployment, Service, ConfigMap / Secret, readiness and liveness probes, resource requests and limits.
- Kustomize or Helm; rolling update with zero downtime demonstrated.
- Kubernetes policy check and kubeconform in CI.
- Optional: Horizontal Pod Autoscaler on CPU.

Done when: the service runs on `kind`, survives a pod kill, and rolls to a new image without dropped requests.

## M3: Monitoring and drift detection

- Demo data for drift: a public driving dataset with day / night or weather variation (e.g. ACDC or a BDD100K subset), respecting licences.
- Prometheus metrics (request rate, latency, errors, model version); Grafana dashboard.
- Prediction logging: input statistics and lightweight image features (brightness, contrast, encoder embedding) plus output class distributions.
- Developer: drift detection against a configured reference set (e.g. daytime, clear) with Evidently; choose thresholds; raise an alert.
- Demonstration: replay a stream that shifts from day to night or rain and show the drift being detected.

Done when: the dashboard shows the shift and an alert fires at a documented threshold.

## M4: Retraining and promotion loop

- Install Airflow on the kind cluster with the official Helm chart (small resource settings).
- Airflow DAG, triggered by a drift alert (via the Airflow REST API) or manually: fine-tunes the model on labelled data from the shifted condition, evaluates against the champion on reference and shifted data. Each step (data prep, fine-tune, evaluate, register) runs as its own container via the `KubernetesPodOperator`.
- Developer: promotion logic — the challenger becomes champion only if it is better on the shifted data without regressing on the reference data; registry aliases updated; serving picks up the new champion via rolling update.
- Training may run on Colab / Kaggle with the pipeline registering the result. State clearly in the README which steps are automated and which are manual.

Done when: one full loop (drift → retrain → evaluate → promote → serve) is demonstrated end to end and documented, and the promotion-rule tests pass.

## M5: Managed cluster on AWS EKS

- Terraform for a minimal EKS cluster; deploy the same manifests; run the demo; record cost; `terraform destroy` the same day. Budget cap agreed in advance. The developer runs `terraform apply`.

Done when: the demo ran on EKS, with screenshots and cost recorded in the README.

## M6: Write-up

- README: architecture diagram, demo walkthrough, what is and is not automated, lessons learned.

## Optional: serve one of the developer's own models

The developer provides an MLflow pyfunc model from another project. Register it, run the acceptance check (loads, predicts on its example input, latency measured), configure its drift reference, promote it through the normal loop. Should need configuration only, no code changes.
