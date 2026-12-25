# Experiment 031: InferZero 4B Docker two-container concurrency test

Date: 2026-12-25

## Configuration

- Engine: InferZero `2026.12.24.01-59e6ad80` in Docker image `local-llm/inferzero:2026.12.24.01` (`e7da4d21ae60`)
- Containers:
  - A: `6b41dc183284a7da824c7b4ccb083af2232a6f40e4e2d03c548519f500fdac96` (`local-llm-exp-031-4b-a`), API port 8091
  - B: `a2de6e951b6a9b264c612033d64852d6584b6c5b5bd41b744c96f8259567dbe5` (`local-llm-exp-031-4b-b`), API port 8092
- Model for both: `unsloth/Qwen3.5-4B-MTP-GGUF`, revision `86835bf9949e4d14d6860f7910b1340ad4f271a9`
- Quantization for both: `Qwen3.5-4B-UD-Q4_K_XL.gguf`
- Model SHA-256 for both: `d2bfbee4de17c74e6308a4dc750be4c2271f92ae2df1e28f5c5afa0dcdb6fccc`
- Prompt for both: `experiments/prompts/long-context.txt` (15,281 bytes); API-rendered prompt count 2,644 tokens each
- Decoding for both: plain greedy; `SEL_DRAFT=off`; no MTP or DFlash2
- Reasoning for both: disabled with `reasoning_effort: none`
- Context for both: 8,192 tokens; chunk 512
- Host/container kernel driver: `i915`; `ARC_BATCH=64`
- Backend for both: Intel OpenCL kernels through Level Zero inside Docker with `/dev/dri` passthrough

## Commands

```bash
INFERZERO_MODEL=4b INFERZERO_DRAFT=off INFERZERO_SERVER_ARGS='--ctx 8192' \
  docker compose -f compose.yml run -d --name local-llm-exp-031-4b-a \
  -p 127.0.0.1:8091:8090 inferzero

INFERZERO_MODEL=4b INFERZERO_DRAFT=off INFERZERO_SERVER_ARGS='--ctx 8192' \
  docker compose -f compose.yml run -d --name local-llm-exp-031-4b-b \
  -p 127.0.0.1:8092:8090 inferzero
```

Both API requests were `POST /v1/chat/completions` with `max_tokens=256`, `temperature=0`, `top_p=1`, `top_k=0`, `reasoning_effort=none`, `cache_prompt=false`, and `stream=false`, sent concurrently to ports 8091 and 8092.

Raw responses: `results/raw/exp-031-a-response.json` and `results/raw/exp-031-b-response.json` (ignored by Git).

## Metrics

| Metric | Container A | Container B |
|---|---:|---:|
| HTTP status | 200 | 200 |
| Observed time to first byte (curl) | 10.059420 s | 10.063193 s |
| Total request time (curl) | 10.059633 s | 10.063267 s |
| Server-reported first token | 6.60 s | 6.61 s |
| Prompt processing | 6,598.068 ms / 2,644 tokens = 400.723 tok/s | 6,601.688 ms / 2,644 tokens = 400.504 tok/s |
| Generation | 3,455.950 ms / 36 tokens = 10.417 tok/s | 3,454.997 ms / 36 tokens = 10.420 tok/s |
| MTP acceptance | Not applicable (plain decoding) | Not applicable (plain decoding) |
| Engine allocation at load | 6.88 GiB GPU memory; W8 resident | 6.88 GiB GPU memory; W8 resident |
| Container memory after load | 7.709 GiB | 7.711 GiB |
| Container memory after request | 7.913 GiB | 7.913 GiB |
| Model load time | 2.4 s | 2.5 s |

## Resource measurements and safety compliance

- Host RAM before the pair: 30 GiB used, 62 GiB available of 93 GiB.
- During the requests, sampled host memory remained at 30–31 GiB used and 62 GiB available; container CPU samples were approximately 100% for each active container, and container memory rose to approximately 7.91 GiB each.
- After the requests, host RAM was 31 GiB used and 62 GiB available; each container reported 7.913 GiB memory.
- Combined post-request container memory was approximately 15.83 GiB, compared with 7.932 GiB for the single-container baseline in experiment 030.
- Only two smaller 4B containers were run concurrently. No 35B MoE models ran concurrently, no four-run test was attempted, and no driver, GRUB, package, or existing-service changes were made.
- Both containers were started for this experiment and were stopped by their exact container IDs after responses and resource measurements were preserved.

## Quality check

Both responses contained the exact required identifier `LOCAL-PRIVACY-7F3A` followed by one explanatory sentence about deterministic sampling and reproducibility. Both had `finish_reason=stop`; manual review found both answers responsive to the prompt.

## Notes and comparison with experiment 030

The single 4B baseline processed the same prompt at 969.277 tokens/second and generated at 21.991 tokens/second, with a server-reported first token of 2.73 seconds. With two containers running concurrently, each run processed at approximately 400.6 tokens/second and generated at approximately 10.42 tokens/second, with first tokens at approximately 6.60 seconds. Thus, concurrent execution reduced per-run throughput substantially while preserving correct output. These are single samples on a shared iGPU and do not establish a general concurrency capacity or a universal performance ranking. The experiment documents safe two-container 4B concurrency only; it does not authorize or demonstrate 35B MoE concurrency.
