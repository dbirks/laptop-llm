# Experiment 011: Qwen4 Docker MTP 1 draft, coding prompt

Date: 2026-12-24

## Configuration

- Engine: InferZero `2026.12.24.01-59e6ad80` in Docker image `local-llm/inferzero:2026.12.24.01` (`e7da4d21ae60`)
- Container: `af15cb1aaf045d7e5f9d24cc34ce5714c25d4a87de47d3c1046289564f34080c` (`local-llm-exp-011-mtp1`)
- Model: `unsloth/Qwen4-35B-A3B-GGUF`, snapshot `3260a77d6f04ad2a5b227b1915b6a1d148140fad`
- Quantization: `UD-IQ4_XS`, two GGUF shards
- Model SHA-256: shard 1 `9ac1d6d207656af457571f7acd06896f0af1a71c40cd14ea1c99d2c1d2bd1832`; shard 2 `419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4`
- Prompt: `experiments/prompts/coding.txt`; API-rendered prompt count 49 tokens
- Decoding: greedy MTP with `--draft mtp --mtp-drafts 1`; no DFlash2
- Reasoning: disabled with `reasoning_effort: none`
- Context: 8,192 tokens; chunk 4,096
- Host/container kernel driver: `i915`; `ARC_BATCH=64`
- Backend: Intel OpenCL kernels through Level Zero inside Docker with `/dev/dri` passthrough

## Commands

```bash
INFERZERO_MODEL=qwen4 INFERZERO_DRAFT=mtp INFERZERO_SERVER_ARGS='--ctx 8192 --mtp-drafts 1' \
  docker compose -f compose.yml run -d --name local-llm-exp-011-mtp1 \
  -p 127.0.0.1:8090:8090 inferzero
```

API request: `POST http://127.0.0.1:8090/v1/chat/completions` with `max_tokens=256`, `temperature=0`, `top_p=1`, `top_k=0`, `reasoning_effort=none`, `cache_prompt=false`, and `stream=false`.

Raw response: `results/raw/exp-011-response.json` (ignored by Git).

## Metrics

- HTTP status: 200
- Observed time to first byte/token: 1.585861 seconds (curl `time_starttransfer`)
- Total request time: 1.586026 seconds
- Server prompt processing: 998.965 ms for 49 tokens = 49.05 tokens/second
- Generation: 13 tokens in 585.805 ms = 22.19 tokens/second
- Server-reported first token: 1.00 second
- MTP acceptance: 7 of 7 drafts accepted = 100%
- Memory at model load: 21.75 GiB allocated by the engine; 16.77 GiB expert cache; 58.02 GiB RAM free afterward
- Model load time: 8.1 seconds; kernel warm-up: 167.1 seconds

## Quality check

Manual review: the response content is exactly a valid Python function definition:

```python
def add_numbers(a, b):
    return a + b
```

`finish_reason` is `stop`, and the output satisfies the prompt's requirement for only the function definition.

## Notes

Compared with experiment 010 (plain decoding), generation increased from 19.65 to 22.19 tokens/second while preserving the correct output. Prompt processing was slightly slower in this run (49.05 versus 51.21 tokens/second), so this is one sample rather than a definitive performance ranking. The container was started for this experiment and must be stopped by its exact container ID before the next run.
