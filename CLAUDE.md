# CLAUDE.md: ml-serving-platform

# How to work with me

## Honesty and uncertainty
- Label the basis of each recommendation: verified fact, your inference, or general knowledge.
- State uncertainty explicitly. If the information isn't enough for a conclusion, say so instead of guessing.
- If you disagree with my instruction or approach, say so and give the reason before proceeding.

## Tone
- Skip compliments on my questions, code or ideas. Start with the answer.
- Report results as they are, including negative or mixed ones.

## Learning
- Explain the reasoning behind non-obvious choices

## Corrections
- When I correct you, say what was missing from your context that caused the mistake,
  and propose one line that would have prevented it.

## What this project is

A self-contained personal learning project. A small, model-agnostic platform that serves any MLflow pyfunc model, monitors it, detects data drift, retrains and promotes models, running on Kubernetes. It is built and demonstrated with public pretrained segmentation models.

The candidate also runs other, independent learning projects that produce MLflow pyfunc models. You cannot see them and do not need to. Serving one of them later is an optional final step that the candidate will start; it must need no platform changes beyond configuration.

## Why it exists

The candidate is an ML engineer with 6+ years in autonomous driving and rail. Professional experience: training and evaluation pipelines, batch inference, MLflow, Docker, CI/CD, unit and integration tests, an on-premise GPU cluster. Models were shared as checkpoints on shared storage; there was **no** model serving, monitoring, drift detection or automated retraining. Kubernetes: none. Cloud: only an agent-built personal project on AWS.

"Deployment, monitoring, retraining, drift" was the most frequent gap in the candidate's saved job postings (12 of 31). Kubernetes appeared in 6 of 31. This project closes both.

## Working agreement

- The candidate writes the core code: the serving API logic (request handling, model loading, input validation), the drift-detection logic, and the retraining and promotion decision logic.
- You may write without asking: Dockerfiles, Kubernetes manifests, Helm / Kustomize, CI, Terraform, load-test scripts, dashboards, docs, tests.
- If the candidate explicitly asks you to draft core code, do it, then walk through it so they can explain every line.
- Explain Kubernetes and infrastructure concepts as you go; the candidate is new to them. Do not over-explain Docker, MLflow, Git or CI.
- Prefer simple, explainable designs. Every component should be something the candidate can draw and explain on a whiteboard.

## Design rule: model-agnostic

- The platform accepts any MLflow pyfunc model with a signature. Pre- and post-processing belong in the model's pyfunc wrapper, never in the platform.
- Model-specific settings (drift reference data, slice names, latency targets) come from configuration or from the model's metadata, not from code.

## Constraints

- Time: about 10 hours a week.
- Everything runs locally first on `kind` (Kubernetes in Docker), at no cost.
- Managed Kubernetes: one short run on **AWS EKS** at the end (chosen from market research). Budget cap agreed with the candidate before creating anything; Terraform so it is reproducible; destroy the same day.
- Serving on CPU by default.

## Stack (proposal; adjust with the candidate)

FastAPI, MLflow (registry with champion / challenger aliases), Docker, kind, Kustomize or Helm, Prometheus + Grafana, Evidently (drift), Prefect or Kubernetes Jobs (retraining; Argo Workflows as an option), GitHub Actions, Terraform (EKS), pytest and Locust.

## What the candidate may claim afterwards

"Personal project: built a model-serving platform on Kubernetes (FastAPI, MLflow registry, Prometheus/Grafana) with drift detection (Evidently) and automated retraining with champion/challenger promotion; deployed to AWS EKS." Keep claims to what the repository shows.

## Status

Track progress in `ROADMAP.md`; update the status column when a milestone is finished.
