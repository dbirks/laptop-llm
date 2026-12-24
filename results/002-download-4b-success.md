# Setup 002: 4B model download

Date: 2026-12-24

## Configuration

- Engine: InferZero `2026.12.24.01-59e6ad80` (download launcher)
- Model: `unsloth/Qwen3.5-4B-MTP-GGUF`
- Host kernel driver: `i915` (download does not use the GPU)
- Context: not applicable (download/setup only)
- Memory use: not applicable (no model loaded)
- Time to first token: not applicable
- Prompt processing: not applicable
- Generation speed: not applicable
- MTP acceptance: not applicable

## Quality check

The launcher downloaded and integrity-checked the model and projector; no inference quality check was performed.

## Notes

This is a setup record, not an inference benchmark.

## Command

```bash
HF_HUB_CACHE="$PWD/.inferzero/hf-cache" \
  .inferzero/inferzero-2026.12.24.01-59e6ad80-linux-x64/zero-launcher.sh --download 4b --yes
```

## Result

Succeeded. The launcher downloaded and integrity-checked the model and image projector into the ignored `.inferzero/hf-cache/` directory.

- Model: `unsloth/Qwen3.5-4B-MTP-GGUF`
- Revision: `86835bf9949e4d14d6860f7910b1340ad4f271a9`
- GGUF: `Qwen3.5-4B-UD-Q4_K_XL.gguf`
- Size: 2,990,664,000 bytes
- SHA-256: `d2bfbee4de17c74e6308a4dc750be4c2271f92ae2df1e28f5c5afa0dcdb6fccc`
- Projector: `mmproj-F16.gguf`, 672,423,488 bytes

No model weights were added to Git.
