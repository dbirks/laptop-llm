# local-llm

Private, reproducible local-inference experiments for an Intel Core Ultra 7 165H / Intel Arc Meteor Lake system.

## Status

- Local Git repository: initialized for experiment tracking.
- GitHub remote: not configured. The GitHub owner and repository name require explicit confirmation before a private repo is created or pushed.
- Current focus: InferZero with Qwen4 UD-IQ4_XS and its built-in updated MTP head, with llama.cpp Vulkan or Ollama as baselines.

## Planned work

1. Verify engine, model, Intel driver, and Docker `/dev/dri` compatibility.
2. Create reproducible `compose.yml` configurations and an experiment results schema.
3. Run bounded baseline and tuning iterations, committing each result, including failures.
4. Evaluate safe concurrency and produce a final comparison with the best verified configuration.

Model weights, caches, credentials, recordings, and large raw logs are excluded by `.gitignore`.

## Safety

Do not change the i915/xe driver or GRUB configuration without explicit approval. Do not stop processes you did not start. Never use `pkill`, `killall`, or broad kill commands; only stop processes started for an experiment by exact PID. Ask before installing system packages or stopping existing services.
