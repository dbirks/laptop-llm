# Experiment 007: Qwen4 download timeout

Date: 2026-12-24

## Configuration

- Engine: InferZero `2026.12.24.01-59e6ad80` (download launcher)
- Model: `unsloth/Qwen4-35B-A3B-GGUF` (intended model)
- Model snapshot: `3260a77d6f04ad2a5b227b1915b6a1d148140fad`
- Host kernel driver: `i915` (download does not use the GPU)
- Context: not applicable (download timed out before inference)
- Memory use: not applicable (no model loaded)
- Time to first token: not applicable
- Prompt processing: not applicable
- Generation speed: not applicable
- MTP acceptance: not applicable

## Quality check

The download timed out; no inference quality check was possible.

## Notes

This is a setup failure record, not an inference benchmark.

## Command

```bash
HF_HUB_CACHE="$PWD/.inferzero/hf-cache" \
  .inferzero/inferzero-2026.12.24.01-59e6ad80-linux-x64/zero-launcher.sh --download qwen4 --yes
```

## Result

The command timed out after 1200 seconds. No inference was run. The first GGUF shard had reached approximately 8,159,943,134 bytes in a `.part` file; the download was resumable. No model weights were added to Git.

## Next step

Resume the same launcher download with output redirected to an ignored log, then run the pinned InferZero container sequentially after the model is complete.
