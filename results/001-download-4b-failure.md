# Experiment 001: 4B download failure

Date: 2026-12-24

## Configuration

- Engine: InferZero `2026.12.24.01-59e6ad80` (download launcher)
- Model: `unsloth/Qwen3.5-4B-MTP-GGUF` (intended model)
- Model revision: `86835bf9949e4d14d6860f7910b1340ad4f271a9`
- Host kernel driver: `i915` (download does not use the GPU)
- Context: not applicable (download failed before inference)
- Memory use: not applicable (no model loaded)
- Time to first token: not applicable
- Prompt processing: not applicable
- Generation speed: not applicable
- MTP acceptance: not applicable

## Quality check

The download failed because interactive confirmation was unavailable; no inference quality check was possible.

## Notes

This is a setup failure record, not an inference benchmark.

## Command

```bash
HF_HUB_CACHE="$PWD/.inferzero/hf-cache" \
  .inferzero/inferzero-2026.12.24.01-59e6ad80-linux-x64/zero-launcher.sh --download 4b
```

## Result

Failed with exit code 1 before downloading model weights. The launcher's `--download` path asks for interactive confirmation unless `--yes` is supplied; the non-interactive shell could not answer that prompt. Hugging Face connectivity and the model file were separately verified with HTTP HEAD requests.

## Correction

Retry with `--yes`, keeping the cache under the ignored `.inferzero/` directory. No inference was run and no model weights were added to Git.
