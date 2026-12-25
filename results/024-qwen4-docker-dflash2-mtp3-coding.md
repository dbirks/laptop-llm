# Experiment 024: Qwen4 Docker DFlash2+MTP hybrid drafting, coding prompt

Date: 2026-12-25

## Configuration

- Engine: InferZero `2026.12.24.01-59e6ad80` in Docker image `local-llm/inferzero:2026.12.24.01` (`e7da4d21ae60`)
- Container: `13bff43d15b1f97e8599c4782d3bb28b01c90630401340b10dc927249f55edc0` (`local-llm-exp-024-dflash-mtp3`)
- Main model: `unsloth/Qwen4-35B-A3B-GGUF`, snapshot `3260a77d6f04ad2a5b227b1915b6a1d148140fad`, `UD-IQ4_XS`
- Main model SHA-256: shard 1 `9ac1d6d207656af457571f7acd06896f0af1a71c40cd14ea1c99d2c1d2bd1832`; shard 2 `419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4`
- Drafter: `incoai/Qwen4-35B-A3B-DFlash2`, revision `c5a9152602aa9af9165e518f1df3aa09688217fe`; `model.safetensors` SHA-256 `9b707b7f542bedc150929ccaa303f1d9a86214d9ea8dabdb24f09189373881a1`
- Prompt: `experiments/prompts/coding.txt`; API-rendered prompt count 48 tokens
- Decoding: greedy hybrid, `SEL_DRAFT=both`, `--draft mtp --mtp-drafts 3 --dflash <pinned snapshot>`; precise mode
- Reasoning: disabled with `reasoning_effort: none`
- Context: 8,192 tokens; chunk 4,096
- Host/container kernel driver: `i915`; `ARC_BATCH=64`
- Backend: Intel OpenCL kernels through Level Zero inside Docker with `/dev/dri` passthrough

## Commands

```bash
INFERZERO_MODEL=qwen4 INFERZERO_DRAFT=both \
  INFERZERO_SERVER_ARGS='--ctx 8192 --dflash /root/.cache/huggingface/models--incoai--Qwen4-35B-A3B-DFlash2/snapshots/c5a9152602aa9af9165e518f1df3aa09688217fe --mtp-drafts 3' \
  docker compose -f compose.yml run -d --name local-llm-exp-024-dflash-mtp3 \
  -p 127.0.0.1:8090:8090 inferzero
```

API request: `POST http://127.0.0.1:8090/v1/chat/completions` with `max_tokens=256`, `temperature=0`, `top_p=1`, `top_k=0`, `reasoning_effort=none`, `cache_prompt=false`, and `stream=false`.

Raw response: `results/raw/exp-024-response.json` (ignored by Git).

## Metrics

- HTTP status: 200
- Total request time: 1.897920 seconds; the non-streaming JSON response did not expose a `time_starttransfer` header
- Server prompt processing: 1,373.806 ms for 48 tokens = 34.939 tokens/second
- Generation: 13 tokens in 511.906 ms = 25.395 tokens/second
- Server-reported first token: 1.37 seconds
- Memory at model load: 22.30 GiB allocated by the engine; 16.77 GiB expert cache; 56.50 GiB RAM free afterward
- Model load time: 11.2 seconds; kernel warm-up: 18.3 seconds
- Drafting: DFlash2 4 steps, 9 of 10 drafts accepted = 90.00%; MTP 0 steps, 0/0

## Quality check

Manual review: the response content is exactly a valid Python function definition:

```python
def add_numbers(a, b):
    return a + b
```

`finish_reason` is `stop`, and the output satisfies the prompt's requirement for only the function definition. The structured response reports 13 completion tokens.

## Notes

The server loaded both drafters but selected DFlash2 for every drafted step in this request; no MTP steps occurred. Compared with experiment 023 (DFlash2-only), hybrid mode was slower in this single sample (25.395 versus 29.097 tokens/second) and had slightly higher prompt-processing time (1.374 versus 1.163 seconds). Compared with experiment 013 (precise MTP 3), generation was lower (25.395 versus 27.17 tokens/second). These are single short-prompt samples, not a general ranking. The additional drafter increased allocated engine memory to 22.30 GiB. The container was started for this experiment and was stopped by its exact container ID after the log and response were preserved.
