# AGENTS.md

Repository guide and operational guardrails for coding agents working in `laptop-llm`.

## Repository contents

- `compose.yaml`: Defines `inferzero`, `inferzero-proxy`, and `otel-lgtm` services plus `inferzero-state` and `lgtm-data` volumes. Uses `env_file` (`.env`, `required: false`) directly on `inferzero` with no `INFERZERO_*` indirection.
- `.env.example`: Template using InferZero's real environment variable names (`MODEL`, `MODE`, `SEL_DRAFT`, `SERVER_ARGS`, `OPTIONS`). All variables are optional.
- `docker/`:
  - `Dockerfile`: Ubuntu 24.04 image with Kobuk Intel OpenCL/Level Zero runtime, `ffmpeg`, `pciutils`, `HF_HUB_CACHE=/root/.cache/huggingface`, and pinned `INFERZERO_RELEASE=2026.12.30.01`.
  - `entrypoint.sh`: Launches `zero-launcher.sh` with `MODEL`, `MODE`, `OPTIONS`, `SERVER_ARGS`, and `gpu_hang.txt` exit handling.
  - `NOTICE`: Required Apache 2.0 §4 attribution for the adapted InferZero files (companion to root `LICENSE`).
- `observability/`:
  - `nginx.conf`: Internal-only read-only proxy restricted to `GET /metrics` (`404` elsewhere), rewriting `Host: 127.0.0.1` and resolving `inferzero` dynamically via Docker DNS `127.0.0.11`.
  - `prometheus.yaml`: Scrape config for `inferzero-proxy:8091/metrics` (`15s` interval, native histograms enabled).
  - `grafana/inferzero-dashboards.yaml`: Grafana file provisioning provider.
  - `dashboards/inferzero.json`: Provisioned **InferZero Local LLM** dashboard (`uid: inferzero-local`, `editable: false`).
- `experiments/`: Fixed benchmark prompts (`coding.txt`, `prose.txt`, `long-context.txt`), protocol, and `instrument_llamacpp.py`.
- `results/`: Historical experiment logs (`000`–`031`), `baseline-summary.md`, and result schema. Do not rewrite historical experiment records unless explicitly asked.
- `LICENSE`: Apache License 2.0 at repo root.
- Ignored (never commit): `.env`, `.inferzero/` (~35 GB model cache), `.pi/`, `results/raw/`, model weights, logs, credentials.

## Safety rules

- **Do not** change the host `i915`/`xe` kernel driver or GRUB configuration without explicit user approval.
- **Do not** enable `privileged: true` or `ipc: host` in `compose.yaml` to mask GPU init errors without approval.
- **Do not** run multiple 35B MoE containers concurrently on shared integrated GPU memory.
- **Do not** use `pkill`, `killall`, or broad kill commands; stop only containers/processes you started by exact container ID, Compose service name, or PID.
- **Do not** install host system packages or stop unrelated services without approval.
- Keep all published host ports bound to `127.0.0.1` (`8090`, `3000`, `9090`).
- Keep anonymous Grafana access set to `Viewer` (never `Admin`; `grafana/otel-lgtm` defaults to `Admin` if `GF_AUTH_ANONYMOUS_ORG_ROLE` is unset).

## Repo gotchas & learned behavior

- **Git uses SHA-256 object format:** `origin` is `git@github.com:dbirks/laptop-llm.git` (64-char SHAs, SSH-signed new commits). Older short SHAs cited in `results/` refer to pre-migration SHA-1 commits.
- **InferZero `2026.12.25.01+` mode flag:** Legacy `--fast` / `--precise` flags were removed. Always use `MODE=fast|balanced|precise` (or `--mode`).
- **DNS-rebinding protection (`403`):** InferZero rejects requests whose `Host` header is a hostname (including Docker service names like `inferzero:8090`). Only `inferzero-proxy` talks to `inferzero` over DNS by setting `Host: 127.0.0.1` and blanking `X-Forwarded-For` / `X-Real-IP`.
- **Dynamic DNS in nginx:** Keep `resolver 127.0.0.11 valid=30s ipv6=off;` + variable `proxy_pass` in `observability/nginx.conf`. Without it, recreating `inferzero` breaks Prometheus scrapes until `inferzero-proxy` is manually restarted.
- **No expert metrics on `/metrics`:** InferZero emits 21 Prometheus series; MoE expert counts and cache hit/miss stats are log-only (`expert_stats()`). Check live via `docker compose logs -f inferzero | grep experts`.
- **Prometheus label quirks in `/metrics`:**
  - InferZero emits both the alias (`qwen4-35b-a3b`) and the shard filename (`Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002`) as `model_name` labels, plus empty `model_name=""` gauges at startup. Filter `{job="inferzero",model_name!=""}` and gate legends on `and on (model_name) (sum by (model_name) (inferzero:prompt_tokens_total{job="inferzero"}) > 0)`.
  - `inferzero:prompt_tokens_total` includes **aborted** requests, whereas `request_prompt_tokens_sum` / `request_prefill_time_seconds_sum` track completed requests only (and include cached prompt tokens on prefix-cache hits).
- **Warmup timing:** `/health` can return `200` while lazy kernel compilation or PLE/expert warmup is still in progress on the first request. Inspect `curl -s http://127.0.0.1:8090/props` for `loading.status`.
- **HTTP probes:** `/stats`, `/slots`, `/info`, and `/api/stats` return `404` on InferZero; supported inspection endpoints are `/health`, `/props`, `/metrics`, and `/v1/models`.
- **Dashboard edits:** Grafana polls provisioned JSON files every few seconds; verify with `python3 -m json.tool` and check visually (e.g. `pnpx @playwright/cli`) after layout or PromQL edits. Keep `editable: false` on provisioned dashboards so UI tweaks don't silently diverge from Git.
- **License compliance:** Keep `docker/NOTICE` alongside root `LICENSE` (Apache 2.0 §4).

## Quick verification commands

```bash
# Validate Compose & dashboard JSON
docker compose config --quiet
python3 -m json.tool observability/dashboards/inferzero.json > /dev/null

# Check health, model info, and Prometheus scrape target
curl -fsS http://127.0.0.1:8090/health
curl -fsS http://127.0.0.1:8090/props
curl -fsS http://127.0.0.1:9090/api/v1/targets

# Confirm anonymous Grafana is read-only Viewer (403 on admin, 200 on dashboard)
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:3000/api/admin/settings
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:3000/api/dashboards/uid/inferzero-local

# Exercise the live server via pi
pi -p --no-session --no-tools --provider local --model qwen4-35b-a3b "Reply with exactly: ok"
```

When changing only `observability/`, recreate `inferzero-proxy` / `otel-lgtm` with `--no-deps --force-recreate` to avoid unloading the warm model from `inferzero`.
