# Experiment protocol

Use the fixed prompt files in `prompts/` for cross-engine baseline comparisons. Record the exact configuration and metrics in `results/`, including failures. Start sequentially; do not run multiple 35B MoE models concurrently without explicit approval.

The baseline goal is to establish comparable InferZero plain-decoding and llama.cpp Vulkan or Ollama results before tuning MTP, precision, context, or DFlash2.
