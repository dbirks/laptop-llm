# Intel inference compatibility research

Research snapshot: 2026-12-24. This file separates official documentation, developer-reported results, independent reports, and local checks. It does not claim benchmark parity between different machines.

## InferZero and Intel Arc

### Official documentation

- The [InferZero README](https://github.com/rizagp/inferzero) describes a from-scratch engine for Intel integrated Arc GPUs, including Xe-LPG/Meteor Lake. It loads GGUF directly and uses Level Zero for execution and OpenCL for kernel compilation. Qwen4 is labeled experimental.
- The [Linux install guide](https://github.com/rizagp/inferzero/blob/main/docs/install.md) supports Ubuntu 24.04+ and other distributions with glibc 2.39+. It recommends the `xe` kernel driver rather than `i915` for Meteor Lake/Arrow Lake iGPUs. It also documents `ARC_BATCH=64` as a mitigation on Linux i915.
- The official [Dockerfile](https://github.com/rizagp/inferzero/blob/main/docker/Dockerfile) uses Ubuntu 24.04, Intel's OpenCL/Level Zero runtime, and a release Linux package. The official [Compose file](https://github.com/rizagp/inferzero/blob/main/docker/compose.yaml) passes `/dev/dri:/dev/dri`, binds the Hugging Face cache and `~/.inferzero`, and binds the API to `127.0.0.1:8090`.
- The Compose file says the host needs the Intel kernel driver. Its reported successful container runs are on Unraid with Arc B580 and Pro B50 systems; other systems are asked to report results. It suggests `ipc: host` first and `privileged: true` only if GPU runtime initialization fails.

### Local checks

- Host: Arch Linux, kernel `7.3.8-arch1-1`, glibc `2.44`, Intel Core Ultra 7 165H, Intel Arc Meteor Lake PCI ID `8086:7d55`.
- Current kernel driver: `i915`; Vulkan Intel Arc/MTL is working through Mesa `26.3.1-arch1.3`.
- Docker `29.10.1` and Compose `5.8.1` are installed and the Docker daemon is available.
- A minimal command using the existing `debian:trixie-slim` image was run with `--device=/dev/dri:/dev/dri`. It succeeded and could read both `/dev/dri/card1` and `/dev/dri/renderD128` inside the container.
- The initial device check proved passthrough only. Subsequent pinned InferZero Docker experiments verified Intel Level Zero/OpenCL execution inside the container and successful inference; see `results/008-docker-4b-smoke.md` and `results/010-qwen4-docker-plain-coding.md` through `results/031-4b-docker-concurrent-pair.md`.

## Qwen4 model and drafting artifacts

- The [Unsloth Qwen4 GGUF repository](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) contains `UD-IQ4_XS` as two shards: 20,516,282,464 and 11,520,258,240 bytes (32,036,540,704 bytes total, approximately 32.04 GB).
- The [MTP README](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/blob/main/MTP/README.md) says the updated MTP layer is built into every quantized file; standalone MTP GGUFs are optional. Its speedup measurements are developer-reported on an NVIDIA B200, not on Meteor Lake.
- InferZero's documentation lists Qwen4 UD-IQ4_XS with MTP and an image projector. Its first MoE load can create an additional expert-cache file; InferZero's install guide estimates about 18 GB for this model.
- The [DFlash2 model card](https://huggingface.co/incoai/Qwen4-35B-A3B-DFlash2) describes a separate draft model, not a standalone language model. Its quickstart uses SGLang/CUDA. InferZero documentation describes DFlash2 as optional and not the default Qwen4 path; compatibility must be tested rather than assumed.

## Baselines and other engines

- [Ollama hardware documentation](https://docs.ollama.com/gpu) lists Vulkan support for Linux Intel GPUs. The local Ollama client is `0.40.21`; its server was not running at inspection time.
- The local `llama-server` is version `10068 (55309e7)` and detected the Intel Arc Vulkan device. It is available as a baseline, subject to model/runtime compatibility checks.
- [vLLM stable Intel XPU documentation](https://docs.vllm.ai/en/stable/models/hardware_supported_models/xpu/) lists validated Intel Arc Pro B-series hardware, not Meteor Lake integrated Arc. vLLM is therefore not a priority baseline for this host.
- NInfer and Infernix are CUDA/NVIDIA-oriented projects; no Intel Arc suitability is assumed without verified support.

## Developer-reported and independent performance evidence

- InferZero's README reports developer measurements on a Core Ultra 5 125H with Windows and 32 GB LPDDR5x. Those results are not directly comparable to this 165H/Linux host.
- [InferZero issue #129](https://github.com/rizagp/inferzero/issues/129) contains Meteor Lake reports with mixed MTP results, including a paired report favoring two drafts and an earlier report finding MTP slower. Release version, cache warmth, workload, and driver must be controlled in local comparisons.
- No speed estimate from another machine is treated as a verified result for this host.

## Completed validation

The pinned InferZero image was built successfully, and the 4B Docker smoke test verified Intel Level Zero/OpenCL execution inside the container. Qwen4 Docker experiments covered plain decoding, MTP depths, precise/fast modes, context sizes, DFlash2, long prompts, and safe 4B concurrency. The final comparison and recommended configuration are in [the final report](final-report.md). No driver or GRUB changes were made.

## Sources

- https://github.com/rizagp/inferzero
- https://github.com/rizagp/inferzero/blob/main/docs/install.md
- https://github.com/rizagp/inferzero/blob/main/docker/Dockerfile
- https://github.com/rizagp/inferzero/blob/main/docker/compose.yaml
- https://github.com/rizagp/inferzero/issues/129
- https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF
- https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/blob/main/MTP/README.md
- https://huggingface.co/incoai/Qwen4-35B-A3B-DFlash2
- https://docs.ollama.com/gpu
- https://docs.vllm.ai/en/stable/models/hardware_supported_models/xpu/
