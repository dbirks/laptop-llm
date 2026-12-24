# Experiment results

Each experiment must have a results file and a Git commit. Include failed runs and note any missing measurement rather than inventing a value.

## Required fields

- iteration, date, engine, container/image or host binary version
- model repository, quantization, and file hashes when available
- host kernel driver, engine backend, context size, sampling settings
- exact command or compose configuration used
- prompt file and prompt token count when available
- time to first token, prompt processing tokens/second, generation tokens/second
- MTP acceptance rate when applicable
- memory use and disk use when available
- quality check: exact-match result, reference comparison, or manual review notes
- notes, failures, and limitations

Use the same prompt files in `experiments/prompts/` for cross-engine comparisons. Do not compare speeds from different prompts, context sizes, or sampling settings as though they were equivalent.
