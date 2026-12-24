# Experiment 004: llama.cpp 4B plain decoding, coding prompt

Date: 2026-12-24

## Configuration

- Engine: llama.cpp `b10068-55309e7` (`llama-cli`)
- Model: `unsloth/Qwen3.5-4B-MTP-GGUF`, revision `86835bf9949e4d14d6860f7910b1340ad4f271a9`
- Quantization: `Qwen3.5-4B-UD-Q4_K_XL.gguf`
- Model SHA-256: `d2bfbee4de17c74e6308a4dc750be4c2271f92ae2df1e28f5c5afa0dcdb6fccc`
- Prompt: `experiments/prompts/coding.txt` (26 tokens)
- Decoding: greedy (`--temp 0 --top-k 0 --top-p 1 --min-p 0`); no speculative drafting requested
- Context: 112 tokens; Vulkan GPU offload `--ngl auto`
- Host kernel driver: `i915`

## Commands

### Original captured run

```bash
llama-cli -m .inferzero/hf-cache/models--unsloth--Qwen3.5-4B-MTP-GGUF/snapshots/86835bf9949e4d14d6860f7910b1340ad4f271a9/Qwen3.5-4B-UD-Q4_K_XL.gguf \
  -f experiments/prompts/coding.txt -n 64 -c 112 -ngl auto \
  --temp 0 --top-k 0 --top-p 1 --min-p 0 --perf --single-turn --no-display-prompt
```

Original raw log: `results/raw/llamacpp-4b-plain-coding.log` (ignored by Git).

### Reproducible instrumented repeat

```bash
python3 experiments/instrument_llamacpp.py \
  --log results/raw/llamacpp-4b-plain-coding-reproducible.log \
  --metrics results/raw/llamacpp-4b-plain-coding-reproducible-metrics.json \
  -- stdbuf -oL -eL llama-cli \
  -m .inferzero/hf-cache/models--unsloth--Qwen3.5-4B-MTP-GGUF/snapshots/86835bf9949e4d14d6860f7910b1340ad4f271a9/Qwen3.5-4B-UD-Q4_K_XL.gguf \
  -f experiments/prompts/coding.txt -n 64 -c 112 -ngl auto \
  --temp 0 --top-k 0 --top-p 1 --min-p 0 --perf --single-turn --no-display-prompt
```

Repeat raw log: `results/raw/llamacpp-4b-plain-coding-reproducible.log`; measurement details: `results/raw/llamacpp-4b-plain-coding-reproducible-metrics.json` (both ignored by Git). Wrapper source: `experiments/instrument_llamacpp.py` (tracked; SHA-256 `430c40aa51e49a26da3b7959cfcb0f968079b20cbc1b06926a92fe8678c694a2`). The wrapper uses Python `subprocess` and `select` for timestamps and `os.wait4` for `ru_maxrss`.

## Metrics

### Original captured run

- Prompt processing: 15.9 tokens/second (reported by llama.cpp)
- Generation: 10.7 tokens/second (reported by llama.cpp)
- MTP acceptance: not applicable (no speculative drafting requested)
- The original log did not include TTFT or RSS instrumentation; the instrumented repeat below supplies those measurements.

### Reproducible instrumented repeat

- Prompt processing: 50.0 tokens/second
- Generation: 11.1 tokens/second (64-token generation limit)
- MTP acceptance: not applicable (no speculative drafting requested)
- Time to first token: 2.788 seconds from process start; 0.274 seconds from the `[Start thinking]` marker
- Memory use: maximum RSS 2.903 GiB (3,043,660 KiB, measured with `os.wait4`)
- Wall time: 8.344 seconds

## Quality check

Manual review: both the original run and the instrumented repeat emitted a thinking trace and did not provide the requested function definition before exiting. This is a quality failure for the fixed prompt and the 112-token context. The speed figures are retained for comparison, but neither output is a valid answer.

## Notes

This was a host-side llama.cpp Vulkan run. No Docker container was built or started. The original and repeat commands use the same model, prompt, and sampling arguments; the reproducible repeat adds `stdbuf` line buffering and the tracked Python timestamp/RSS wrapper. The original log, earlier repeat log, and reproducible repeat log are retained.
