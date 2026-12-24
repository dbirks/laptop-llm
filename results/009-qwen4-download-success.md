# Setup 009: Qwen4 UD-IQ4_XS download

Date: 2026-12-24

## Configuration

- Engine: InferZero `2026.12.24.01-59e6ad80` (download launcher)
- Model: `unsloth/Qwen4-35B-A3B-GGUF`
- Model snapshot: `3260a77d6f04ad2a5b227b1915b6a1d148140fad`
- Host kernel driver: `i915` (download does not use the GPU)
- Context: not applicable (download/setup only)
- Memory use: not applicable (no model loaded)
- Time to first token: not applicable
- Prompt processing: not applicable
- Generation speed: not applicable
- MTP acceptance: not applicable

## Quality check

The launcher downloaded and integrity-checked the model artifacts; no inference quality check was performed.

## Notes

This is a setup record, not an inference benchmark.

## Command

```bash
HF_HUB_CACHE="$PWD/.inferzero/hf-cache" \
  .inferzero/inferzero-2026.12.24.01-59e6ad80-linux-x64/zero-launcher.sh --download qwen4 --yes
```

An initial attempt timed out after 1200 seconds and was recorded in `results/007-qwen4-download-timeout.md`. The resumed download completed successfully.

## Result

The following files were downloaded into the ignored `.inferzero/hf-cache/` directory and passed the launcher's integrity checks:

- `UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf`
  - 20,516,282,464 bytes
  - SHA-256 `9ac1d6d207656af457571f7acd06896f0af1a71c40cd14ea1c99d2c1d2bd1832`
- `UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00002-of-00002.gguf`
  - 11,520,258,240 bytes
  - SHA-256 `419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4`
- `mmproj-BF16.gguf`
  - 902,822,144 bytes
  - SHA-256 `db3ccef727493272bd338ca87a3e186caaf5fe442118de1c561f7e07ac15a70e`

Model repository: `unsloth/Qwen4-35B-A3B-GGUF`
Snapshot revision: `3260a77d6f04ad2a5b227b1915b6a1d148140fad`

No model weights were added to Git.
