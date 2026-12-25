# Experiment 017: Qwen4 Docker fast mode plain decoding, coding prompt

Date: 2026-12-25

## Configuration

- Engine: InferZero `2026.12.24.01-59e6ad80` in Docker image `local-llm/inferzero:2026.12.24.01` (`e7da4d21ae60`)
- Container: `a2caf19b0f7eddb3be2dc27e877068409369c015781cae09ad83c165895fbf87` (`local-llm-exp-017-fast-plain`)
- Model: `unsloth/Qwen4-35B-A3B-GGUF`, snapshot `3260a77d6f04ad2a5b227b1915b6a1d148140fad`
- Quantization: `UD-IQ4_XS`, two GGUF shards
- Model SHA-256: shard 1 `9ac1d6d207656af457571f7acd06896f0af1a71c40cd14ea1c99d2c1d2bd1832`; shard 2 `419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4`
- Prompt: `experiments/prompts/coding.txt`; API-rendered prompt count 48 tokens
- Decoding: plain greedy fast mode with `SEL_DRAFT=off` and `--fast`; no MTP or DFlash2
- Reasoning: disabled with `reasoning_effort: none`
- Context: 8,192 tokens; chunk 4,096
- Host/container kernel driver: `i915`; `ARC_BATCH=64`
- Backend: Intel OpenCL kernels through Level Zero inside Docker with `/dev/dri` passthrough

## Commands

```bash
INFERZERO_MODEL=qwen4 INFERZERO_DRAFT=off INFERZERO_SERVER_ARGS='--ctx 8192 --fast' \
  docker compose -f compose.yml run -d --name local-llm-exp-017-fast-plain \
  -p 127.0.0.1:8090:8090 inferzero
```

API request: `POST http://127.0.0.1:8090/v1/chat/completions` with `max_tokens=256`, `temperature=0`, `top_p=1`, `top_k=0`, `reasoning_effort=none`, `cache_prompt=false`, and `stream=false`.

Raw response: `results/raw/exp-017-response.json` (ignored by Git).

## Metrics

- HTTP status: 200
- Total request time: 1.255260 seconds; the non-streaming JSON response did not expose a `time_starttransfer` header
- Server prompt processing: 631.942 ms for 48 tokens = 75.956 tokens/second
- Generation: 13 tokens in 615.229 ms = 21.130 tokens/second
- Server-reported first token: 0.63 seconds
- Memory at model load: 20.39 GiB allocated by the engine; 16.25 GiB expert cache; 58.09 GiB RAM free afterward
- Model load time: 6.6 seconds; kernel warm-up reused cached kernels for 13.1 seconds
- MTP acceptance rate: not applicable (plain decoding)

## Quality check

Manual review: the response content is exactly a valid Python function definition:

```python
def add_numbers(a, b):
    return a + b
```

`finish_reason` is `stop`, and the output satisfies the prompt's requirement for only the function definition. The structured response reports 13 completion tokens.

## Notes

Compared with experiment 010 (precise plain decoding), fast mode increased prompt processing from 51.21 to 75.956 tokens/second but generation was similar (21.130 versus 19.65 tokens/second). Compared with experiment 016 (fast mode with 2 MTP drafts), plain fast generation was slower (21.130 versus 34.271 tokens/second), demonstrating a draft acceleration effect in addition to the precision-mode effect. The output was correct in both single samples, but this is not a broad quality evaluation. The container was started for this experiment and was stopped by its exact container ID after the log and response were preserved.
