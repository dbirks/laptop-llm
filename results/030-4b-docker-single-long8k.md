# Experiment 030: InferZero 4B Docker single-run baseline, long prompt

Date: 2026-12-25

## Configuration

- Engine: InferZero `2026.12.24.01-59e6ad80` in Docker image `local-llm/inferzero:2026.12.24.01` (`e7da4d21ae60`)
- Container: `4223f828aeef5044abd2ed76fa32dd5ae20083d1aac2059e1385ebb9e4d83962` (`local-llm-exp-030-4b-single`)
- Model: `unsloth/Qwen3.5-4B-MTP-GGUF`, revision `86835bf9949e4d14d6860f7910b1340ad4f271a9`
- Quantization: `Qwen3.5-4B-UD-Q4_K_XL.gguf`
- Model SHA-256: `d2bfbee4de17c74e6308a4dc750be4c2271f92ae2df1e28f5c5afa0dcdb6fccc`
- Prompt: `experiments/prompts/long-context.txt` (15,281 bytes); API-rendered prompt count 2,644 tokens
- Decoding: plain greedy; `SEL_DRAFT=off`; no MTP or DFlash2
- Reasoning: disabled with `reasoning_effort: none`
- Context: 8,192 tokens; chunk 512
- Host/container kernel driver: `i915`; `ARC_BATCH=64`
- Backend: Intel OpenCL kernels through Level Zero inside Docker with `/dev/dri` passthrough

## Commands

```bash
INFERZERO_MODEL=4b INFERZERO_DRAFT=off INFERZERO_SERVER_ARGS='--ctx 8192' \
  docker compose -f compose.yml run -d --name local-llm-exp-030-4b-single \
  -p 127.0.0.1:8091:8090 inferzero
```

API request: `POST http://127.0.0.1:8091/v1/chat/completions` with `max_tokens=256`, `temperature=0`, `top_p=1`, `top_k=0`, `reasoning_effort=none`, `cache_prompt=false`, and `stream=false`.

Raw response: `results/raw/exp-030-response.json` (ignored by Git).

## Metrics

- HTTP status: 200
- Observed time to first byte: 4.370842 seconds (curl `time_starttransfer`); total request time 4.370969 seconds
- Server-reported first token: 2.73 seconds
- Server prompt processing: 2,727.807 ms for 2,644 tokens = 969.277 tokens/second
- Generation: 36 tokens in 1,636.998 ms = 21.991 tokens/second
- MTP acceptance: not applicable (plain decoding)
- Engine allocation at load: 6.88 GiB GPU memory; weights W8 resident
- Container memory: 7.731 GiB after load; 7.932 GiB after the request
- Host RAM: 23 GiB used and 70 GiB available both before and after the request (93 GiB total)
- Model load time: 2.0 seconds; kernel warm-up: 1.4 seconds

## Quality check

The response contains the exact required identifier `LOCAL-PRIVACY-7F3A` followed by one explanatory sentence about deterministic sampling and reproducibility. `finish_reason` is `stop`; manual review found the answer responsive to the prompt.

## Notes

This is the single-run 4B Docker baseline for the subsequent two-container concurrency experiment. It uses the same model, prompt, context, sampling settings, and plain-decoding configuration as the concurrent runs. The container was started for this experiment and was stopped by its exact container ID after the response and resource measurements were preserved.
