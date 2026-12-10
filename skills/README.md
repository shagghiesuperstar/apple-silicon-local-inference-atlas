# skills/: full reference Parts for the Local Inference Optimizer Grok Bot template

These are the full reference Parts the Grok Bot template fetches at runtime (with `curl`, from the raw URLs under `main/skills/`). Last verified 2026-12-10.

The template's four inline skills (getting-started, safety, setup, run) keep only the rules, gates and config-file maps. Long text, code, FAQs and examples live here. If a fetch fails, the bot uses its inline rules and says the reference was unavailable.

| File | Parts it contains |
|---|---|
| [local-inference-safety.md](local-inference-safety.md) | `local-inference-secret-hygiene`, `local-inference-model-card-and-download` |
| [local-inference-setup.md](local-inference-setup.md) | `local-inference-setup-and-sizing`, `local-inference-engines-and-settings`, `local-inference-multi-mac-cluster`, `local-inference-ecosystem-reference`, `local-inference-digest` |
| [local-inference-run.md](local-inference-run.md) | `local-inference-benchmarks`, `local-inference-health-and-fixes`, `local-inference-harnesses`, `local-inference-updates-and-dashboard` |
| [local-inference-engines-and-settings.md](local-inference-engines-and-settings.md) | standalone copy of the engines-and-settings Part (config file map for every engine) |
| [local-inference-multi-mac-cluster.md](local-inference-multi-mac-cluster.md) | standalone copy of the multi-mac-cluster Part (exo) |
| [verify_download.py](verify_download.py) | download safety gate script; the template pins its SHA-256 `a6331ac655a32706e7d23a1a3fe18605d5893fefebbb52987a5f0c54c5ea1059` |
| [omlx_budget.py](omlx_budget.py) | memory plan script; the template pins its SHA-256 `e89f75c3f111cec365870acc0c51ba375fbd6e7b325be6fec42d8c8f34d3fc54` |

The two scripts are hash-pinned: the bot fetches each to `/tmp`, checks the SHA-256 against the value pinned in its skill, and only then runs it. If you change a script here, the pinned hash in the template must change too.

Nothing in `latest/` or `snapshots/` depends on these files.
