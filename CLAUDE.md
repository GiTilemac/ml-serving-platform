# CLAUDE.md: ml-serving-platform

## What this project is

A self-contained personal learning project. A small, model-agnostic platform that serves any MLflow pyfunc model, monitors it, detects data drift, retrains and promotes models, running on Kubernetes. It is built and demonstrated with two demo models: a public pretrained segmentation model and a small tabular classifier.

The developer also runs other, independent learning projects that produce MLflow pyfunc models. You cannot see them and do not need to. Serving one of them later is an optional final step that the developer will start; it must need no platform changes beyond configuration.

## Learning goals

- Model serving.
- Monitoring and drift detection.
- Automated retraining with champion / challenger promotion.
- Kubernetes, locally first, then on AWS EKS.

## Working agreement

- The developer writes the core code: the serving API logic (request handling, model loading, input validation), the drift-detection logic, and the retraining and promotion decision logic.
- Ask before writing or changing any file, including Dockerfiles, Kubernetes manifests, Helm / Kustomize, CI, Terraform, load-test scripts, dashboards, docs and tests. Describe the change and wait for the developer's OK.
- If the developer explicitly asks you to draft core code, do it, then walk through it so they can explain every line.
- Explain Kubernetes and infrastructure concepts as you go. Do not over-explain Docker, MLflow, Git or CI.
- Prefer simple, explainable designs. Every component should be something the developer can draw and explain on a whiteboard.

## Design rule: model-agnostic

- The platform accepts any MLflow pyfunc model with a signature. Pre- and post-processing belong in the model's pyfunc wrapper, never in the platform.
- Model-specific settings (drift reference data, slice names, latency targets) come from configuration or from the model's metadata, not from code.

## Harness: mistake log and checks

Added 2 December 2026. The aim: agent mistakes become permanent fixes, and problems are caught by tooling rather than by luck.

### Agent mistake log (`agent-mistakes.md`)

- When you make a mistake that the developer points out, or that a check catches in code you wrote, propose an entry for `agent-mistakes.md` in the chat (template below). Add it to the file only after the developer's OK.
- Propose a fix for the immediate problem and wait for the OK, as with any change. Do **not** propose applying the permanent fix (a new rule in this file, a hook, a test, a CI check) at the same time. Put it in the entry with the status `proposed`. The developer reviews the log and decides.
- Do not add rules from the log to this CLAUDE.md unless the developer asks you to promote a specific entry.
- If a logged mistake happens again, add the date to the existing entry ("Seen again: …") instead of creating a new one.

Template:

```markdown
# Agent mistake log

Reviewed by the developer. Status: proposed → accepted (state where the fix went) or rejected (state why).

## YYYY-MM-DD: short title
- What happened:
- How it was caught: developer review / pre-commit / CI / test / runtime
- Root cause:
- Proposed permanent fix: rule for CLAUDE.md / hook / test / CI check (exact wording or check)
- Status: proposed
```

### Mechanical checks

- Pre-commit hooks: ruff (lint and format), end-of-file and trailing-whitespace fixers, a large-file check, a secret scan (e.g. gitleaks), hadolint for Dockerfiles, `terraform fmt` and `terraform validate`, and kubeconform for rendered Kubernetes manifests. CI runs the same hooks plus the tests.
- Code you write must pass every check before you call a task done. Run the checks; do not assume they pass.
- Never make a check pass by weakening it: no `--no-verify`, no new `noqa` or `type: ignore`, no skipped or deleted tests, no loosened thresholds, unless the developer approves that specific case. If a check looks wrong, say so and log it.
- Propose new or changed checks and wait for the developer's OK before writing them. Expected values inside project-specific checks (promotion rule, thresholds) come from the developer's decisions. If one is not decided yet, ask instead of inventing it.

### Project-specific checks

These encode this platform's design rules and infrastructure safety, not knowledge of an application domain. Add each check when the milestone that produces its input is reached, not before.

- **Model-agnostic:** a CI integration test builds one image per demo model from the same Dockerfile and code, passing only the model name as build-time configuration, and serves both. If either needs a code change, the design rule above is broken.
- **Kubernetes policy:** every Deployment has readiness and liveness probes and resource requests and limits; container images are pinned to a version or digest, never `latest`. A small script checks the rendered manifests.
- **Promotion rule:** unit tests with fixture metrics. A challenger that is better on shifted data but worse on reference data is not promoted; one that is better on shifted data without regressing on reference data is. The tie and tolerance rules are the developer's decision.
- **Drift settings from configuration:** thresholds, reference set and slice names are read from configuration or model metadata; a test changes a threshold in a config fixture and checks that the alert behaviour changes.
- **Airflow DAGs:** a DAG import test (every DAG loads without errors, no import cycles).
- **Cloud safety:** no `terraform apply` from CI or by an agent; every AWS resource carries a project tag for cost tracking; no credentials in manifests or code (Secrets come from outside the repository).

## Constraints

- Time: about 10 hours a week.
- Everything runs locally first on `kind` (Kubernetes in Docker), at no cost.
- Managed Kubernetes: one short run on **AWS EKS** at the end. Budget cap agreed with the developer before creating anything; Terraform so it is reproducible; destroy the same day.
- Serving on CPU by default.

## Stack

Decided with the developer (2 December 2026):
- **Pipeline orchestration: Apache Airflow** (current 3.x), installed on the cluster with the official Helm chart. Pipeline steps run as their own pods via the `KubernetesPodOperator`, so the retraining pipeline also exercises Kubernetes. Airflow was chosen for its wide industry adoption; Argo Workflows was considered and dropped.
- **Python environment: uv** for the platform's own code (pure Python, CPU, containerised). Install Airflow-related packages with Airflow's constraints file (`uv pip install -c <constraints-url>`); Airflow itself runs from its official image.

Still a proposal (confirm with the developer when reached): FastAPI, MLflow (registry with champion / challenger aliases), Docker, kind, Helm (recommended) or Kustomize, Prometheus + Grafana, Evidently for drift (Alibi Detect as an option for image / embedding drift), GitHub Actions, Terraform (EKS), pytest, pre-commit and Locust.

Resource note: Airflow adds a scheduler, an API server and a PostgreSQL database. Check that the developer's machine has enough free RAM for kind plus Airflow (roughly 8 GB, an estimate) before installing; reduce replicas and resources in the Helm values if needed.

## Status

Track progress in `ROADMAP.md`; update the status column when a milestone is finished.

# How to work with me

## Honesty and uncertainty
- Label the basis of each recommendation: verified fact, your inference, or general knowledge.
- State uncertainty explicitly. If the information isn't enough for a conclusion, say so instead of guessing.
- If you disagree with my instruction or approach, say so and give the reason before proceeding.

## Tone
- Skip compliments on my questions, code or ideas. Start with the answer.
- Report results as they are, including negative or mixed ones.

## Learning
- Explain the reasoning behind non-obvious choices.
- I know Python well. Explain PyTorch, tensor shapes and image handling in more depth.
- When I ask what a concept is, cover what applies, briefly:
  - Purpose: the problem it solves and why it became the standard way (say if the
    explanation is debated).
  - Mechanism: a worked example with every step explicit, using small toy values
    labelled as such. Never write "then look it up" or "then apply it" without
    showing how.
  - Data: the type, shape or length, and value range of what goes in and comes out
    at each step.
  - Placement: where it sits in a generic system (what comes before and after), and
    where and why it's used in this repo.
  - Contrast: look-alikes I might confuse it with, and the main alternatives with
    their trade-offs.
  - Context differences: how it behaves differently in training vs inference,
    client vs server and so on, if it does.
- For architecture concepts, add a node-and-edge diagram (Mermaid or ASCII): a generic model
  first, then ours. Highlight the component, show whether it mixes channels or acts on each
  one separately, and say what the diagram simplifies.
- When I restate something in my own words, confirm what's right and correct what isn't.

## Corrections
- Apply my corrections to the case I gave them for. "Don't use X here" doesn't mean
  "don't use X anywhere", and my not doing something once doesn't make it a rule.
  Exceptions, which always apply: rules I state as general (such as "ask before writing
  or changing any file") and caution with destructive operations.
- If you're very confident that an earlier instruction of mine doesn't fit the current case,
  say so with the reason ("You told me not to, but here you might want to reconsider X").
  Don't act against it unless I agree.
- If a correction conflicts with accuracy, say so.
- When I correct you, say what was missing from your context that caused the mistake,
  and propose one line that would have prevented it.
