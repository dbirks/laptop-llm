# Experiment 018: Qwen4 Docker fast mode with MTP 1 draft, coding prompt

Date: 2026-12-25

## Configuration

- Engine: InferZero `2026.12.24.01-59e6ad80` in Docker image `local-llm/inferzero:2026.12.24.01` (`e7da4d21ae60`)
- Container: `c1d5f2ff7bcdf03625ba6ec7d6e958b8b4193de58f6d79333fe2a792ab93f6b0` (`local-llm-exp-018-fast-mtp1`)
- Model: `unsloth/Qwen4-35B-A3B-GGUF`, snapshot `3260a77d6f04ad2a5b227b1915b6a1d148140fad`
- Quantization: `UD-IQ4_XS`, two GGUF shards
- Model SHA-256: shard 1 `9ac1d6d207656af457571f7acd06896f0af1a71c40cd14ea1c99d2c1d2bd1832`; shard 2 `419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4`
- Prompt: `experiments/prompts/coding.txt`; API-rendered prompt count 48 tokens
- Decoding: greedy MTP with `--draft mtp --mtp-drafts 1 --fast`; no DFlash2
- Reasoning: disabled with `reasoning_effort: none`
- Context: 8,192 tokens; chunk 4,096
- Host/container kernel driver: `i915`; `ARC_BATCH=64`
- Backend: Intel OpenCL kernels through Level Zero inside Docker with `/dev/dri` passthrough

## Commands

```bash
INFERZERO_MODEL=qwen4 INFERZERO_DRAFT=mtp INFERZERO_SERVER_ARGS='--ctx 8192 --mtp-drafts 1 --fast' \
  docker compose -f compose.yml run -d --name local-llm-exp-018-fast-mtp1 \
  -p 127.0.0.1:8090:8090 inferzero
```

API request: `POST http://127.0.0.1:8090/v1/chat/completions` with `max_tokens=256`, `temperature=0`, `top_p=1`, `top_k=0`, `reasoning_effort=none`, `cache_prompt=false`, and `stream=false`.

Raw response: `results/raw/exp-018-response.json` (ignored by Git).

## Metrics

- HTTP status: 200
- Total request time: 1.117632 seconds; the non-streaming JSON response did not expose a `time_starttransfer` header
- Server prompt processing: 671.230 ms for 48 tokens = 71.510 tokens/second
- Generation: 13 tokens in 439.739 ms = 29.563 tokens/second
- Server-reported first token: 0.67 seconds
- Memory at model load: 21.50 GiB allocated by the engine; 16.77 GiB expert cache; 57.30 GiB RAM free afterward
- Model load time: 6.8 seconds; kernel warm-up reused cached kernels for 8.3 seconds
- MTP acceptance: 7 of 7 drafts accepted = 100.00%

## Quality check

Manual review: the response content is exactly a valid Python function definition:

```python
def add_numbers(a, b):
    return a + b
```

`finish_reason` is `stop`, and the output satisfies the prompt's requirement for only the function definition. The structured response reports 13 completion tokens.

## Notes

Compared with experiment 017 (fast plain decoding), one fast MTP draft increased generation from 21.130 to 29.563 tokens/second. Compared with experiment 011 (precise MTP 1), fast mode increased generation from 22.19 to 29.563 tokens/second. This single short-prompt sample had a 100% acceptance rate and correct output, but it does not establish a general quality or performance ranking. The container was started for this experiment and was stopped by its exact container ID after the log and response were preserved.
