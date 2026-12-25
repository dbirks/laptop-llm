# Experiment 028: Qwen4 Docker fast MTP 2 drafts, long prompt, 8K context

Date: 2026-12-25

## Configuration

- Engine: InferZero `2026.12.24.01-59e6ad80` in Docker image `local-llm/inferzero:2026.12.24.01` (`e7da4d21ae60`)
- Container: `128b1dcb26de50abeafa3c816845d3a0c97d9908c1ec71f1e1d11e9447398f3a` (`local-llm-exp-028-fast-mtp2-long8k`)
- Model: `unsloth/Qwen4-35B-A3B-GGUF`, snapshot `3260a77d6f04ad2a5b227b1915b6a1d148140fad`
- Quantization: `UD-IQ4_XS`, two GGUF shards
- Model SHA-256: shard 1 `9ac1d6d207656af457571f7acd06896f0af1a71c40cd14ea1c99d2c1d2bd1832`; shard 2 `419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4`
- Prompt: `experiments/prompts/long-context.txt` (15,281 bytes); API-rendered prompt count 2,655 tokens
- Decoding: greedy MTP with `--draft mtp --mtp-drafts 2 --fast`; no DFlash2
- Reasoning: disabled with `reasoning_effort: none`
- Context: 8,192 tokens; chunk 4,096
- Host/container kernel driver: `i915`; `ARC_BATCH=64`
- Backend: Intel OpenCL kernels through Level Zero inside Docker with `/dev/dri` passthrough

## Commands

```bash
INFERZERO_MODEL=qwen4 INFERZERO_DRAFT=mtp INFERZERO_SERVER_ARGS='--ctx 8192 --mtp-drafts 2 --fast' \
  docker compose -f compose.yml run -d --name local-llm-exp-028-fast-mtp2-long8k \
  -p 127.0.0.1:8090:8090 inferzero
```

API request: `POST http://127.0.0.1:8090/v1/chat/completions` with `max_tokens=256`, `temperature=0`, `top_p=1`, `top_k=0`, `reasoning_effort=none`, `cache_prompt=false`, and `stream=false`.

Raw response: `results/raw/exp-028-response.json` (ignored by Git).

## Metrics

- HTTP status: 200
- Total request time: 7.172910 seconds; the non-streaming JSON response did not expose a `time_starttransfer` header
- Server prompt processing: 5,674.876 ms for 2,655 tokens = 467.852 tokens/second
- Generation: 41 tokens in 1,489.671 ms = 27.523 tokens/second
- Server-reported first token: 5.68 seconds
- Memory at model load: 21.50 GiB allocated by the engine; 16.77 GiB expert cache; 57.22 GiB RAM free afterward
- Model load time: 6.8 seconds; cached kernels were reused
- MTP acceptance: 22 of 38 drafts accepted = 57.89%

## Quality check

The response contains the exact required identifier `LOCAL-PRIVACY-7F3A` and one explanatory sentence about fixed prompts improving reproducibility. `finish_reason` is `stop`, and the structured response reports 41 completion tokens. Manual review found the answer responsive to the prompt.

## Notes

This run exercised actual multi-chunk prompt processing with a 2,655-token prompt rather than only a short prompt. The high prompt-processing rate and 5.68-second first-token latency describe this specific run and must not be compared directly with short-prompt generation speeds as though they were equivalent measurements. The output passed the identifier check, but this single sample does not establish a general quality or performance ranking. The container was started for this experiment and was stopped by its exact container ID after the log and response were preserved.
