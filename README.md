# laptop-llm

Run **Qwen4-35B-A3B** (and smaller catalog models) locally on an Intel Arc Meteor Lake integrated GPU with **InferZero `2026.12.30.01`**, Docker Compose, and a localhost Grafana/Prometheus dashboard.

## Quick start

```bash
cp .env.example .env   # optional — omit to start the smaller 4b default
docker compose up -d
```

- **OpenAI-compatible API:** `http://127.0.0.1:8090/v1`
- **Health check:** `http://127.0.0.1:8090/health`
- **Grafana dashboard:** `http://127.0.0.1:3000/d/inferzero-local/inferzero-local-llm` (read-only anonymous `Viewer`)
- **Prometheus:** `http://127.0.0.1:9090`

To start only the inference server without Grafana/Prometheus:

```bash
docker compose up -d inferzero
```

Send a quick test request:

```bash
curl http://127.0.0.1:8090/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"model":"qwen4-35b-a3b","messages":[{"role":"user","content":"Say hello in one sentence."}],"max_tokens":64}'
```

> **First run:** InferZero downloads model weights into `.inferzero/hf-cache/` and compiles GPU kernels once. Initial warmup can take 1–3 minutes before the first reply; subsequent starts reuse the cached kernels and expert file.

## Table of contents

- [Quick start](#quick-start)
- [Model & memory usage](#model--memory-usage)
- [Configuration (`.env`)](#configuration-env)
- [Observability (Grafana & Prometheus)](#observability-grafana--prometheus)
- [Deep dives](#deep-dives)

## Model & memory usage

The default `.env.example` runs **`unsloth/Qwen4-35B-A3B-GGUF` (`UD-IQ4_XS`)**, a 35B Mixture-of-Experts model (3B active parameters, 256 experts with 8 active per token, vision projector included).

### Disk & RAM footprint

| Component | Size | Notes |
|---|---:|---|
| Model shards (2 × GGUF) | 32.04 GB decimal (~29.84 GiB) | `UD-IQ4_XS` in `.inferzero/hf-cache/` |
| Vision projector (`mmproj-BF16.gguf`) | 0.90 GB (~0.84 GiB) | Optional multimodal encoder |
| Expert cache file | ~16.77 GiB | Built on first load in the `inferzero-state` volume |

On the reference 93 GiB RAM laptop with `MODE=balanced` and `--ctx 1048576` (1M context), InferZero `/props` reports:

- **Engine GPU allocation:** **35.58 GiB** total (`19.74 GiB` weights, `13.69 GiB` KV/context reserve, `1.61 GiB` buffers, `0.33 GiB` MTP drafter, `0.21 GiB` encoders)
- **GPU share limit computed at load:** `60.50 GiB` (dynamically capped to leave headroom for Linux)

### About the integrated GPU

This targets **Intel Arc Meteor Lake-P integrated graphics** (`PCI 8086:7d55`, Xe-LPG). Unlike a discrete GPU, the iGPU has **no dedicated VRAM** — it shares system RAM with the OS through the `i915` or `xe` Linux kernel driver and executes via Level Zero / OpenCL.

- With **93 GiB RAM**, the host comfortably fits `Qwen4-35B-A3B`, 100% of its expert cache, and a large context window without swapping.
- On **32–64 GiB systems**, lower `--ctx` (for example `--ctx 8192` or `--ctx 32768`) or switch `MODEL=4b` (`Qwen3.5-4B-MTP-GGUF`, ~8 GiB container RAM).
- Avoid running multiple 35B MoE containers at the same time on shared iGPU memory.

## Configuration (`.env`)

`compose.yaml` reads `.env` directly via `env_file` (with `required: false`). **No variable is strictly required** — with no `.env` file, InferZero boots the small `4b` catalog model on `127.0.0.1:8090`.

| Variable | Example | Purpose |
|---|---|---|
| `MODEL` | `qwen4` | InferZero catalog key (`qwen4`, `4b`, etc.) or path to a `.gguf` inside the container |
| `MODE` | `balanced` | Qwen4 / Flash Next quality-vs-speed mode: `fast`, `balanced`, or `precise` |
| `SEL_DRAFT` | `mtp` | Speculative drafter: `off`, `mtp`, or `both` |
| `SERVER_ARGS` | `--ctx 8192 --mtp-drafts 2` | Extra flags passed directly to the server |
| `OPTIONS` | `copy_draft,xcpu=off` | Optional comma-separated engine option overrides |

## Observability (Grafana & Prometheus)

`compose.yaml` bundles a localhost-only `grafana/otel-lgtm` stack and a tiny read-only `nginx` proxy:

- **Why the proxy exists:** InferZero blocks non-IP `Host` headers (`403` DNS-rebinding protection). `inferzero-proxy` is internal-only (`expose: 8091`), allows only `GET /metrics` (`404` elsewhere), rewrites `Host: 127.0.0.1`, and uses Docker's embedded DNS (`127.0.0.11`) so recreating `inferzero` does not break scrapes.
- **Dashboard panels:** Top KPI cards (**Prefill**, **Decode**, **MTP %**, **Cache hit**, **Running**, **GPU mem**), completed-request prefill & decode speed charts, draft acceptance & prefix-cache hit rate, avg throughput (incl. idle), TTFT/TPOT/E2E latencies (p50/p95), KV cache usage, GPU memory over time, queue depth, tokens/request (p95), and finished requests by reason.
- **Access:** Loopback only (`127.0.0.1:3000` and `127.0.0.1:9090`); anonymous Grafana access is restricted to read-only `Viewer`.

> **Expert stats note:** InferZero does not export MoE expert counts or expert-cache hit/miss rates via Prometheus `/metrics`. Inspect them live in container logs:
>
> ```bash
> docker compose logs -f inferzero | grep experts
> ```

## Deep dives

<details>
<summary><strong>Qwen4 modes (<code>fast</code> / <code>balanced</code> / <code>precise</code>)</strong></summary>

| Mode | Prompt speed | Accuracy (KL vs f32) | KV & session cache |
|---|---|---|---|
| `fast` | ~1.7× faster prompts | Less exact on markdown & code (KL up to ~0.05) | Experimental quality trade-off |
| `balanced` *(default)* | Baseline | KL under 0.015 | `int8` KV cache (~0.6 GiB less at 64K than `f16`); keeps saved conversations & system prompts |
| `precise` | Baseline | Closest to full precision | `f16` KV cache, higher memory; no saved conversations |

Use `balanced` for coding agents and general chat. Switch to `fast` if prompt ingestion speed matters more than precision.

</details>

<details>
<summary><strong>Reference host hardware & runtime specs</strong></summary>

- **OS:** Arch Linux, kernel `7.3.8-arch1-1`, x86_64 (`glibc 2.44`)
- **CPU:** Intel Core Ultra 7 165H (16 cores / 22 threads)
- **GPU:** Intel Meteor Lake-P Arc Graphics (`8086:7d55`), `i915` kernel driver (`xe` also present), Mesa `26.3.1` / Vulkan 1.4.363
- **Memory:** 93 GiB RAM, 4 GiB swap
- **Device nodes:** `/dev/dri/card1` and `/dev/dri/renderD128`
- **Container runtime:** Docker `29.10.1`, Compose `5.8.1`
- **Other local runtimes checked:** `llama-server` `10068` (Vulkan), Ollama client `0.40.21`

</details>

<details>
<summary><strong>Historical benchmark summary</strong></summary>

Measured on the reference host (`i915`, `unsloth/Qwen4-35B-A3B-GGUF` snapshot `3260a77d6f04ad2a5b227b1915b6a1d148140fad`, greedy decoding, single sample per row) using the fixed prompts in `experiments/prompts/`. Individual records live in `results/`.

| Run | Prompt / ctx | Config | Prompt tok/s | Gen tok/s | TTFT (server) | MTP accept | Check |
|---|---|---|---:|---:|---:|---|---|
| 010 | Coding, 8K | Precise plain | 51.2 | 19.7 | 0.96 s | N/A | Pass |
| 012 | Coding, 8K | Precise MTP 2 | 48.9 | 26.3 | 1.00 s | 90% (9/10) | Pass |
| 013 | Coding, 8K | Precise MTP 3 | 49.0 | 27.2 | 1.00 s | 83.3% (10/12) | Pass |
| 016 | Coding, 8K | Fast MTP 2 | 69.0 | 34.3 | 0.70 s | 90% (9/10) | Pass |
| 019 | Coding, 8K | Fast MTP 3 | 72.4 | 36.9 | 0.66 s | 83.3% (10/12) | Pass |
| 020 | Prose, 8K | Fast MTP 2 | 56.8 | 27.8 | 0.69 s | 55.7% (44/79) | Pass |
| 021 | Prose, 8K | Precise MTP 2 | 39.8 | 24.2 | 0.98 s | 69.6% (39/56) | Pass |
| 023 | Coding, 8K | DFlash2 only | 41.3 | 29.1 | 1.16 s | 78.6% (11/14) | Pass |
| 024 | Coding, 8K | DFlash2 + MTP 3 | 34.9 | 25.4 | 1.37 s | 90% (9/10) | Pass |
| 028 | Long (2,655 tok), 8K | Fast MTP 2 | 467.9 | 27.5 | 5.68 s | 57.9% (22/38) | Pass |

**4B Docker concurrency check** (`results/030`–`031`): a single `4b` container processed the long prompt at `969.3` prompt tok/s / `22.0` gen tok/s (`7.9 GiB` RAM); two concurrent `4b` containers ran at `~400.6` prompt tok/s / `~10.4` gen tok/s each (`7.9 GiB` each, `62 GiB` host RAM free).

*Live sanity check on InferZero `2026.12.30.01` (`MODE=balanced`, `--ctx 1048576 --mtp-drafts 2`, via `pi`, under host load ~7.6):* `102.7` prompt tok/s (1,357 tokens), `12.76` gen tok/s, `90.9%` MTP acceptance (`20/22`), `21.2 s` load time.

*Note:* Earlier runs (`results/010`–`031`) were recorded on InferZero `2026.12.24.01`; host load, context size, and mode all affect throughput, so treat figures as reference points rather than guarantees.

</details>

<details>
<summary><strong>Engine & driver notes</strong></summary>

- **InferZero vs alternatives (as of Dec 30, 2026):**
  - **`llama.cpp` (`b13837`):** SYCL backend explicitly lists Meteor Lake Arc as supported; Vulkan also works out of the box. Best direct A/B baseline using the same GGUF.
  - **`vLLM` Intel XPU (`v0.36.0`):** Validated hardware table targets Arc Pro B-series, not Meteor Lake iGPUs.
  - **`Ollama` (`v0.40.26`):** Uses Intel Vulkan via `llama.cpp` under the hood.
  - **`IPEX-LLM`:** Archived by Intel and no longer maintained; not recommended for new benchmarks.
  - **`OpenVINO GenAI` (`2026.5.1`):** GGUF frontend does not list Qwen4 yet.
- **`i915` vs `xe` kernel driver:** InferZero recommends `xe` on Meteor Lake/Arrow Lake for better throughput (with `ARC_BATCH=64` used as default batching on `i915`). Do not change kernel drivers or GRUB parameters without checking recovery steps.
- **Quantizations & drafters:** Unsloth's Dynamic v3.5 `UD-IQ4_XS` shards match the pinned snapshot hashes (`9ac1d6d2…`, `419b9385…`). `UD-Q4_K_XL` and standalone DFlash2 GGUFs (`MTP/dflash-Qwen4-35B-A3B-*.gguf`) are optional A/B candidates.

</details>

<details>
<summary><strong>Troubleshooting</strong></summary>

- **Health returns `ok`, but first request seems slow:** Lazy kernel compilation, expert-cache fill, and PLE table warmup trigger on load / first request. Check `curl -s http://127.0.0.1:8090/props` for `loading.status` and `docker compose logs -f inferzero`.
- **HTTP `403` mentioning DNS rebinding:** Access InferZero by IP (`http://127.0.0.1:8090`), not by hostname. Reverse proxies must set `Host: 127.0.0.1` and strip `X-Forwarded-For` / `X-Real-IP` (see `observability/nginx.conf`).
- **Level Zero / `/dev/dri` initialization failure:** Record the exact container error before making changes. `compose.yaml` intentionally avoids `privileged: true` and `ipc: host`.
- **Pinned model snapshot SHA-256 checksums (`unsloth/Qwen4-35B-A3B-GGUF`, rev `3260a77d6f04ad2a5b227b1915b6a1d148140fad`):**
  - Shard 1 (`20,516,282,464` B): `9ac1d6d207656af457571f7acd06896f0af1a71c40cd14ea1c99d2c1d2bd1832`
  - Shard 2 (`11,520,258,240` B): `419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4`
  - Projector (`902,822,144` B): `db3ccef727493272bd338ca87a3e186caaf5fe442118de1c561f7e07ac15a70e`

</details>

## License

Apache License 2.0 — see [LICENSE](LICENSE). Adapted InferZero Docker files retain attribution in [docker/NOTICE](docker/NOTICE).
