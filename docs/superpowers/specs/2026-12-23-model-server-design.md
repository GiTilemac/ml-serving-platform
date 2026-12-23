# model-server: design

Status: draft for review, 2026-12-23. Milestone: serving API (M1 in `ROADMAP.md`).

## Intent

`model-server` is the platform's serving API. It loads one MLflow pyfunc model, the `@champion` version of a configured model name, and answers prediction requests for it. It must serve any pyfunc model with a signature without code changes: the two demo models (`wine-classifier`, tabular; `segformer-cityscapes`, base64 images) prove this. The developer writes the code; this document fixes the decisions so the code can be planned.

## Goals

- Serve predictions for either demo model from the same code and Dockerfile, with the model name as the only build-time configuration.
- Report liveness and readiness separately, so Kubernetes (next milestone) can route traffic and restart pods correctly.
- Fail loudly: a model that cannot be loaded, or an image whose packages don't match the model, stops the process with a clear log line.
- Accept the same request format as MLflow's scoring server, so the `serving_input_example.json` stored in every model bundle, MLflow's documented examples and existing MLflow clients work unchanged. Responses add a `model` field next to `predictions`.

## Non-goals

- Hot-reloading a new champion while running. A new champion is picked up when a pod restarts.
- Serving several models from one process.
- Authentication, rate limiting, batching across requests, GPU.
- Retrying MLflow inside the server (Kubernetes restarts the pod instead).

## Anti-goals

- Any `if model == ...` branch, or model-specific pre- or post-processing, in the server. Those belong in the model's pyfunc wrapper.
- A server that runs but silently serves with the wrong packages or no model.

## Constraints

- CPU only. Python >= 3.12, uv for the server's own dependencies.
- MLflow 3.18.0 registry with aliases; `MLFLOW_TRACKING_URI` points at it.
- About 1 GB of RAM for SegFormer once loaded (measured in the setup milestone).
- CI has no MLflow server: tests use a fake model (unit) or register both demo models into a temporary SQLite store (integration).

## Approaches considered

| Decision | Options | Chosen | Why |
|---|---|---|---|
| 0. Build or use | `mlflow models serve` / MLServer / write model-server / write it, then compare with MLServer | write, then compare | building it shows how a serving API works inside; the comparison shows what a standard server adds and when each fits. KServe left out as too heavy for a laptop cluster |
| 1. Request format | MLflow `dataframe_split` / one JSON object per row | `dataframe_split` | same format as MLflow's scoring server |
| 2. Packages | A: one image, all packages / B: one image, install at start / C: one image per model, install at build | C | restarts don't depend on PyPI; a model with new packages needs no code change |
| 3a. While loading | A: load, then listen / B: listen, load in background | B | uses the `/health` and `/ready` split; no restart of a pod that is only loading |
| 3b. MLflow unreachable | X: exit, platform restarts / Y: retry in the server | X | three lines; `CrashLoopBackOff` makes the failure visible |
| 2b. Package mismatch | check and exit / no check / pin image to a model version | check and exit | wrong packages fail loudly; pinning is revisited in the retraining loop |

## Decisions

### API

- `POST /invocations`, body in MLflow `dataframe_split` format:
  `{"dataframe_split": {"columns": [...], "data": [[...], ...]}}`.
- Response 200: `{"predictions": [...], "model": {"name": "<name>", "version": "<version>"}}`.
- Every response body carries `model`, errors included (400, 422, 500, 503): `{"error": "<message>", "model": {...}}`. `version` is `null` until the loader has resolved it. Model info goes in the body, as in the Open Inference Protocol (KServe, Triton); the field names are our own. A response header was considered and dropped.
- All error responses are built by one shared error handler, FastAPI's own 422 included, so none can miss `model`. A 500 body carries a short message only; the traceback goes to the log.
- Input validation against the model signature:
  - an unknown extra column gives 400, naming the column;
  - an integer for a `double` column is converted (`13` → `13.0`);
  - missing columns or wrong types give 400 (MLflow's schema enforcement).
- Errors raised by the model: `MlflowException` with error code `INVALID_PARAMETER_VALUE` gives 400 with its message; any other exception gives 500 and is logged with its traceback.
- `GET /health`: always 200 while the process runs.
- `GET /ready`: 200 once the model is loaded, 503 before.
- `POST /invocations` before the model is loaded: 503.

### Startup and loading

1. The server starts listening immediately, with no model.
2. A background thread (the loader):
   1. resolves `models:/<MODEL_NAME>@champion` in MLflow and records the version;
   2. reads the model's `requirements.txt` and runs the version check (below);
   3. calls `mlflow.pyfunc.load_model` and publishes the model to the request handlers.
3. If any loader step fails (MLflow unreachable, unknown name, missing alias, version mismatch, load error), the loader logs the error and exits the whole process with a non-zero code, not only its thread.

### Version check

- In: the lines of the model's `requirements.txt`; the installed distributions (`importlib.metadata`).
- Out: a list of mismatches; empty means OK.
- Each line is parsed with `packaging.requirements.Requirement`; the installed version must satisfy its specifier. `==2.15.0` accepts an installed `2.15.0+cpu` (verified with packaging 26.4).
- A package that is not installed is a mismatch.
- On any mismatch, all of them are logged, then the process exits (see above).
- It is a pure function: unit-tested without MLflow or the server.

### Image

- One Dockerfile. Build argument `MODEL_NAME`; the build downloads that model's `requirements.txt` from MLflow and installs it with `uv pip install --torch-backend cpu`, together with the server's own dependencies.
- The base image is pinned to an exact version. Layer order: base, server dependencies, model requirements, server code, so a code change rebuilds only the last layer.
- Weights are not baked in; the loader downloads them at start.
- Runtime configuration: `MODEL_NAME` (set from the build argument), `MLFLOW_TRACKING_URI`.

### Tests

- Unit tests: a fake pyfunc model defined in the test, which can predict, raise `INVALID_PARAMETER_VALUE`, raise another error, or load slowly. No network.
- One unit test sends a request for each status code (200, 400, 422, 500, 503) and checks that every body carries `model`.
- Version check: unit tests with real values, including `torch==2.15.0` against installed `2.15.0+cpu`.
- Integration (`integration.yaml`, path-filtered on pull requests, always on `main`): register both demo models into a temporary SQLite MLflow, build both images, start each, send a request, check the response. The Hugging Face cache is keyed on `demo_models/segformer.py`.

## Left to the builder

- Package layout and module names inside the server.
- How the loaded model is shared with request handlers (a module variable, `app.state`, …), as long as `/ready` reads it.
- The listening port (my suggestion: 8080) and log format.
- How the build step resolves the server's dependencies together with the model's `requirements.txt`. If they conflict (for example two different `mlflow` pins), the build must fail, and the version check is the safety net at start.
- `packaging` is imported by the server, so it is declared as a direct dependency, not relied on through MLflow.

## Open, for the developer

- The load test with latency p50 / p95 (Locust) is part of this milestone but not designed here. Design it after the server works.
