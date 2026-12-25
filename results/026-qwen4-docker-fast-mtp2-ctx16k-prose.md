# Experiment 026: Qwen4 Docker fast MTP 2 drafts, 16K context, prose prompt

Date: 2026-12-25

## Configuration

- Engine: InferZero `2026.12.24.01-59e6ad80` in Docker image `local-llm/inferzero:2026.12.24.01` (`e7da4d21ae60`)
- Container: `5cb8a8dbc3248c057388ff24f06fa13e9a821b4a88acd9210cc968954bb83f11` (`local-llm-exp-026-fast-mtp2-ctx16k-prose`)
- Model: `unsloth/Qwen4-35B-A3B-GGUF`, snapshot `3260a77d6f04ad2a5b227b1915b6a1d148140fad`
- Quantization: `UD-IQ4_XS`, two GGUF shards
- Model SHA-256: shard 1 `9ac1d6d207656af457571f7acd06896f0af1a71c40cd14ea1c99d2c1d2bd1832`; shard 2 `419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4`
- Prompt: `experiments/prompts/prose.txt`; API-rendered prompt count 39 tokens
- Decoding: greedy MTP with `--draft mtp --mtp-drafts 2 --fast`; no DFlash2
- Reasoning: disabled with `reasoning_effort: none`
- Context: 16,384 tokens; chunk 4,096
- Host/container kernel driver: `i915`; `ARC_BATCH=64`
- Backend: Intel OpenCL kernels through Level Zero inside Docker with `/dev/dri` passthrough

## Commands

```bash
INFERZERO_MODEL=qwen4 INFERZERO_DRAFT=mtp INFERZERO_SERVER_ARGS='--ctx 16384 --mtp-drafts 2 --fast' \
  docker compose -f compose.yml run -d --name local-llm-exp-026-fast-mtp2-ctx16k-prose \
  -p 127.0.0.1:8090:8090 inferzero
```

API request: `POST http://127.0.0.1:8090/v1/chat/completions` with `max_tokens=256`, `temperature=0`, `top_p=1`, `top_k=0`, `reasoning_effort=none`, `cache_prompt=false`, and `stream=false`.

Raw response: `results/raw/exp-026-response.json` (ignored by Git).

## Metrics

- HTTP status: 200
- Total request time: 3.953095 seconds; the non-streaming JSON response did not expose a `time_starttransfer` header
- Server prompt processing: 692.937 ms for 39 tokens = 56.282 tokens/second
- Generation: 90 tokens in 3,252.963 ms = 27.667 tokens/second
- Server-reported first token: 0.69 seconds
- Memory at model load: 21.60 GiB allocated by the engine; 16.77 GiB expert cache; 57.11 GiB RAM free afterward
- Model load time: 6.8 seconds; cached kernels were reused
- MTP acceptance: 44 of 79 drafts accepted = 55.70%; the server also reported 3 steps without drafts

## Quality check

Manual review: the response is a coherent, correct three-sentence explanation of local inference and privacy. It satisfies the prompt's exact sentence-count requirement and is identical to experiment 020 in this sample:

> Local inference runs the AI model directly on your device rather than sending your data to remote servers, meaning your prompts, documents, and personal information never leave your hardware. This eliminates the risk of interception during transmission, unauthorized server-side storage, or exposure through third-party data breaches. As a result, you maintain full control over your sensitive inputs—such as medical details, financial records, or proprietary code—without relying on external privacy policies or security practices.

`finish_reason` is `stop`, and the structured response reports 90 completion tokens.

## Notes

Compared with experiment 020 (the same fast MTP 2 prose configuration at 8K context), generation was unchanged at approximately 27.7 tokens/second, prompt processing and acceptance were effectively identical, and the output was identical. Allocated engine memory increased slightly from 21.50 to 21.60 GiB. This short prompt does not exercise long-context behavior, but it provides a controlled context-size plateau for this configuration. The container was started for this experiment and was stopped by its exact container ID after the log and response were preserved.
