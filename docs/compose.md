# Compose configuration

`compose.yml` defines one InferZero container with:

- pinned InferZero release `2026.12.24.01`;
- `/dev/dri` device passthrough;
- API bound only to `127.0.0.1:8090` on the host;
- a bind mount of the ignored `.inferzero/hf-cache/` directory for models, plus a named volume for InferZero state, keeping model weights and caches out of Git;
- no privileged mode and no automatic restart policy.

The default model is the small `4b` catalog model for a future runtime smoke test. Override `INFERZERO_MODEL`, `INFERZERO_SERVER_ARGS`, and `INFERZERO_OPTIONS` deliberately for an experiment. Do not start multiple 35B MoE models concurrently.

## Validation performed

- A minimal container using the existing Debian image successfully read `/dev/dri/card1` and `/dev/dri/renderD128` after `--device=/dev/dri:/dev/dri` passthrough.
- This verifies device-node passthrough only. Intel Level Zero/OpenCL initialization and InferZero execution inside the container remain unverified.
- The image has not been built and no inference container has been started. The Dockerfile installs packages inside the container; obtain approval before running that build.

## Safety and troubleshooting

If Level Zero initialization fails, do not enable privileged mode or change host drivers without explicit approval. Record the exact error and stop for review. The official Compose file suggests `ipc: host` before privileged mode, but this configuration intentionally does not enable either.
