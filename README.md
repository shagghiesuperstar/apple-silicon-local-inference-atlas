# Apple Silicon local-inference atlas

A verified map of the engines, quantizers, model makers and uncensored/abliteration builders that matter for running LLMs on **Apple Silicon Macs** (MLX first). Verified on **Dec 10, 2026** against live sources: the Hugging Face API, the GitHub API and repo pages, X profiles, and project sites.

**Golden rule:** never guess. Every row cites what was checked. Anything not confirmed is marked UNVERIFIED; handles/orgs/repos that do not exist are listed as dropped.

Totals (2026-12-10 rev 2): 150 rows, 113 VERIFIED, 37 UNVERIFIED. Pool: 162 candidates.

| File | Contents |
|---|---|
| [latest/inference-engines.md](latest/inference-engines.md) | Engines, kernels, servers (oMLX, Splash, Kapitsa, MTPLX, Magnitude, uzu, mlx-lm, Ollama, LM Studio, llama.cpp ...) |
| [latest/uncensored-abliteration.md](latest/uncensored-abliteration.md) | Abliteration tools and uncensored model publishers (opt-in only) |
| [latest/model-engineering-quantizers.md](latest/model-engineering-quantizers.md) | Model makers, quantizers, MLX converters |
| [latest/watch-list.md](latest/watch-list.md) | Handles, repos and HF orgs to check first for new releases |
| [latest/ecosystem.csv](latest/ecosystem.csv) | Every row, machine-readable |

## Always use `latest/`

**Always use `latest/` for the current ranking; `snapshots/` keeps dated history; `data/pool.csv` is the growing pool.**

Stable raw links (these always point at the current ranking, because `latest/` is overwritten each week):
- Inference engines (Category 1): https://raw.githubusercontent.com/shagghiesuperstar/apple-silicon-local-inference-atlas/main/latest/inference-engines.md
- Uncensored / abliteration (Category 2): https://raw.githubusercontent.com/shagghiesuperstar/apple-silicon-local-inference-atlas/main/latest/uncensored-abliteration.md
- Model engineering / quantizers (Category 3): https://raw.githubusercontent.com/shagghiesuperstar/apple-silicon-local-inference-atlas/main/latest/model-engineering-quantizers.md
- Watch list: https://raw.githubusercontent.com/shagghiesuperstar/apple-silicon-local-inference-atlas/main/latest/watch-list.md
- All rows, CSV: https://raw.githubusercontent.com/shagghiesuperstar/apple-silicon-local-inference-atlas/main/latest/ecosystem.csv
- Growing pool: https://raw.githubusercontent.com/shagghiesuperstar/apple-silicon-local-inference-atlas/main/data/pool.csv

Note: in the CSV files under `latest/` and `snapshots/`, line 1 is the snapshot header; the CSV column header is line 2.

| Path | Contents |
|---|---|
| `latest/` | Current ranked lists (overwritten weekly) |
| `snapshots/YYYY-MM-DD/` | Dated, unchanged copy of `latest/` from that week's run |
| `data/pool.csv` | Every candidate ever considered, with first_seen, last_seen, last_rank and status; only grows |
| `data/ecosystem.csv` | Original 2026-12-10 machine-readable table (same rows as latest/ecosystem.csv) |
| [METHOD.md](METHOD.md) | Weekly refresh, verification and ranking method |
| [CHANGELOG.md](CHANGELOG.md) | Weekly entries: counts and movers (new in, dropped out, biggest rank changes) |

The top-level copies of the three category files and the watch list are kept so old links keep working; they point to `latest/`.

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
