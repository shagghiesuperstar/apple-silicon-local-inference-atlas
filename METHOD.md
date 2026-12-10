# Weekly method

Once a week the three ranked lists are refreshed, re-ranked and saved as a dated snapshot. `latest/` always holds the current ranking.

## Golden rule
Never guess. Every status and rank change must cite what was checked: the actual files, the model card, the repo at a pinned version/tag, the HF or GitHub API response, or a measured run. Anything not confirmed is labeled **UNVERIFIED**. Handles, orgs or repos that do not exist are **NOT FOUND**.

## 1. Refresh candidates
1. **X watch list** ([latest/watch-list.md](latest/watch-list.md)): read the watched handles' recent posts and threads. Read the author's own post and thread first, then their blog/repos, to learn why a model or engine exists and which inference engine the author built and recommends.
2. **Hugging Face API**: `https://huggingface.co/api/models?author=<org>&sort=createdAt&direction=-1&limit=20`. The author filter is **case-sensitive** (e.g. `netprojects`, not `NetProjects`; `zai-org`, not `THUDM`). Check model card, license, format (safetensors vs pickle/.bin), `trust_remote_code` needs, and commit SHA.
3. **GitHub**: for each repo record stars, last push date, archived flag, license and latest release tag (`https://api.github.com/repos/<owner>/<repo>` and `https://github.com/<owner>/<repo>/releases/latest`).
4. Add any new candidate found to `data/pool.csv` (new row, `first_seen` = this run's date). Never delete pool rows.

## 2. Verify
- Status per candidate:
  - **VERIFIED**: exists and its main claim was confirmed on a live source this run.
  - **UNVERIFIED**: exists but the claim could not be confirmed, or only a vendor's own benchmark supports it.
  - **NOT FOUND**: the handle/org/repo does not exist or is empty.
  - **ARCHIVED**: the repo is archived on GitHub or the project says it is superseded.
- Vendor speed/quality numbers are the vendor's own runs; label them as such and re-measure on the user's Mac before quoting.
- Update `last_seen` for every candidate re-checked.

## 3. Rank (top 50 per category)
Criteria, in order, applied per category:
1. **Apple Silicon relevance**: runs on, or directly serves, Apple Silicon Macs (Mac Studio, MacBook Pro, Mac mini). Non-Mac or Linux/Windows-only projects rank low or are dropped.
2. **MLX-first**: MLX-native engines, MLX builds and MLX converters rank above GGUF/llama.cpp-only ones, all else equal.
3. **Recency / activity**: recent pushes, releases, new model uploads; archived or stale projects move down.
4. **Verified quality claims**: refusal rates, benchmark or quality results that were checked at the source. Unverified claims do not raise a rank.
5. **Safety**: safetensors only, pinned commit SHA, no `trust_remote_code`, clear license. Pickle weights, custom code or unsigned blobs move a candidate down.

Categories:
- **Category 1, inference engines**: engines, kernels and servers.
- **Category 2, uncensored / abliteration**: abliteration tools and uncensored model publishers (opt-in only; always ask the user first).
- **Category 3, model engineering / quantizers**: base-model makers, quantizers and MLX converters.

## 4. Write the weekly output
For run date `YYYY-MM-DD`:
1. Create `snapshots/YYYY-MM-DD/` with the five files: `inference-engines.md`, `uncensored-abliteration.md`, `model-engineering-quantizers.md`, `watch-list.md`, `ecosystem.csv`. Each starts with the header line `Snapshot: YYYY-MM-DD · ranked top 50 · see snapshots/ for history`.
2. Overwrite `latest/` with the identical five files. Do not edit older snapshot folders.
3. Update `data/pool.csv`: append new candidates; update `last_seen`, `last_rank`, `status`, `in_latest`. The pool only grows.
4. Add an entry at the top of `CHANGELOG.md`: counts per list (entries, VERIFIED, UNVERIFIED), and movers versus the previous snapshot: **new in**, **dropped out** (left the top 50; stays in the pool), **biggest rank changes**.
5. Keep the top-level files as pointers to `latest/`. Do not change LICENSE.

## 5. Stable links
Always link to `latest/` for the current ranking:
- https://raw.githubusercontent.com/shagghiesuperstar/apple-silicon-local-inference-atlas/main/latest/inference-engines.md
- https://raw.githubusercontent.com/shagghiesuperstar/apple-silicon-local-inference-atlas/main/latest/uncensored-abliteration.md
- https://raw.githubusercontent.com/shagghiesuperstar/apple-silicon-local-inference-atlas/main/latest/model-engineering-quantizers.md
- https://raw.githubusercontent.com/shagghiesuperstar/apple-silicon-local-inference-atlas/main/latest/watch-list.md
- https://raw.githubusercontent.com/shagghiesuperstar/apple-silicon-local-inference-atlas/main/latest/ecosystem.csv
- Pool: https://raw.githubusercontent.com/shagghiesuperstar/apple-silicon-local-inference-atlas/main/data/pool.csv

## pool.csv columns
`category, name, url, first_seen, last_seen, last_rank, status, in_latest, links, what_it_is_for, evidence`
- `last_rank` is the rank in the most recent snapshot where the candidate was ranked; empty if never ranked (e.g. dropped links).
- `in_latest` = yes if the candidate is in the current `latest/` lists.
