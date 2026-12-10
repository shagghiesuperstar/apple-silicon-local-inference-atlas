# Apple Silicon local-inference atlas

A verified map of the engines, quantizers, model makers and uncensored/abliteration builders that matter for running LLMs on **Apple Silicon Macs** (MLX first). Verified on **Dec 10, 2026** against live sources: the Hugging Face API, the GitHub API and repo pages, X profiles, and project sites.

**Golden rule:** never guess. Every row cites what was checked. Anything not confirmed is marked UNVERIFIED; handles/orgs/repos that do not exist are listed as dropped.

Totals: 121 rows, 95 VERIFIED, 26 UNVERIFIED.

| File | Contents |
|---|---|
| [inference-engines.md](inference-engines.md) | Engines, kernels, servers (oMLX, Splash, Kapitsa, MTPLX, Magnitude, uzu, mlx-lm, Ollama, LM Studio, llama.cpp ...) |
| [uncensored-abliteration.md](uncensored-abliteration.md) | Abliteration tools and uncensored model publishers (opt-in only) |
| [model-engineering-quantizers.md](model-engineering-quantizers.md) | Model makers, quantizers, MLX converters |
| [watch-list.md](watch-list.md) | Handles, repos and HF orgs to check first for new releases |
| [data/ecosystem.csv](data/ecosystem.csv) | Every row, machine-readable |

## How to use
- New model or engine shows up: (1) read the author's own post/repo and model card, (2) check the HF API (`https://huggingface.co/api/models?author=<org>&sort=downloads&direction=-1&limit=10`; the author filter is **case-sensitive**), (3) check the GitHub repo (stars, last push, archived flag, license, newest tag), (4) only then recommend it.
- Trust order: the model author's own repo > mlx-community > well-known quantizers (lmstudio-community, unsloth, ddalcu, Jundot) > random uploaders.
- Uncensored/abliterated picks are offered only when the user has opted in. Always ask first.
- Vendor benchmark numbers (Mirai, Inco, MTPLX, Magnitude pages) are the vendor's own runs. Re-measure on the user's Mac before quoting them.
- Status words: VERIFIED = the entry exists and its main claim was confirmed on a live source on Dec 10, 2026. UNVERIFIED = it exists but the claim could not be confirmed. NOT FOUND = the handle/org/repo does not exist (those are listed under "dropped", not in the tables). Sub-claims that failed are written in the evidence column.

## Safety note: abliterated weights
Only use safetensors, pin the exact commit SHA, never enable `trust_remote_code`, and compare the config against the base model's architecture (layer count, heads, vocab, chat template) before loading. Prefer the base-org-adjacent builders in this list over unknown uploaders. GGUF from strangers is also an unsigned binary blob: check the hash against the Hugging Face page. OBLITERATUS telemetry is on by default on its HF Space; set `OBLITERATUS_TELEMETRY` yourself on local runs. BaseRT's CLI self-updates daily. Abliteration can lower capability: re-run quality checks (needles + small coding tasks) against the base.

## Limits
Stars, downloads and tags change daily. HF "MLX" counts use the `mlx` tag only, so some MLX builds carry other tags. X bios were read; posts were not audited. Vendor speed claims were not re-measured. No secrets or tokens are in this repo.

## License
Data: CC-BY-4.0 (see LICENSE). Attribution: "Apple Silicon local-inference atlas, shagghiesuperstar, Dec 10, 2026".
