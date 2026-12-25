# Compose configuration

`compose.yml` defines one InferZero container with:

- pinned InferZero release `2026.12.24.01`;
- `/dev/dri` device passthrough;
- API bound only to `127.0.0.1:8090` on the host;
- a bind mount of the ignored `.inferzero/hf-cache/` directory for models, plus a named volume for InferZero state, keeping model weights and caches out of Git;
- no privileged mode and no automatic restart policy.

The default model is the small `4b` catalog model for a future runtime smoke test. Override `INFERZERO_MODEL`, `INFERZERO_DRAFT`, `INFERZERO_SERVER_ARGS`, and `INFERZERO_OPTIONS` deliberately for an experiment. `INFERZERO_DRAFT=off` disables drafting for plain decoding; `mtp` selects the model's MTP block only; `both` allows automatic drafter selection. `INFERZERO_SERVER_ARGS` can add server options such as `--ctx 8192`, `--fast`, or `--mtp-drafts 2`. Do not start multiple 35B MoE models concurrently.

## Validation performed

- A minimal container using the existing Debian image successfully read `/dev/dri/card1` and `/dev/dri/renderD128` after `--device=/dev/dri:/dev/dri` passthrough.
- The pinned image `local-llm/inferzero:2026.12.24.01` was built successfully (`e7da4d21ae60`).
- A 4B container smoke test succeeded: the health endpoint returned `status=ok`, Intel OpenCL kernels compiled through Level Zero, and the chat API returned HTTP 200. Metrics and the quality-check limitation are recorded in `results/008-docker-4b-smoke.md`.
- The smoke-test container was stopped by its exact container ID after the test. The Dockerfile installs packages inside the image only; no host packages or drivers were changed.
- The Qwen4 UD-IQ4_XS model and image projector were downloaded and integrity-checked; see `results/009-qwen4-download-success.md`. Qwen4 Docker experiments, precision/MTP/context/DFlash2 comparisons, a long-prompt run, and safe 4B concurrency checks are recorded in `results/010`–`results/031`; see the [final report](final-report.md).

## Safety and troubleshooting

If Level Zero initialization fails, do not enable privileged mode or change host drivers without explicit approval. Record the exact error and stop for review. The official Compose file suggests `ipc: host` before privileged mode, but this configuration intentionally does not enable either.
