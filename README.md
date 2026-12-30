# local-llm

Reproducible local-inference experiments and observability stack for an Intel Core Ultra 7 165H / Intel Arc Meteor Lake system.

## Status

- Benchmark series: completed through the documented plateau and safe 4B concurrency checks. See the [final report](docs/final-report.md).
- Observability stack: `compose.yml` includes a localhost-only Grafana/Prometheus stack (`grafana/otel-lgtm`) and read-only nginx metrics proxy (`observability/`).

## Quick start

```bash
# Run InferZero only (InferZero 2026.12.30.01 uses --mode fast|balanced|precise)
INFERZERO_MODEL=qwen4 INFERZERO_MODE=balanced INFERZERO_DRAFT=mtp \
INFERZERO_SERVER_ARGS='--ctx 8192 --mtp-drafts 2' \
  docker compose up -d inferzero

# Or start InferZero plus Grafana (http://127.0.0.1:3000) and Prometheus (http://127.0.0.1:9090)
INFERZERO_MODEL=qwen4 INFERZERO_MODE=balanced INFERZERO_DRAFT=mtp \
INFERZERO_SERVER_ARGS='--ctx 8192 --mtp-drafts 2' \
  docker compose up -d
```

For Qwen4 mode trade-offs (`INFERZERO_MODE=fast|balanced|precise`), see [docs/compose.md](docs/compose.md).

Grafana is provisioned with the **InferZero Local LLM** dashboard at `http://127.0.0.1:3000/d/inferzero-local/inferzero-local-llm` with read-only anonymous `Viewer` access on loopback.

## Repository contents

- `compose.yml` and `docker/`: pinned InferZero Docker configuration and local observability services.
- `observability/`: nginx `/metrics` proxy, Prometheus scrape config, and provisioned Grafana dashboard.
- `experiments/prompts/`: fixed coding, prose, and long-context prompts.
- `results/`: iteration records, baseline summary, and result protocol; raw responses remain ignored.
- `docs/compose.md`: Docker Compose and observability setup details.
- `docs/hardware.md`: reference host hardware and driver inventory.
- `docs/research.md`: official, developer-reported, independent, and local evidence.
- `docs/final-report.md`: benchmark summary and recommended configuration.

Model weights, caches, credentials, recordings, and large raw logs are excluded by `.gitignore`.

## Safety

Do not change the `i915`/`xe` driver or GRUB configuration without verifying recovery steps. Avoid running multiple 35B MoE models concurrently on shared integrated GPU memory. Never use broad kill commands (`pkill`, `killall`); stop only containers you started by exact container ID or Compose service name.
