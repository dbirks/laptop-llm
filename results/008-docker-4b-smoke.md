# Experiment 008: InferZero 4B Docker smoke test, coding prompt

Date: 2026-12-24

## Configuration

- Engine: InferZero `2026.12.24.01-59e6ad80` in Docker image `local-llm/inferzero:2026.12.24.01` (`e7da4d21ae60`)
- Container: `d1b907cef17b7044d80c65f89679f4768191019edc62c93c4afc472c4ff04cd6`
- Model: `unsloth/Qwen3.5-4B-MTP-GGUF`, revision `86835bf9949e4d14d6860f7910b1340ad4f271a9`
- Quantization: `Qwen3.5-4B-UD-Q4_K_XL.gguf`
- Model SHA-256: `d2bfbee4de17c74e6308a4dc750be4c2271f92ae2df1e28f5c5afa0dcdb6fccc`
- Prompt: `experiments/prompts/coding.txt`; API chat-template prompt count 35 tokens
- Decoding: default container MTP enabled; API `temperature=0`, `max_tokens=64`, non-streaming
- Context: 262,144 tokens (automatic)
- Host/container kernel driver: `i915`; `ARC_BATCH=64`
- Backend: Intel OpenCL kernels through Level Zero inside Docker with `/dev/dri` passthrough

## Commands

```bash
docker compose -f compose.yml up -d inferzero
curl -H 'Content-Type: application/json' \
  --data-binary @.inferzero/docker-coding-request.json \
  http://127.0.0.1:8090/v1/chat/completions
```

Raw response: `results/raw/docker-4b-coding.json` (ignored by Git). The preserved Docker server log is `results/raw/docker-4b-smoke-server.log` (ignored by Git), obtained with `docker logs d1b907cef17b7044d80c65f89679f4768191019edc62c93c4afc472c4ff04cd6`.

## Metrics

- HTTP status: 200
- Observed time to first byte: 1.291158 seconds (curl `time_starttransfer`; non-streaming HTTP response)
- Server-reported time to first token: 0.17 seconds (Docker server log)
- Server prompt processing: 171.483 ms for 35 tokens = 204.10 tokens/second
- Generation: 64 tokens in 1,118.499 ms = 57.22 tokens/second
- MTP drafts: 51; accepted: 46; acceptance rate: 90.20%
- Health-reported decoded-weight resident memory: 3,659,123,912 bytes (about 3.41 GiB)
- Server-reported GPU allocation at load: 11.76 GiB; context allocation: 4.63 GiB

## Quality check

Manual review: runtime and API behavior succeeded, but `finish_reason` was `length` and `content` was empty. The response contained only a truncated thinking trace because the 64-token limit was consumed during reasoning. Record as a quality failure for this exact configuration; use more output tokens and/or disable thinking for subsequent quality comparisons.

## Notes

This verifies Intel Level Zero/OpenCL execution inside the Docker container, not just device-node passthrough. The container was started by this experiment and is to be stopped by its exact container ID before the Qwen4 run.
