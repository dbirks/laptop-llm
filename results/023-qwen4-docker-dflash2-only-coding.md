# Experiment 023: Qwen4 Docker DFlash2-only drafting, coding prompt

Date: 2026-12-25

## Configuration

- Engine: InferZero `2026.12.24.01-59e6ad80` in Docker image `local-llm/inferzero:2026.12.24.01` (`e7da4d21ae60`)
- Container: `557abe2ae0d848af3368e998f6038fe04c35ad50c395b7a3d8d820d9f086e896` (`local-llm-exp-023-dflash-only`)
- Main model: `unsloth/Qwen4-35B-A3B-GGUF`, snapshot `3260a77d6f04ad2a5b227b1915b6a1d148140fad`, `UD-IQ4_XS`
- Main model SHA-256: shard 1 `9ac1d6d207656af457571f7acd06896f0af1a71c40cd14ea1c99d2c1d2bd1832`; shard 2 `419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4`
- Drafter: `incoai/Qwen4-35B-A3B-DFlash2`, revision `c5a9152602aa9af9165e518f1df3aa09688217fe`; `model.safetensors` SHA-256 `9b707b7f542bedc150929ccaa303f1d9a86214d9ea8dabdb24f09189373881a1`
- Prompt: `experiments/prompts/coding.txt`; API-rendered prompt count 48 tokens
- Decoding: greedy DFlash2 only, `SEL_DRAFT=dflash`; no MTP block
- Reasoning: disabled with `reasoning_effort: none`
- Context: 8,192 tokens; chunk 4,096
- Host/container kernel driver: `i915`; `ARC_BATCH=64`
- Backend: Intel OpenCL kernels through Level Zero inside Docker with `/dev/dri` passthrough

## Commands

```bash
INFERZERO_MODEL=qwen4 INFERZERO_DRAFT=dflash \
  INFERZERO_SERVER_ARGS='--ctx 8192 --dflash /root/.cache/huggingface/models--incoai--Qwen4-35B-A3B-DFlash2/snapshots/c5a9152602aa9af9165e518f1df3aa09688217fe' \
  docker compose -f compose.yml run -d --name local-llm-exp-023-dflash-only \
  -p 127.0.0.1:8090:8090 inferzero
```

API request: `POST http://127.0.0.1:8090/v1/chat/completions` with `max_tokens=256`, `temperature=0`, `top_p=1`, `top_k=0`, `reasoning_effort=none`, `cache_prompt=false`, and `stream=false`.

Raw response: `results/raw/exp-023-response.json` (ignored by Git).

## Metrics

- HTTP status: 200
- Total request time: 1.620493 seconds; the non-streaming JSON response did not expose a `time_starttransfer` header
- Server prompt processing: 1,162.576 ms for 48 tokens = 41.288 tokens/second
- Generation: 13 tokens in 446.776 ms = 29.097 tokens/second
- Server-reported first token: 1.16 seconds
- Memory at model load: 21.88 GiB allocated by the engine; 16.77 GiB expert cache; 56.54 GiB RAM free afterward
- Model load time: 8.4 seconds; kernel warm-up: 99.3 seconds for the new DFlash2 path
- DFlash2 drafting: 2 steps; 11 of 14 drafts accepted = 78.57%; MTP steps: 0

## Quality check

Manual review: the response content is exactly a valid Python function definition:

```python
def add_numbers(a, b):
    return a + b
```

`finish_reason` is `stop`, and the output satisfies the prompt's requirement for only the function definition. The structured response reports 13 completion tokens.

## Notes

The server confirmed `DFlash2 only (no MTP block)` and loaded five drafter layers with block size 8. Compared with precise plain decoding (experiment 010), generation increased from 19.65 to 29.097 tokens/second in this single sample, but prompt processing decreased from 51.21 to 41.288 tokens/second and first-token latency increased from 0.96 to 1.16 seconds. This is not a controlled comparison with the fast MTP configuration and should not be used to declare a winner. The container was started for this experiment and was stopped by its exact container ID after the log and response were preserved.
