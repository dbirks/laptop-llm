# Experiment 005: InferZero 4B plain decoding, prose prompt

Date: 2026-12-24

## Configuration

- Engine: InferZero prebuilt Linux package `2026.12.24.01-59e6ad80`
- Model: `unsloth/Qwen3.5-4B-MTP-GGUF`, revision `86835bf9949e4d14d6860f7910b1340ad4f271a9`
- Quantization: `Qwen3.5-4B-UD-Q4_K_XL.gguf`
- Model SHA-256: `d2bfbee4de17c74e6308a4dc750be4c2271f92ae2df1e28f5c5afa0dcdb6fccc`
- Prompt: `experiments/prompts/prose.txt` (17 tokens)
- Decoding: plain greedy; no MTP or DFlash2
- Context: 112 tokens (prompt-driven); chunk 512
- Host kernel driver: `i915`; `ARC_BATCH=64`
- Engine backend: Intel OpenCL kernels through Level Zero

## Command

```bash
.inferzero/inferzero-2026.12.24.01-59e6ad80-linux-x64/bin/runz \
  .inferzero/hf-cache/models--unsloth--Qwen3.5-4B-MTP-GGUF/snapshots/86835bf9949e4d14d6860f7910b1340ad4f271a9/Qwen3.5-4B-UD-Q4_K_XL.gguf \
  --text-file experiments/prompts/prose.txt --n 64 --show --prof
```

Raw log: `results/raw/inferzero-4b-plain-prose.log` (ignored by Git).

## Metrics

- Model load time: 1,987 ms
- Time to first token: 93.7 ms
- Prompt processing: 181.4 tokens/second
- Generation: 64 tokens in 2,883.7 ms = 22.19 tokens/second
- MTP acceptance: not applicable (plain decoding)
- GPU buffers: 6.75 GiB; decoded-weight resident cache: 3.41 GiB system RAM
- Integrated GPU share counted at load: 68.00 GiB

## Quality check

Manual review: the generated text is a coherent three-sentence explanation of local inference and privacy. It satisfies the prompt.

## Notes

This was a host-side InferZero run. No Docker container was built or started.
