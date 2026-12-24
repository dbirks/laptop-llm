# Hardware and runtime inventory

Snapshot: 2026-12-24T16:14:14-05:00. Memory, disk, and GPU availability are dynamic; recheck before each experiment.

## Host

- OS: Linux `sandpiper`, kernel `7.3.8-arch1-1`, x86_64 (Arch Linux)
- CPU: Intel Core Ultra 7 165H; 16 cores, 22 threads
- RAM: 93 GiB total; 4 GiB swap
- Disk: `/home` on a 931 GB filesystem with 135 GB available at snapshot time

## Graphics

- PCI device: Intel Meteor Lake-P Arc Graphics, PCI ID `8086:7d55`
- Current kernel driver: `i915` (modules `i915` and `xe` are present)
- Vulkan: Intel Arc Graphics (MTL), Vulkan 1.4.363, Mesa `26.3.1-arch1.3`
- Device nodes: `/dev/dri/card1` and `/dev/dri/renderD128`
- Earlier `llama-server --list-devices` check detected `Vulkan0` with 71,979 MiB total and 64,781 MiB free; treat these as a historical snapshot, not a current allocation guarantee.

The goal prohibits changing the i915/xe driver or GRUB configuration without explicit approval.

## Installed tools

- Docker `29.10.1`; Docker Compose `5.8.1`
- Git configured for David Birks `<david@birks.dev>`
- Ollama client `0.40.21`; Ollama server was not running at inspection time
- `llama-server` version `10068 (55309e7)` with Vulkan device detection
- Intel oneAPI runtime directory present at `/opt/intel/oneapi/2026.0`
- Not found at inspection time: `vllm`, `clinfo`, InferZero commands, and Podman

## Initial repository state

The directory contained only Pi goal-harness files under `.pi/`; there was no existing Git repository or parent Git repository. `.pi/` is excluded from Git.
