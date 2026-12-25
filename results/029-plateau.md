# Experiment 029: Qwen4 iteration plateau decision

Date: 2026-12-25

## Configuration

- Engine: InferZero `2026.12.24.01-59e6ad80` (decision record)
- Model: `unsloth/Qwen4-35B-A3B-GGUF` (referenced experiments)
- Host kernel driver: `i915`
- Command: not applicable (decision record, not an inference run)
- Context: not applicable (decision record)
- Memory use: not applicable (decision record)
- Time to first token: not applicable
- Prompt processing: not applicable
- Generation speed: not applicable
- MTP acceptance: not applicable (decision record)

## Quality check

Cross-checked the plateau decision against experiments 016, 018, 019, 020, 021, 025, 026, 027, and 028; limitations are recorded below.

## Notes

This is a decision record, not an inference benchmark.

## Decision

Stop further Qwen4 precision, draft-depth, and context-size iterations and move to the safe concurrency check. The series includes plain decoding, MTP with 1/2/3 drafts, precise/fast modes, 8K/16K/32K contexts, DFlash2-only and DFlash2+MTP hybrid drafting, prose and coding prompts, and a 2,655-token prompt.

## Evidence

- Experiments 016, 018, and 019 show fast-MTP generation increasing from 34.27 to 29.56 to 36.91 tokens/second for 2, 1, and 3 drafts respectively on the fixed coding prompt; this is not a monotonic depth benefit.
- Experiments 020 and 025 show fast MTP 2 and 3 on the same prose prompt at 27.835 and 27.671 tokens/second respectively, with identical three-sentence output and lower acceptance for 3 drafts (50.00% versus 55.70%).
- Experiments 020 and 026 show the same fast MTP 2 prose configuration at 8K and 16K context with effectively identical generation speed (27.835 versus 27.667 tokens/second), output, and acceptance.
- Experiments 021 and 027 show the same precise MTP 2 prose configuration at 8K and 16K context with identical output and acceptance and similar generation speed (24.211 versus 24.144 tokens/second).
- Experiment 028 verifies actual multi-chunk prompt processing with a 2,655-token prompt and preserves the required reference identifier.

## Limitations

These are single samples per configuration, mostly short prompts. They do not establish a universal winner or broad quality equivalence. Fast mode remains experimental and may trade quality for speed. The host uses `i915`, not the potentially faster `xe` driver; no driver or GRUB change was made. No multiple 35B MoE concurrency test was performed because it requires explicit approval.

## Commit requirement

This record and its commit close the bounded Qwen4 iteration phase. Subsequent work is limited to the smaller-model concurrency check and the final verified comparison/recommendation.
