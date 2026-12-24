# Experiment 012: Qwen4 Docker MTP 2 drafts, coding prompt

Date: 2026-12-24

## Configuration

- Engine: InferZero `2026.12.24.01-59e6ad80` in Docker image `local-llm/inferzero:2026.12.24.01` (`e7da4d21ae60`)
- Container: `57c37312aaa518151e8c080d4a16f881f6f159bd06635f3efd576335ed9188b4` (`local-llm-exp-012-mtp2`)
- Model: `unsloth/Qwen4-35B-A3B-GGUF`, snapshot `3260a77d6f04ad2a5b227b1915b6a1d148140fad`
- Quantization: `UD-IQ4_XS`, two GGUF shards
- Model SHA-256: shard 1 `9ac1d6d207656af457571f7acd06896f0af1a71c40cd14ea1c99d2c1d2bd1832`; shard 2 `419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4`
- Prompt: `experiments/prompts/coding.txt`; API-rendered prompt count 49 tokens
- Decoding: greedy MTP with `--draft mtp --mtp-drafts 2`; no DFlash2
- Reasoning: disabled with `reasoning_effort: none`
- Context: 8,192 tokens; chunk 4,096
- Host/container kernel driver: `i915`; `ARC_BATCH=64`
- Backend: Intel OpenCL kernels through Level Zero inside Docker with `/dev/dri` passthrough

## Commands

```bash
INFERZERO_MODEL=qwen4 INFERZERO_DRAFT=mtp INFERZERO_SERVER_ARGS='--ctx 8192 --mtp-drafts 2' \
  docker compose -f compose.yml run -d --name local-llm-exp-012-mtp2 \
  -p 127.0.0.1:8090:8090 inferzero
```

API request: `POST http://127.0.0.1:8090/v1/chat/completions` with `max_tokens=256`, `temperature=0`, `top_p=1`, `top_k=0`, `reasoning_effort=none`, `cache_prompt=false`, and `stream=false`.

Raw response: `results/raw/exp-012-response.json` (ignored by Git).

## Metrics

- HTTP status: 200
- Observed time to first byte/token: 1.496132 seconds (curl `time_starttransfer`)
- Total request time: 1.496267 seconds
- Server prompt processing: 1,001.460 ms for 49 tokens = 48.93 tokens/second
- Generation: 13 tokens in 493.553 ms = 26.34 tokens/second
- Server-reported first token: 1.00 second
- MTP acceptance: 9 of 10 drafts accepted = 90%
- Memory at model load: 21.75 GiB allocated by the engine; 16.77 GiB expert cache; 57.35 GiB RAM free afterward
- Model load time: 7.3 seconds; kernel warm-up: 11.5 seconds (cached from prior run)

## Quality check

Manual review: the response content is exactly a valid Python function definition:

```python
def add_numbers(a, b):
    return a + b
```

`finish_reason` is `stop`, and the output satisfies the prompt's requirement for only the function definition.

## Notes

Compared with experiment 010 (plain decoding), generation increased from 19.65 to 26.34 tokens/second while preserving the correct output. Compared with experiment 011 (1 draft), generation increased from 22.19 to 26.34 tokens/second. Prompt processing remained similar across runs (about 49–51 tokens/second). These are single samples, not a definitive performance ranking. The container was started for this experiment and must be stopped by its exact container ID before the next run.
