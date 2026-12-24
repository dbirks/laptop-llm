# Compatibility check 000

Date: 2026-12-24

## Configuration

- Engine: InferZero `2026.12.24.01-59e6ad80` (prebuilt package)
- Model: not applicable (no model loaded)
- Host kernel driver: `i915`
- Context: not applicable (compatibility check only)
- Memory use: not applicable (no model loaded)
- Time to first token: not applicable
- Prompt processing: not applicable
- Generation speed: not applicable
- MTP acceptance: not applicable

## Quality check

Render-node readability and launcher checks passed; this record does not test inference quality.

## Notes

Subsequent Docker Level Zero/OpenCL execution is recorded in `results/008-docker-4b-smoke.md` and the later Qwen4 experiments.

## Host package check

Command:

```bash
.inferzero/inferzero-2026.12.24.01-59e6ad80-linux-x64/zero-launcher.sh --check
```

Result: all required checks passed:

- Linux and prebuilt `bin/serverz`
- CPU AVX2, FMA, and F16C
- Level Zero loader `libze_loader.so.1`
- OpenCL ICD loader `libOpenCL.so.1`
- GNU OpenMP runtime
- Intel OpenCL driver
- GPU render node and read/write access
- 93 GB RAM

The check noted that GPU `0000:00:02.0 [7d55]` uses the `i915` kernel driver and that `xe` is recommended for better generation performance. No driver or GRUB changes were made.

## Docker device check

Command used an existing Debian image with `--device=/dev/dri:/dev/dri`; both `/dev/dri/card1` and `/dev/dri/renderD128` were readable inside the container.

This verifies device-node passthrough only. Intel Level Zero/OpenCL execution inside the InferZero container remains unverified. The Docker image has not been built and no inference container has been started.

## Artifacts

The prebuilt InferZero package was extracted under the ignored `.inferzero/` directory. No model weights or credentials were added to Git.
