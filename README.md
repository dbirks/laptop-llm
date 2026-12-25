# local-llm

Private, reproducible local-inference experiments for an Intel Core Ultra 7 165H / Intel Arc Meteor Lake system.

## Status

- Local Git repository: initialized and populated with reproducible configurations, experiment records, and commits.
- GitHub remote: not configured. The GitHub owner and repository name require explicit confirmation before a private repo is created or pushed.
- Benchmark series: completed through the documented plateau and safe 4B concurrency checks. See the [final report](docs/final-report.md).

## Repository contents

- `compose.yml` and `docker/`: pinned InferZero Docker configuration.
- `experiments/prompts/`: fixed coding, prose, and long-context prompts.
- `results/`: iteration records, baseline summary, and result protocol; raw responses remain ignored.
- `docs/research.md`: official, developer-reported, independent, and local evidence.

Model weights, caches, credentials, recordings, and large raw logs are excluded by `.gitignore`.

## Safety

Do not change the i915/xe driver or GRUB configuration without explicit approval. Do not stop processes you did not start. Never use `pkill`, `killall`, or broad kill commands; only stop processes started for an experiment by exact PID. Ask before installing system packages or stopping existing services.
