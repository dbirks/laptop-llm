# Experiment 022: Qwen4 DFlash2 drafter download

Date: 2026-12-25

## Configuration

- Purpose: optional DFlash2 drafting for Qwen4, as allowed by the experiment scope
- Engine: InferZero `2026.12.24.01-59e6ad80` (download-only iteration)
- Main model: `unsloth/Qwen4-35B-A3B-GGUF`, snapshot `3260a77d6f04ad2a5b227b1915b6a1d148140fad`
- Memory use: not applicable (download-only iteration)
- Host kernel driver: `i915` (download does not use the GPU)
- Context: not applicable (download-only iteration)
- Time to first token: not applicable
- Prompt processing: not applicable
- Generation speed: not applicable
- MTP acceptance: not applicable
- Drafter repository: `incoai/Qwen4-35B-A3B-DFlash2`
- Pinned revision: `c5a9152602aa9af9165e518f1df3aa09688217fe`
- Cache: `.inferzero/hf-cache/models--incoai--Qwen4-35B-A3B-DFlash2/snapshots/c5a9152602aa9af9165e518f1df3aa09688217fe/` (ignored by Git)
- Files: `config.json` (296 bytes) and `model.safetensors` (790,326,328 bytes per the Hugging Face metadata)
- SHA-256: `config.json` = `62812584d0cb5a1824a8141d7996cd546a97df952fe785a8e6e0c07e96a0801f`; `model.safetensors` = `9b707b7f542bedc150929ccaa303f1d9a86214d9ea8dabdb24f09189373881a1`
- Configuration: `DFlash2DraftModel`, hidden size 2048, five target layers, block size 8, BF16

## Commands

```bash
repo=models--incoai--Qwen4-35B-A3B-DFlash2
snap=c5a9152602aa9af9165e518f1df3aa09688217fe
base=".inferzero/hf-cache/$repo/snapshots/$snap"
mkdir -p "$base"
for file in config.json model.safetensors; do
  curl -fL --retry 3 --retry-delay 5 --connect-timeout 20 --max-time 600 \
    "https://huggingface.co/incoai/Qwen4-35B-A3B-DFlash2/resolve/$snap/$file" \
    -o "$base/$file"
done
sha256sum "$base/config.json" "$base/model.safetensors"
```

The repository was public and not gated according to the Hugging Face API metadata. The download completed successfully on the first attempt; no inference was run in this iteration.

## Metrics and quality check

- Download status: success; both files exist and their SHA-256 hashes were computed
- Disk space after download: approximately 83 GB available on `/dev/mapper/root`
- Model/engine inference metrics: not applicable (download-only iteration)
- Quality check: file sizes, JSON parsing, and hashes verified; compatibility with InferZero remains to be tested in the next iteration

## Notes

The installed launcher's catalog row for Qwen4 does not declare a DFlash2 cache pattern, but the server documentation says it can find a DFlash2 repository in the Hugging Face cache. I will pass the drafter directory explicitly with `INFERZERO_SERVER_ARGS='--dflash ...'` if automatic discovery does not work. Model weights and caches remain ignored and are not committed.
