# Experiment 027: Qwen4 Docker precise MTP 2 drafts, 16K context, prose prompt

Date: 2026-12-25

## Configuration

- Engine: InferZero `2026.12.24.01-59e6ad80` in Docker image `local-llm/inferzero:2026.12.24.01` (`e7da4d21ae60`)
- Container: `6563e05568ac1b6565fd8e0b3017c09117f8fff7daaa7efafc1d48e4676e6bd6` (`local-llm-exp-027-precise-mtp2-ctx16k-prose`)
- Model: `unsloth/Qwen4-35B-A3B-GGUF`, snapshot `3260a77d6f04ad2a5b227b1915b6a1d148140fad`
- Quantization: `UD-IQ4_XS`, two GGUF shards
- Model SHA-256: shard 1 `9ac1d6d207656af457571f7acd06896f0af1a71c40cd14ea1c99d2c1d2bd1832`; shard 2 `419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4`
- Prompt: `experiments/prompts/prose.txt`; API-rendered prompt count 39 tokens
- Decoding: greedy MTP with `--draft mtp --mtp-drafts 2`; no `--fast` and no DFlash2
- Reasoning: disabled with `reasoning_effort: none`
- Context: 16,384 tokens; chunk 4,096
- Host/container kernel driver: `i915`; `ARC_BATCH=64`
- Backend: Intel OpenCL kernels through Level Zero inside Docker with `/dev/dri` passthrough

## Commands

```bash
INFERZERO_MODEL=qwen4 INFERZERO_DRAFT=mtp INFERZERO_SERVER_ARGS='--ctx 16384 --mtp-drafts 2' \
  docker compose -f compose.yml run -d --name local-llm-exp-027-precise-mtp2-ctx16k-prose \
  -p 127.0.0.1:8090:8090 inferzero
```

API request: `POST http://127.0.0.1:8090/v1/chat/completions` with `max_tokens=256`, `temperature=0`, `top_p=1`, `top_k=0`, `reasoning_effort=none`, `cache_prompt=false`, and `stream=false`.

Raw response: `results/raw/exp-027-response.json` (ignored by Git).

## Metrics

- HTTP status: 200
- Total request time: 3.829363 seconds; the non-streaming JSON response did not expose a `time_starttransfer` header
- Server prompt processing: 1,005.289 ms for 39 tokens = 38.795 tokens/second
- Generation: 68 tokens in 2,816.418 ms = 24.144 tokens/second
- Server-reported first token: 1.01 seconds
- Memory at model load: 21.86 GiB allocated by the engine; 16.77 GiB expert cache; 56.89 GiB RAM free afterward
- Model load time: 6.9 seconds; cached kernels were reused
- MTP acceptance: 39 of 56 drafts accepted = 69.64%

## Quality check

Manual review: the response is a coherent, correct three-sentence explanation of local inference and privacy. It satisfies the prompt's exact sentence-count requirement and is identical to experiment 021 in this sample:

> Local inference runs the model directly on your device, so your prompts and data never travel over the internet to a remote server. This means there's no risk of interception during transmission, no storage on third-party infrastructure, and no exposure to a provider's data retention or training policies. Your sensitive information stays entirely within your own hardware and control.

`finish_reason` is `stop`, and the structured response reports 68 completion tokens.

## Notes

Compared with experiment 021 (the same precise MTP 2 prose configuration at 8K context), output and acceptance were identical and generation was similar (24.144 versus 24.211 tokens/second). Prompt processing was somewhat slower in this sample (38.795 versus 39.769 tokens/second). Compared with experiment 026 (fast mode at 16K), precise mode produced the shorter precise-style response at a lower generation speed. These are single short-prompt samples and do not measure long-context behavior. The container was started for this experiment and was stopped by its exact container ID after the log and response were preserved.
