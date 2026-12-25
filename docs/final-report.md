# Final verified comparison and recommended configuration

Date: 2026-12-25  
Repository: `/home/david/dev/local-llm`  
Host: Intel Core Ultra 7 165H / Intel Arc Meteor Lake `8086:7d55`, 93 GiB RAM, `i915` driver

## Recommendation

**Best verified balanced configuration for the tested fixed prompts:** InferZero `2026.12.24.01-59e6ad80` in Docker image `local-llm/inferzero:2026.12.24.01` (`e7da4d21ae60`), using `unsloth/Qwen4-35B-A3B-GGUF` snapshot `3260a77d6f04ad2a5b227b1915b6a1d148140fad` with `UD-IQ4_XS`, **fast mode with MTP 2 drafts and an 8K context**. Use deterministic API settings: `temperature=0`, `top_p=1`, `top_k=0`, `max_tokens=256`, `reasoning_effort=none`, `cache_prompt=false`, and `stream=false`.

This is a recommendation for the tested fixed prompts, not a universal performance winner. It provides the best balanced measured speed and verified output across the coding and prose checks:

- **Coding (experiment 016):** 68.995 prompt tokens/second, 34.271 generation tokens/second, server-reported TTFT 0.70 seconds, 90.00% MTP acceptance, and the exact valid function definition.
- **Prose (experiment 020):** 56.843 prompt tokens/second, 27.835 generation tokens/second, server-reported TTFT 0.69 seconds, 55.70% MTP acceptance, and a coherent three-sentence answer.
- **Long prompt (experiment 028):** a 2,655-token prompt processed at 467.852 tokens/second, with 27.523 generation tokens/second, server-reported TTFT 5.68 seconds, 57.89% acceptance, and the exact required reference identifier.

If draft acceptance or output stability is more important than speed, **precise MTP 2 drafts** is the quality-oriented alternative: experiment 012 measured 26.34 generation tokens/second with 90% acceptance on coding, and experiment 021 measured 24.211 generation tokens/second with 69.64% acceptance on prose. Fast mode is experimental and has a documented potential quality trade-off; only the fixed checks described here were verified.

## Exact `compose.yml`

The following is the exact contents of `compose.yml` in the repository:

```yaml
services:
  inferzero:
    build:
      context: ./docker
      args:
        # Pinned for reproducibility; override deliberately for an experiment.
        INFERZERO_RELEASE: "2026.12.24.01"
    image: local-llm/inferzero:2026.12.24.01
    init: true
    restart: "no"
    stop_grace_period: 60s
    devices:
      - /dev/dri:/dev/dri
    ports:
      - "127.0.0.1:8090:8090"
    environment:
      MODEL: ${INFERZERO_MODEL:-4b}
      HF_HUB_CACHE: /root/.cache/huggingface
      SEL_DRAFT: ${INFERZERO_DRAFT:-}
      GPUS: "1"
      PORT: "8090"
      SERVER_ARGS: ${INFERZERO_SERVER_ARGS:-}
      OPTIONS: ${INFERZERO_OPTIONS:-}
    volumes:
      # The host cache is ignored by Git and contains the experiment models.
      - ./.inferzero/hf-cache:/root/.cache/huggingface
      - inferzero-state:/root/.inferzero

volumes:
  inferzero-state:
```

## Commands to reproduce

Validate and build the pinned image, then start the recommended configuration:

```bash
docker compose -f compose.yml config --quiet
docker compose -f compose.yml build inferzero

INFERZERO_MODEL=qwen4 INFERZERO_DRAFT=mtp \
INFERZERO_SERVER_ARGS='--ctx 8192 --mtp-drafts 2 --fast' \
  docker compose -f compose.yml up -d inferzero
```

The isolated experiment form used for the recorded runs was:

```bash
INFERZERO_MODEL=qwen4 INFERZERO_DRAFT=mtp \
INFERZERO_SERVER_ARGS='--ctx 8192 --mtp-drafts 2 --fast' \
  docker compose -f compose.yml run -d --name local-llm-recommended \
  -p 127.0.0.1:8090:8090 inferzero
```

Send the fixed coding prompt with the same API settings used in the experiments:

```bash
python3 - <<'PY'
import json
import urllib.request

prompt = open('experiments/prompts/coding.txt').read().strip()
payload = {
    'model': 'Qwen4-35B-A3B-UD-IQ4_XS',
    'messages': [{'role': 'user', 'content': prompt}],
    'max_tokens': 256,
    'temperature': 0,
    'top_p': 1,
    'top_k': 0,
    'reasoning_effort': 'none',
    'cache_prompt': False,
    'stream': False,
}
request = urllib.request.Request(
    'http://127.0.0.1:8090/v1/chat/completions',
    data=json.dumps(payload).encode(),
    headers={'Content-Type': 'application/json'},
)
with urllib.request.urlopen(request, timeout=600) as response:
    print(response.read().decode())
PY
```

Use `experiments/prompts/prose.txt` or `experiments/prompts/long-context.txt` for the other recorded workloads. Stop only the container started for the run, by its exact container ID; do not use `pkill`, `killall`, or a broad kill command.

### Model artifacts

The recommended model is not committed to Git. The tested snapshot and integrity values are:

- Repository: `unsloth/Qwen4-35B-A3B-GGUF`
- Snapshot: `3260a77d6f04ad2a5b227b1915b6a1d148140fad`
- Shard 1: 20,516,282,464 bytes; SHA-256 `9ac1d6d207656af457571f7acd06896f0af1a71c40cd14ea1c99d2c1d2bd1832`
- Shard 2: 11,520,258,240 bytes; SHA-256 `419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4`
- Image projector: 902,822,144 bytes; SHA-256 `db3ccef727493272bd338ca87a3e186caaf5fe442118de1c561f7e07ac15a70e`

The exact download command and artifact record are in `results/009-qwen4-download-success.md`. Provision the pinned snapshot in the ignored `.inferzero/hf-cache/` directory before starting the container. The Dockerfile fetches the pinned InferZero release inside the image; no host driver or GRUB change is required by this configuration.

## Comparable results

All Qwen4 rows below used the same model snapshot and quantization, greedy decoding, `reasoning_effort=none`, `cache_prompt=false`, and `stream=false`. TTFT is server-reported first-token latency unless a curl measurement is explicitly labeled. Each row is a single sample, not a guarantee or a universal ranking.

| Experiment | Prompt / context | Decoding | Prompt tok/s | Generation tok/s | TTFT (s) | Drafting acceptance | Quality check |
|---|---|---|---:|---:|---:|---|---|
| 010 | Coding, 8K | Precise plain | 51.21 | 19.65 | 1.619933 curl; 0.96 server | N/A | Pass: exact function |
| 011 | Coding, 8K | Precise MTP 1 | 49.05 | 22.19 | 1.585861 curl; 1.00 server | 100% (7/7) | Pass |
| 012 | Coding, 8K | Precise MTP 2 | 48.93 | 26.34 | 1.496132 curl; 1.00 server | 90% (9/10) | Pass |
| 013 | Coding, 8K | Precise MTP 3 | 49.01 | 27.17 | 1.479363 curl; 1.00 server | 83.33% (10/12) | Pass |
| 014 | Coding, 16K | Precise plain | 49.52 | 19.60 | 1.654183 curl; 0.99 server | N/A | Pass |
| 015 | Coding, 32K | Precise plain | 49.09 | 19.57 | 1.664104 curl; 1.00 server | N/A | Pass |
| 017 | Coding, 8K | Fast plain | 75.956 | 21.130 | 0.63 server | N/A | Pass |
| 018 | Coding, 8K | Fast MTP 1 | 71.510 | 29.563 | 0.67 server | 100% (7/7) | Pass |
| 016 | Coding, 8K | Fast MTP 2 | 68.995 | 34.271 | 0.70 server | 90% (9/10) | Pass |
| 019 | Coding, 8K | Fast MTP 3 | 72.417 | 36.910 | 0.66 server | 83.33% (10/12) | Pass |
| 020 | Prose, 8K | Fast MTP 2 | 56.843 | 27.835 | 0.69 server | 55.70% (44/79) | Pass: three sentences |
| 021 | Prose, 8K | Precise MTP 2 | 39.769 | 24.211 | 0.98 server | 69.64% (39/56) | Pass: three sentences |
| 025 | Prose, 8K | Fast MTP 3 | 55.583 | 27.671 | 0.70 server | 50.00% (48/96) | Pass: three sentences |
| 026 | Prose, 16K | Fast MTP 2 | 56.282 | 27.667 | 0.69 server | 55.70% (44/79) | Pass: identical to 020 |
| 027 | Prose, 16K | Precise MTP 2 | 38.795 | 24.144 | 1.01 server | 69.64% (39/56) | Pass: identical to 021 |
| 023 | Coding, 8K | DFlash2 only | 41.288 | 29.097 | 1.16 server | DFlash2 78.57% (11/14); MTP 0 steps | Pass |
| 024 | Coding, 8K | DFlash2 + MTP 3 hybrid | 34.939 | 25.395 | 1.37 server | DFlash2 90% (9/10); MTP 0 steps | Pass |
| 028 | Long prompt, 8K | Fast MTP 2 | 467.852 (2,655 tokens) | 27.523 | 5.68 server | 57.89% (22/38) | Pass: exact reference ID |

The coding rows use the same prompt file but have a one-token difference in API-rendered prompt count between the precise and fast runs (49 versus 48 tokens). Prose fast and precise runs also produced different answer lengths (90 versus 68 tokens), so their generation speeds are not perfectly controlled comparisons. These limitations are why this report recommends a balanced configuration rather than declaring a universal winner.

### 4B baselines and concurrency

The earlier host baselines used a 112-token context and a 64-token generation limit. They are useful for engine comparison but are not quality-equivalent to the later Docker runs:

| Engine / run | Prompt | Prompt tok/s | Generation tok/s | TTFT | Quality |
|---|---|---:|---:|---|---|
| InferZero host (original) | Coding | 275.3 | 22.24 | 94.4 ms | Fail: repeated function definition |
| llama.cpp Vulkan host (original) | Coding | 15.9 | 10.7 | Not captured by original wrapper | Fail: truncated thinking trace |
| llama.cpp Vulkan host (reproducible repeat) | Coding | 50.0 | 11.1 | 2.788 s process start; 0.274 s after thinking | Fail: truncated thinking trace |
| InferZero host (original) | Prose | 181.4 | 22.19 | 93.7 ms | Pass: coherent three-sentence answer |
| llama.cpp Vulkan host (original) | Prose | 38.8 | 11.2 | Not captured by original wrapper | Fail: truncated thinking trace |
| llama.cpp Vulkan host (reproducible repeat) | Prose | 39.2 | 11.2 | 2.728 s process start; 0.276 s after thinking | Fail: truncated thinking trace |

The original llama.cpp logs did not include TTFT/RSS instrumentation. The separately labeled reproducible repeats measured maximum RSS of 2.903 GiB for coding and 2.903 GiB for prose. Their exact commands, tracked wrapper source (`experiments/instrument_llamacpp.py`), logs, and metrics are recorded in experiments 004 and 006 and retained under `results/raw/`.

The Docker smoke test in experiment 008 verified Intel Level Zero/OpenCL execution inside the container, with server-reported first-token latency of 0.17 seconds (curl first-byte latency was 1.291158 seconds). Its 64-token limit was consumed by reasoning and it produced empty visible content; it is recorded as a quality failure, not a successful quality benchmark.

For the controlled long-prompt 4B Docker comparison:

| Run | Prompt tok/s | Generation tok/s | TTFT | Memory and resource result | Quality |
|---|---:|---:|---|---|---|
| 030: one 4B container | 969.277 | 21.991 | 4.370842 curl; 2.73 server | 7.932 GiB container memory after request; 70 GiB host RAM available | Pass: exact reference ID |
| 031: two concurrent 4B containers, each | Approximately 400.6 | Approximately 10.42 | 10.059–10.063 curl; 6.60–6.61 server | 7.913 GiB per container after request; 62 GiB host RAM available during the pair | Pass for both: exact reference ID |

The two-container test used only smaller 4B models. It did not run multiple 35B MoE models and did not perform a four-run test. Concurrent execution reduced per-run throughput substantially on the shared iGPU while preserving correct output.

## Expected performance and memory requirements

For similar fixed prompts on this host, the recommended fast-MTP2 configuration has these **measured reference points**, not guaranteed performance:

- Coding: approximately 69 prompt tokens/second, 34 generation tokens/second, and 0.70 seconds server-reported TTFT.
- Prose: approximately 57 prompt tokens/second, 28 generation tokens/second, and 0.69 seconds server-reported TTFT.
- A 2,655-token prompt: approximately 468 prompt tokens/second, 28 generation tokens/second, and 5.68 seconds server-reported TTFT.
- MTP acceptance in the recommended runs was 90% on coding, 55.70% on prose, and 57.89% on the long prompt.

At model load in the recommended runs, InferZero reported **21.50 GiB allocated by the engine** and a **16.77 GiB expert cache**, with approximately **57.6 GiB RAM free afterward** on the 93 GiB host. Across Qwen4 runs, engine allocation varied from 20.39 to 22.30 GiB and expert cache from 16.25 to 16.77 GiB. These are separate engine-reported memory tiers and should not be blindly summed as a hard total. Plan for approximately 22 GiB of engine allocation plus the expert cache and system/other workloads, and monitor actual usage.

The first fast-mode run required a one-time 411.6-second kernel warm-up; subsequent cached model loads were approximately 6.8 seconds. The two GGUF shards total 32,036,540,704 bytes (about 32.04 GB decimal), and the expert cache is approximately 16.8 GiB. Disk availability is dynamic; approximately 83 GiB was available after the DFlash2 download at the recorded checkpoint.

For the 4B Docker runs, the single container used 7.932 GiB after the request and the two-container pair used 7.913 GiB each (about 15.83 GiB combined), with 62 GiB host RAM available during the pair.

## Limitations and safety notes

- Most configurations have only one short-prompt sample. The long-prompt Qwen4 run is also a single sample and does not establish broad long-context quality or performance.
- Fast mode is experimental and InferZero documents a possible KL/quality trade-off. The fixed coding, prose, and reference-ID checks passed, but they are not a comprehensive quality evaluation.
- The host uses `i915`, while InferZero documentation recommends `xe` for better Meteor Lake generation performance. No driver or GRUB change was made, so the possible `xe` benefit remains unverified here.
- Qwen4 is labeled experimental and speed-untuned by the InferZero server. DFlash2-only and hybrid runs did not outperform the recommended MTP configuration in the recorded samples.
- No multiple 35B MoE concurrency test was performed. Only two 4B containers were run concurrently, with resource measurements and exact-container shutdown; no four-run test was attempted.
- Docker `/dev/dri` passthrough and actual Intel Level Zero/OpenCL execution were verified on this host and pinned image. This does not establish compatibility for every Intel Arc system or every driver version.
- vLLM was not prioritized because the stable Intel XPU validation list does not include Meteor Lake iGPUs. NInfer and Infernix were not assumed to be Intel-compatible.
- The GitHub remote is not configured because the owner and repository name require explicit confirmation. This report and the repository are local only; no private repository was created or pushed.
- Model weights, caches, credentials, recordings, `.pi/`, and raw logs are excluded from Git. The audit found no tracked model, cache, credential, or large raw artifacts.
- The early 4B host baselines used a short 112-token context and a 64-token generation limit. The llama.cpp instrumented repeats also ended with truncated thinking. Those results must not be treated as quality-equivalent to the later Docker measurements.

## Requirement-to-evidence checklist

| Goal requirement | Evidence in this repository |
|---|---|
| Local Git repository with reproducible Compose and experiment configurations | `compose.yml`, `docker/Dockerfile`, `docker/entrypoint.sh`, and `experiments/prompts/`; Git history on `main`. |
| Research notes distinguish official, developer-reported, and independent evidence | `docs/research.md` separates official documentation, developer-reported and independent performance evidence, and local checks; sources are listed at the end. |
| Bounded iterations completed or a documented plateau reached | Qwen4 tuning experiments 010–028 (19 experiments), with the plateau decision recorded in `results/029-plateau.md` (commit `236b682`). Experiments 030–031 are subsequent safety/concurrency checks, not additional tuning. |
| Every iteration, including failures, has a results file and corresponding commit | `results/000`–`results/031`, including download failures, the Docker smoke-test quality failure, and the 4B baselines. The audit command below found a commit for every results file. |
| Docker `/dev/dri` and Intel Level Zero/OpenCL compatibility tested and documented | Initial device check in `results/000-compatibility.md`; actual container execution in `results/008-docker-4b-smoke.md`; subsequent Qwen4 container runs in `results/010`–`results/028`. |
| Benchmarks use comparable prompts/settings and include quality checks | Fixed files in `experiments/prompts/`; sampling settings and per-run quality checks are recorded in each `results/` file. The comparison tables above label prompt-count, context, generation-length, and TTFT-source limitations. |
| Final report contains exact Compose file, commands, expected performance, memory requirements, and limitations | This report contains the verbatim `compose.yml`, startup and API commands, measured reference performance, memory figures, and the limitations above. |
| Each iteration has a corresponding commit | Each numbered iteration has exactly one commit in Git history, including `d5cdd27` (Docker smoke), `d4e2cf9` (plain baseline), `f5360c1`/`2e1b831`/`f0d76f5` (MTP depths), `df30d0d`/`8f984d1`/`583a689` (fast depths), `236b682` (plateau), `14a91d3` (single 4B), and `03ba682` (concurrent pair). Metadata and measurement corrections for older setup records and iterations 004, 006, and 011–015 were consolidated into the corresponding iteration commits; original and repeat raw logs are retained. |
| Safety and artifact boundaries | No i915/xe or GRUB change, no host package installation, no existing-service shutdown, no multiple 35B MoE concurrency. Experiment containers were stopped by exact IDs. `.gitignore` excludes `.pi/`, `.inferzero/`, `results/raw/`, model artifacts, credentials, and recordings. |

### Verification commands and audit result

The following checks were run before publishing this report:

```bash
docker compose -f compose.yml config --quiet
INFERZERO_MODEL=qwen4 INFERZERO_DRAFT=mtp \
INFERZERO_SERVER_ARGS='--ctx 8192 --mtp-drafts 2 --fast' \
  docker compose -f compose.yml config --quiet

for f in results/[0-9][0-9][0-9]-*.md; do
  count=$(git log --format=%H -- "$f" | wc -l)
  if [ "$count" -ne 1 ]; then echo "COMMIT COUNT $count: $f"; fi
done

git ls-files '.pi/**' '.inferzero/**' 'results/raw/**'
```

Both Compose validations returned `OK`. The results-file audit found exactly one commit for every numbered results file, and the tracked-artifact audit printed no sensitive or large paths. A semantic field audit found every numbered record contains the required fields or explicit not-applicable/not-reported entries. Metadata and measurement corrections for older setup records and iterations 004, 006, and 011–015 were consolidated into the corresponding iteration commits; original and repeat raw logs are retained. The final report and documentation updates are committed separately from those iteration records.
