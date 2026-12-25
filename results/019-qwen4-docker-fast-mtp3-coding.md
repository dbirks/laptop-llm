# Experiment 019: Qwen4 Docker fast mode with MTP 3 drafts, coding prompt

Date: 2026-12-25

## Configuration

- Engine: InferZero `2026.12.24.01-59e6ad80` in Docker image `local-llm/inferzero:2026.12.24.01` (`e7da4d21ae60`)
- Container: `7da5c9b8619194272d9f3c2d0c11f0ca3fd4df81630da7c401e0348968de1d57` (`local-llm-exp-019-fast-mtp3`)
- Model: `unsloth/Qwen4-35B-A3B-GGUF`, snapshot `3260a77d6f04ad2a5b227b1915b6a1d148140fad`
- Quantization: `UD-IQ4_XS`, two GGUF shards
- Model SHA-256: shard 1 `9ac1d6d207656af457571f7acd06896f0af1a71c40cd14ea1c99d2c1d2bd1832`; shard 2 `419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4`
- Prompt: `experiments/prompts/coding.txt`; API-rendered prompt count 48 tokens
- Decoding: greedy MTP with `--draft mtp --mtp-drafts 3 --fast`; no DFlash2
- Reasoning: disabled with `reasoning_effort: none`
- Context: 8,192 tokens; chunk 4,096
- Host/container kernel driver: `i915`; `ARC_BATCH=64`
- Backend: Intel OpenCL kernels through Level Zero inside Docker with `/dev/dri` passthrough

## Commands

```bash
INFERZERO_MODEL=qwen4 INFERZERO_DRAFT=mtp INFERZERO_SERVER_ARGS='--ctx 8192 --mtp-drafts 3 --fast' \
  docker compose -f compose.yml run -d --name local-llm-exp-019-fast-mtp3 \
  -p 127.0.0.1:8090:8090 inferzero
```

API request: `POST http://127.0.0.1:8090/v1/chat/completions` with `max_tokens=256`, `temperature=0`, `top_p=1`, `top_k=0`, `reasoning_effort=none`, `cache_prompt=false`, and `stream=false`.

Raw response: `results/raw/exp-019-response.json` (ignored by Git).

## Metrics

- HTTP status: 200
- Total request time: 1.021975 seconds; the non-streaming JSON response did not expose a `time_starttransfer` header
- Server prompt processing: 662.826 ms for 48 tokens = 72.417 tokens/second
- Generation: 13 tokens in 352.211 ms = 36.910 tokens/second
- Server-reported first token: 0.66 seconds
- Memory at model load: 21.50 GiB allocated by the engine; 16.77 GiB expert cache; 57.65 GiB RAM free afterward
- Model load time: 6.8 seconds; kernel warm-up reused cached kernels for 19.3 seconds
- MTP acceptance: 10 of 12 drafts accepted = 83.33%

## Quality check

Manual review: the response content is exactly a valid Python function definition:

```python
def add_numbers(a, b):
    return a + b
```

`finish_reason` is `stop`, and the output satisfies the prompt's requirement for only the function definition. The structured response reports 13 completion tokens.

## Notes

Within fast mode, generation increased from 21.130 tokens/second with no drafts (experiment 017), to 29.563 with 1 draft (018), 34.271 with 2 drafts (016), and 36.910 with 3 drafts (019). Acceptance was 100%, 90%, and 83.33% respectively, while all four outputs were correct in this single short-prompt sample. Compared with the corresponding precise 3-draft run (experiment 013), fast mode increased generation from 27.17 to 36.91 tokens/second. These results suggest diminishing returns from 2 to 3 drafts in this sample and do not establish a general quality or performance ranking. The container was started for this experiment and was stopped by its exact container ID after the log and response were preserved.
