# Compose configuration

`compose.yml` defines three services:

1. **`inferzero`**:
   - pinned InferZero release `2026.12.30.01` (upgraded from `2026.12.24.01`, which was used for the historical benchmark series);
   - `/dev/dri` device passthrough;
   - API bound only to `127.0.0.1:8090` on the host;
   - a bind mount of the ignored `.inferzero/hf-cache/` directory for models, plus a named volume for InferZero state, keeping model weights and caches out of Git;
   - no privileged mode and no automatic restart policy.
2. **`inferzero-proxy`** (`nginx:1.27-alpine`, digest-pinned):
   - internal-only proxy on port `8091` (not published to the host);
   - restricted to `GET /metrics` only (`404` elsewhere) and sets `Host: 127.0.0.1` with empty forwarding headers so Prometheus scrapes pass InferZero's DNS-rebinding protection;
   - uses Docker's embedded DNS resolver (`127.0.0.11`) so recreating `inferzero` does not leave nginx stuck on a stale IP.
3. **`otel-lgtm`** (`grafana/otel-lgtm:0.44.0`, digest-pinned):
   - development/local-testing observability stack exposing Grafana on `127.0.0.1:3000` and Prometheus on `127.0.0.1:9090`;
   - anonymous Grafana access is restricted to read-only `Viewer`;
   - mounts `observability/prometheus.yaml`, `observability/grafana/inferzero-dashboards.yaml`, and `observability/dashboards/inferzero.json` to provision the **InferZero Local LLM** dashboard.

To start only InferZero without observability services, run `docker compose up -d inferzero`.

The default model is the small `4b` catalog model for a future runtime smoke test. Override `INFERZERO_MODEL`, `INFERZERO_MODE`, `INFERZERO_DRAFT`, `INFERZERO_SERVER_ARGS`, and `INFERZERO_OPTIONS` deliberately for an experiment. `INFERZERO_DRAFT=off` disables drafting for plain decoding; `mtp` selects the model's MTP block only; `both` allows automatic drafter selection. `INFERZERO_SERVER_ARGS` can add server options such as `--ctx 8192` or `--mtp-drafts 2`. Do not start multiple 35B MoE models concurrently.

### Qwen4 modes (`INFERZERO_MODE`)

As of InferZero `2026.12.25.01+`, the legacy `--fast` / `--precise` flags were replaced by `MODE` / `--mode`:

| Mode | Prompt speed | Accuracy (KL vs f32) | KV cache & session cache |
|---|---|---|---|
| `fast` | ~1.7x faster prompts | Less exact on markdown & code (KL up to ~0.05) | Faster, experimental quality trade-off |
| `balanced` *(default)* | Baseline | KL under 0.015 | int8 KV cache (~0.6 GiB less at 64K than f16); keeps saved conversations & system prompts |
| `precise` | Baseline | Closest to full precision | f16 KV cache, higher memory; no saved conversations |

> **Metric note:** InferZero does not export MoE expert counts or expert-cache hit/miss rates via Prometheus `/metrics`. Inspect them live in logs with `docker compose logs -f inferzero | grep experts`.

## Validation performed

- A minimal container using the existing Debian image successfully read `/dev/dri/card1` and `/dev/dri/renderD128` after `--device=/dev/dri:/dev/dri` passthrough.
- The pinned image `local-llm/inferzero:2026.12.24.01` was built successfully (`e7da4d21ae60`).
- A 4B container smoke test succeeded: the health endpoint returned `status=ok`, Intel OpenCL kernels compiled through Level Zero, and the chat API returned HTTP 200. Metrics and the quality-check limitation are recorded in `results/008-docker-4b-smoke.md`.
- The smoke-test container was stopped by its exact container ID after the test. The Dockerfile installs packages inside the image only; no host packages or drivers were changed.
- The Qwen4 UD-IQ4_XS model and image projector were downloaded and integrity-checked; see `results/009-qwen4-download-success.md`. Qwen4 Docker experiments, precision/MTP/context/DFlash2 comparisons, a long-prompt run, and safe 4B concurrency checks are recorded in `results/010`–`results/031`; see the [final report](final-report.md).

## Safety and troubleshooting

If Level Zero initialization fails, do not enable privileged mode or change host drivers blindly. Record the exact error and investigate safely first. The official Compose file suggests `ipc: host` before privileged mode, but this configuration intentionally does not enable either.
