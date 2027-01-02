# Changelog

Weekly round-up of the three ranked lists. Newest first. Method: [METHOD.md](METHOD.md).

## 2026-12-28 · weekly refresh

Weekly refresh per [METHOD.md](METHOD.md). Sources fetched this run: GitHub API (stars, last push, archived flag, license, latest release, newest tag) for every GitHub repo in the lists and pool, plus new candidates; Hugging Face API (`author=` filter, case-sensitive, newest 20, plus model counts) for every HF org/author in the lists and pool; website HTTP checks for every linked site; X user lookup for all 62 listed X handles/accounts plus newly seen accounts; X recent posts since 2026-12-21 for all 38 watch-list handles (retweets excluded) and three X searches (Apple Silicon/MLX engine releases, uncensored/abliteration on Mac/MLX, MLX quantization). VERIFIED = existence, activity and bio/description re-fetched this run. Vendor and author speed/quality numbers stay vendor-run and were not re-measured. For high-volume watch-list handles, older pages back to 2026-12-21 were cut off by X rate limits (HTTP 429).

| List | File in latest/ | Entries | VERIFIED | UNVERIFIED | ARCHIVED | NOT FOUND |
|---|---|---|---|---|---|---|
| Category 1: inference engines, kernels, servers | [latest/inference-engines.md](latest/inference-engines.md) | 50 | 44 | 6 | 0 | 0 |
| Category 2: uncensored / abliteration | [latest/uncensored-abliteration.md](latest/uncensored-abliteration.md) | 50 | 41 | 8 | 1 | 0 |
| Category 3: model makers, quantizers, MLX community | [latest/model-engineering-quantizers.md](latest/model-engineering-quantizers.md) | 50 | 49 | 1 | 0 | 0 |
| All rows, machine-readable | [latest/ecosystem.csv](latest/ecosystem.csv) | 150 | 134 | 15 | 1 | 0 |
| Watch list | [latest/watch-list.md](latest/watch-list.md) | 38 X handles (+3), 25 GitHub repos (+6), 29 HF orgs, PyPI mlx-optiq (+1) | n/a | n/a | n/a | n/a |

**Category 1: inference engines, kernels, servers**
- New in: DwarfStar (ds4, antirez) (#23, VERIFIED), Inferrax (erfanzar) (#35, VERIFIED), vllm-metal (vLLM on Apple Silicon) (#42, VERIFIED), Konyok (oy-ai) (#43, UNVERIFIED; speed claim is vendor-only).
- Dropped out of top 50 (stay in pool): @twid (DaywardAI / SparkESP32) (was #40, UNVERIFIED), @hnshah (was #44, UNVERIFIED), @TeksEdge (was #47, UNVERIFIED), @bleysg (was #48, UNVERIFIED).
- Biggest rank changes (old -> new; shifts come from new inserts above them and from dropped rows below them): @MichaelGannotti 41 -> 44, exo 42 -> 45, Rapid-MLX server 43 -> 46, oxil (@zach0028_) 34 -> 36, Qwegn (@bangkokru) 35 -> 37, nanoattention (@rachpradhan) 36 -> 38.
- Other: @StijnSmits (qwen4-mlx-ring) (#17) changed VERIFIED -> UNVERIFIED: GitHub s-smits/qwen4-mlx-ring now redirects to s-smits/qwen4-blood-ring, whose README describes a pure-Blood + Metal 4 runtime with no MLX in the serving path. Pool only (not ranked): Refract (CerebralCoding/refract), HorizonKV / HKV (ashhart/HKV), Quench (DeeStiz/quench), MOCA (actual-computer/MOCA), SandRunes (KyaniteLabs/SandRunes), Oktin (oktin-labs/oktin, UNVERIFIED: README says its Metal backend is awaiting an Apple Silicon receipt). Release updates recorded in row evidence include oMLX v0.8.10.dev1, Splash 1.9.3, uzu 0.7.18, TensorFold v1.5.0, MTPLX v3.2.0, OXIL v0.3.7, Rapid-MLX v1.2.4, Genie v0.10.0.

**Category 2: uncensored / abliteration**
- New in: joshuaswarren (HF) (#46, VERIFIED; in the pool since 2026-12-21).
- Dropped out of top 50 (stay in pool): @nucleusimplode (was #31, UNVERIFIED).
- Biggest rank changes (old -> new): @JohnShepherd00 32 -> 31, @dubidubabap 33 -> 32, @HuggingModels 34 -> 33, @parves075 35 -> 34, heretic-org 36 -> 35, p-e-w (HF) 37 -> 36 (all one place up after the #31 drop); bydlosoft 45 -> 44, peterclift 46 -> 45.
- Other: Heretic (p-e-w/heretic) is still ARCHIVED on GitHub. New this week from listed publishers: OBLITERATUS Ling-3.3-flash and GLM-5.4 OBLITERATED, spellbreak NemoChonk-Flash-422B-A24B-uncensored, orcarouter Hy4.1-flash and GLM-5.4 abliterated, pastashrimps DeepSeek-V4.1-Flash-1214 abliterated MLX oQ2.5h. Uncensored picks remain opt-in.

**Category 3: model makers, quantizers, MLX community**
- New in: OptiQ (mlx-optiq) (#32, VERIFIED): MLX-native mixed-precision quantizer, PyPI mlx-optiq 0.9.4 (2026-12-27); OptiQ quants published on mlx-community.
- Dropped out of top 50 (stay in pool): @WescheNex1q (was #19, UNVERIFIED).
- Biggest rank changes (old -> new): Moonshot / Kimi 20 -> 19, Cohere 21 -> 20, Meta Llama 22 -> 21, OpenAI gpt-oss 23 -> 22, Tencent 24 -> 23, SenseNova 25 -> 24 (one place up after the #19 drop).
- Other: inclusionAI released Agent-Venus-35BA3B and Agent-Venus-125BA6B (2026-12-22), now widely converted to MLX by listed quantizers.

**Other notable changes**
- **Watch list:** 3 new X handles (@ashxhart, @antirez, @eraznafre), 6 GitHub repos and PyPI mlx-optiq added. X @beamivalice (Sushi) still NOT FOUND.
- **Pool:** 193 -> 204 candidates (11 new, first_seen 2026-12-28: 5 new ranked entries + Refract, HorizonKV / HKV, Quench, MOCA, Oktin, SandRunes); pool only grows. All existing rows kept; last_seen set to 2026-12-28 for every row.
- Safety flags: Sushi license field is still NOASSERTION; OptiQ site links no public source repo. Uncensored picks remain opt-in.

## 2027-01-01 · skills/: engines-and-settings refresh (oMLX v0.8.10rc1, mlx-serve v27.1.1, llama.cpp b13895, uzu 0.7.20) and Pirate Face spill v0.9.4

- [skills/local-inference-engines-and-settings.md](skills/local-inference-engines-and-settings.md) and the engines-and-settings Part in [skills/local-inference-setup.md](skills/local-inference-setup.md):
  - Refreshed engine release checks (2027-01-01): oMLX stable still v0.8.9 (GitHub latest is release candidate **v0.8.10rc1**), **mlx-serve v27.1.1** stable, **llama.cpp b13895** (stable still v1.3.0), **uzu 0.7.20**, vllm-metal dev **v0.36.0.dev20270101030533**, Ollama tags v0.41.0-rc2/rc3 without releases; others unchanged; no new macOS security releases. llama.cpp, mlx-serve and uzu engine table rows updated.
  - mlx-serve install note: stable v27.1.1 (and v27.1.1-pre-release.1) default `--host` to 127.0.0.1; through v26.12.6 it bound 0.0.0.0. Still pass `--host 127.0.0.1` unless LAN access is wanted.
  - Added `Field lesson (2027-01-01 refresh)`: oMLX v0.8.10rc1 upgrade notes (negative temperature refused, one-time prompt recompute, Homebrew `omlx` now means the app), mlx-serve v27.1.1 size-unit and Splash limits, llama.cpp `add_generation_prompt` false now passed to Jinja (#36520) and character-based Jinja string ops (#36396), uzu 0.7.20 Metal MoE kernel changes.
- [skills/local-inference-pirateface.md](skills/local-inference-pirateface.md): spill row updated to **v0.9.4** (new `upload_slots`, per-torrent `sequential` and `prioritize_first_last`); added the Jan 1, 2027 re-check to Sources (pf still 0.4.1, qBittorrent 5.3.2, Transmission 4.1.5).
- [skills/README.md](skills/README.md): updated sync summary to 2027-01-01.

## 2026-12-31 · skills/: engines-and-settings refresh (TensorFold v1.5.1 Hy4-flash on Metal, llama.cpp v1.3.0 / b13876, vllm-metal dev v0.36.0.dev20261231072511)

- [skills/local-inference-engines-and-settings.md](skills/local-inference-engines-and-settings.md) and the engines-and-settings Part in [skills/local-inference-setup.md](skills/local-inference-setup.md):
  - Refreshed engine release checks (2026-12-31): **llama.cpp b13876** with stable versioned release **v1.3.0** (same commit as nightly b13865; Homebrew still 1.2.0), vllm-metal stable still v0.36.0.post1 (newest dev **v0.36.0.dev20261231072511**); others unchanged; no new macOS security releases. llama.cpp engine table row updated to b13876 / v1.3.0.
  - Added `Field lesson (2026-12-31)`: TensorFold v1.5.1 routes Hy4-flash to Metal (context range, Engram memory split, residency-set 70% limit, docs vs source for `--prompt-cache-gib`).
  - Added `Field lesson (2026-12-31 refresh)`: llama.cpp v1.3.0 notes, DFly2 now allowed with a quantized KV cache and an mmproj (#36345), Metal MUL_MAT alignment and F32 accumulator for BF16 flash attention, HY4 Flash rotated-key fix; vllm-metal dev native Qwen3.5/3.8 MTP on hybrid GDN targets, KV-offload read mode and disk-cap fixes, Qwen3.5/3.6 block-FP8 image/video defaults.
- [skills/README.md](skills/README.md): updated sync summary to 2026-12-31.

## 2026-12-30 · skills/: engines-and-settings release refresh (oMLX v0.8.10.dev2, llama.cpp b13843, vllm-metal dev v0.36.0.dev20261230213717, DwarfStar 18495dccf9)

- [skills/local-inference-engines-and-settings.md](skills/local-inference-engines-and-settings.md) and the engines-and-settings Part in [skills/local-inference-setup.md](skills/local-inference-setup.md):
  - Refreshed engine release checks (2026-12-30): oMLX dev prerelease **v0.8.10.dev2** (stable still 0.8.9), **llama.cpp b13843**, vllm-metal stable still v0.36.0.post1 (drops vLLM 0.35.0 compatibility; newest dev **v0.36.0.dev20261230213717**), DwarfStar `antirez/ds4` main **18495dccf9**, and macOS security check (no new releases in the past 24h). llama.cpp engine table row updated to b13843.
  - Added `Field lesson (2026-12-30)`: oMLX v0.8.10.dev2 config deltas (engine-wide `cache.cache_compression`, per-model `max_concurrent_requests` and embedding prompt keys, DFlash no longer conflicts with LoRA adapters, SSD cache recompute on upgrade, stronger `presence_penalty`); llama.cpp `draft-dfly` spec type for HY4 Flash, Metal fa-vec tunings for M6 / M5 Ultra, dflash reserve-buffer fix, Anthropic `/v1/messages` streaming fix, `--moe-cache-fit` mmap note; vllm-metal dev image/video defaults for Qwen3.5/3.6 block-FP8 and `_metal_auto_pool` KV offload; DwarfStar Mistral 5 image sizing fix; Ollama v0.41.0 release candidates noted (stable still v0.40.26).
- [skills/README.md](skills/README.md): updated sync summary to 2026-12-30.

## 2026-12-29 · skills/: engines-and-settings release refresh (llama.cpp b13808, vllm-metal v0.36.0.post1, MTPLX v3.2.1, DwarfStar c9f4f1ed43)

- [skills/local-inference-engines-and-settings.md](skills/local-inference-engines-and-settings.md) and the engines-and-settings Part in [skills/local-inference-setup.md](skills/local-inference-setup.md):
  - Refreshed engine release checks (2026-12-29): **llama.cpp b13808**, **vllm-metal v0.36.0.post1** stable (restores vLLM-Omni server startup on the PyTorch MPS backend), **MTPLX v3.2.1** (repair release; `mtplx/config.py` identical to v3.2.0), DwarfStar `antirez/ds4` main **c9f4f1ed43**, and macOS security check (no new releases in the past 24h). Engine table rows for llama.cpp, vllm-metal and MTPLX updated to match.
  - Added `Field lesson (2026-12-29)`: llama.cpp disk prompt-cache files now mode 0600 via `mkstemp` (b13808), `--swa-full` slot restore keeps SWA cells (b13791), K-shift RoPE fix (b13789), Metal fusion fix (b13804), preset docs use `load-mode = mmap`; MTPLX 3.2.1 fixes; vllm-metal post1; DwarfStar min-p 0.005 default on Nano/Flash, `ds4-agent --api` remote Chat Completions mode (with its data-sharing warning) and identical-tool-round loop escape.
- [skills/README.md](skills/README.md): updated sync summary to 2026-12-29.

## 2026-12-28 · skills/: engines-and-settings release refresh (llama.cpp b13773, Splash 1.9.3, vllm-metal v0.36.0, mlx-serve prerelease v27.1.1-pre-release.1, uzu 0.7.19) and Pirate Face qBittorrent cask 5.3.2

- [skills/local-inference-engines-and-settings.md](skills/local-inference-engines-and-settings.md) and the engines-and-settings Part in [skills/local-inference-setup.md](skills/local-inference-setup.md):
  - Refreshed engine release checks (2026-12-28): **llama.cpp b13773**, **Splash 1.9.3**, **vllm-metal v0.36.0** stable (tracks vLLM 0.36.0, drops vLLM 0.35.0 compatibility), mlx-serve prerelease `v27.1.1-pre-release.1` (stable stays v26.12.6), **uzu 0.7.19**, and macOS security check (no new releases in the past 24h). Engine table rows for llama.cpp, vllm-metal, mlx-serve and uzu updated to match.
  - Added `Field lesson (2026-12-28)`: llama.cpp `--moe-cache-host-mib` host RAM tier (b13758), foreground `llama serve` (b13759), MiniCPM-o 5.5 support (b13762); Splash 1.9.3; vllm-metal v0.36.0; mlx-serve prerelease changes; uzu 0.7.17–0.7.19.
- [skills/local-inference-pirateface.md](skills/local-inference-pirateface.md): Homebrew cask `qbittorrent` is now **5.3.2** (default client line and client table updated), plus a Dec 28 re-check source line: 5.3.2 moves Web UI settings from `Preferences/WebUI/*` to `WebUI/*`, and whether `scripts/qbt_webui_prefs.py` keys migrate on a fresh install is UNVERIFIED on a Mac.
- [skills/README.md](skills/README.md): updated sync summary to 2026-12-28.

## 2026-12-27 · skills/: engines-and-settings release refresh (oMLX v0.8.10.dev1 + Homebrew cask collision, llama.cpp b13735 `--act-type bf16`, DwarfStar f2593ef876)

- [skills/local-inference-engines-and-settings.md](skills/local-inference-engines-and-settings.md) and the engines-and-settings Part in [skills/local-inference-setup.md](skills/local-inference-setup.md):
  - Refreshed engine release checks (2026-12-27): **llama.cpp b13735** (`b13733` opt-in `--act-type bf16`), oMLX dev prerelease `v0.8.10.dev1` (stable stays v0.8.9), Ollama Homebrew formula now 0.40.26, vllm-metal dev `v0.36.0.dev20261227223407`, DwarfStar `antirez/ds4` main `f2593ef876`, and macOS security check (no new releases in the past 24h).
  - oMLX install line now notes to always qualify tap commands (`jundot/omlx/omlx`) because `homebrew/cask` now ships an `omlx` cask (#7088).
  - Added `Field lesson (2026-12-27)`: oMLX `v0.8.10.dev1` settings deltas and cask collision, llama.cpp `--act-type` / `LLAMA_ARG_ACT_TYPE` and top-k-from-logits sampling, ds4 loop escaping on by default (`--no-loop-escaping`), image bytes in `/save`, Mistral 5 Metal speedup.
- [skills/README.md](skills/README.md): updated sync summary to 2026-12-27.
## 2026-12-26 · skills/: engines-and-settings release refresh (MTPLX 3.2.0, DwarfStar 3386db4074, llama.cpp b13723) and Pirate Face pf 0.3.21–0.4.1

- [skills/local-inference-engines-and-settings.md](skills/local-inference-engines-and-settings.md) and the engines-and-settings Part in [skills/local-inference-setup.md](skills/local-inference-setup.md):
  - Refreshed engine release checks (2026-12-26): **llama.cpp b13723** (`common/arg.cpp` and `common/arg.h` identical vs `b13714`; OpenCL/SYCL/Vulkan fixes + Granite residual scale skip), **MTPLX v3.2.0** (`mtplx/config.py` identical vs `v3.1.0`), **DwarfStar** `antirez/ds4` main `3386db4074`, vllm-metal dev builds (MPS docs, #1726 structured outputs on MPS), oMLX `main` activity, and macOS security check (no new releases in the past day).
  - Added `Field lesson (2026-12-26): MTPLX 3.2.0 & DwarfStar ds4 3386db4074`: MTPLX 3.2.0 adds Mistral 5 Nano and new CLI flags; ds4 adds calibrated 2-bit trellis experts (rebuild `ds4` before loading them) and Mistral 5 Nano/Flash support, plus a secret-hygiene warning that the `ds4-agent` chat log stores the first line of each shell command in plain text.
- [skills/local-inference-pirateface.md](skills/local-inference-pirateface.md): pf **0.3.21–0.4.1** — CLI pin/version line (v0.4.1 hashes, Model Packing Standard v1.2), four new rows in the recent-changes table (0.3.21 commit-pinned torrents and infohash change, `--name` only with `--direct`; 0.3.22 `PF_NO_DHT`/`--no-dht` also disables PEX; 0.4.0 Packing Standard v1.2 and Smart Seeding per-file torrents/resume data/safety hardening; 0.4.1 compact heartbeat fixing HTTP 413), privacy step 7 updated for PEX, and a Dec 26 re-check source line.
- [skills/README.md](skills/README.md): updated sync summary to 2026-12-26 (pf 0.4.1, llama.cpp b13723, MTPLX 3.2.0).
## 2026-12-25 · skills/: engines-and-settings release refresh (Splash 1.9.2, llama.cpp b13714, DwarfStar c2337bdf2e, vllm-metal dev, Ollama cask 0.40.26)

- [skills/local-inference-engines-and-settings.md](skills/local-inference-engines-and-settings.md) and the engines-and-settings Part in [skills/local-inference-setup.md](skills/local-inference-setup.md):
  - Refreshed engine release checks (2026-12-25): **Splash 1.9.2** (added `Field lesson (2026-12-25): Splash 1.9.2`; Homebrew formula/cask `1.9.2`; changed `--activations` default to `auto` for every model except Inkling-2, including Qwen4 and Muse Glimmer — pass `--activations bf16` for BF16 parity; affine-quantized MLX vision towers, full-context SSD cache for Muse and Inkling-2-Mini, tensors >2 GiB, oQh v2 beyond Qwen4, HTTPS fallback for slow Xet downloads up to 50 GB, Responses API `tool_search`, and breaking/upgrade notes on cold caches, `splash-replies`, `timings.prompt_n`, and Status schema v9), **llama.cpp b13714** (`common/arg.cpp` and `common/arg.h` byte-identical vs `b13706`; `b13707` #35240 added video reading in `/v1/systemone`, `b13711` kept `gemma4` per-layer input embeddings contiguous for multi-device split), **DwarfStar** `antirez/ds4` main `c2337bdf2e` (`README.md` byte-identical vs `dd23541`; 8 commits including V4.1 vision attention Metal tiling, live continuation image reuse, Responses tool-arg streaming/keepalive, HTTP upload timeout recovery, and `ds4-agent` compaction thinking exclusion), **vllm-metal** dev build `v0.35.0.dev20261225155126` (#1710 LongRoPE factors by `max_model_len`), **Ollama** Homebrew cask `ollama-app` updated `0.40.25` -> `0.40.26` (formula still `0.40.25`), and macOS security check (no new releases in the past 24 hours).
- [skills/README.md](skills/README.md): updated sync summary to 2026-12-25 (Splash 1.9.2, llama.cpp b13714).
## 2026-12-24 · skills/: engines-and-settings release refresh (llama.cpp b13706, Ollama v0.40.26, Bionic 1.2.9, vllm-metal dev) and Pirate Face pf 0.3.19–0.3.20

- [skills/local-inference-engines-and-settings.md](skills/local-inference-engines-and-settings.md) and the engines-and-settings Part in [skills/local-inference-setup.md](skills/local-inference-setup.md):
  - Refreshed engine release checks (2026-12-24): **llama.cpp b13706** (`common/arg.cpp` and `common/arg.h` byte-identical vs `b13676`/`b13639`; `b13699` #34451 added embeddings span-pooling API `pool_groups`/`pool_unit` in `tools/server/README.md`; Homebrew formula `llama.cpp` tracks `1.2.0` at tag `v1.2.0`), **Ollama v0.40.26** (`envconfig/config.go` unchanged vs `v0.40.25`; native agent runtime #20443 with `--permission-mode` `ask|auto|full`, `ollama run -x` JSON chat save/load #20819, Responses API item buffering #20733, blank tool args #20595, Muse Glimmer parser fixes #20728/#20855, macOS installer launch path fix #16640; Homebrew formula/cask still `0.40.25`), **LM Studio** changelog **Bionic 1.2.9** (Dec 24), **vllm-metal** dev build `v0.35.0.dev20261224081219` (CI-only #1691), and macOS security check (no new releases in the past 24 hours).
- [skills/local-inference-pirateface.md](skills/local-inference-pirateface.md): updated from pf 0.3.18 to **pf 0.3.20** (covering v0.3.19–v0.3.20, Dec 23–24, 2026): Xet-first `pf work` file reads via `hf_xet` 1.7+ with plain HTTP fallback and `--connections` 1–8 (#566), Smart Seeding no-progress model parking (#477) and first-plan retry (#586), per-process torrent staging dirs with leftover cleanup (#511), `pf seed` no-args example commands (#590), oversized-job pre-hash check in `pf work` (#593), paginated HF file list past 10,000 entries in `pf submit` (#594), and same-size multi-piece file counting (#595); pinned install and checklist updated to `0.3.20`, and qBittorrent `release-5.3.2` (Homebrew cask still `5.2.3`) noted in sources.
- [skills/README.md](skills/README.md): updated sync summary and Pirate Face row to pf 0.3.20, llama.cpp b13706, and Ollama v0.40.26.

## 2026-12-23 · skills/: engines-and-settings release refresh (oMLX v0.8.9, llama.cpp b13676, vllm-metal dev, macOS Tahoe 26.7.5) and Pirate Face pf 0.3.11–0.3.18

- [skills/local-inference-engines-and-settings.md](skills/local-inference-engines-and-settings.md) and the engines-and-settings Part in [skills/local-inference-setup.md](skills/local-inference-setup.md):
  - Refreshed engine release checks (2026-12-23): **oMLX v0.8.9** (new engine-wide `splash_exact_cached_states` and per-model `additional_aliases`, batched DFlash for Muse Glimmer 1.5, Prefill Accelerator V2 layer streaming, Splash `logit_bias`/`no_repeat_ngram_size`/`xtc_probability` HTTP 400 + Flint MLX + `X-oMLX-Cache: off`, M5 kernel warning, one-time SSD cache recompute on upgrade, Web UI Save-to-apply, `--model-dir`, NAT cluster helper pairing, Jina Embeddings v5/v5.1, D3.1 decision models, Responses API `additional_tools`; no new security advisories), **llama.cpp b13676** (`common/arg.cpp`, `common/arg.h`, and `tools/server/README.md` byte-identical vs `b13639`), **vllm-metal** dev build `v0.35.0.dev20261223190713`, and **macOS Tahoe 26.7.5** (`boringssl` CVE-2026-114015 only; no Metal/GPU inference changes).
- [skills/local-inference-pirateface.md](skills/local-inference-pirateface.md): updated from pf 0.3.10 to **pf 0.3.18** (covering v0.3.11–v0.3.18, Dec 22–23, 2026): `--hashing-threads`/`--connections` on `--build`, `pf work` >3 MB `.torrent` rejection, standalone `pf seed --build` with auto-naming, `pf seed --budget SIZE --client qbittorrent` (qBittorrent 4.5+), incompatible-flag errors on `--build`/`--budget`, lower RAM + macOS RAM fix (#555, #559) and automatic download resume on restart (#553), 4-way concurrent `--budget` downloads + 3-row status footer (#551, #563), Model Packing Standard v1.1 skipped-file rule restored (#570), and key-like file warning unless `--include-key-files` (#573); pinned install and checklist updated to `0.3.18`, `spill` v0.9.3 release date updated to Dec 22, 2026.
- [skills/README.md](skills/README.md): updated sync summary and Pirate Face row to pf 0.3.18, oMLX 0.8.9, and llama.cpp b13676.

## 2026-12-22 · skills/: engines-and-settings release refresh (llama.cpp b13639, MLX v0.33.0, SGLang v1.0.1, uzu 0.7.16, Bionic 1.2.8) and Pirate Face pf 0.3.8–0.3.10

- [skills/local-inference-engines-and-settings.md](skills/local-inference-engines-and-settings.md) and the engines-and-settings Part in [skills/local-inference-setup.md](skills/local-inference-setup.md):
  - Refreshed engine release checks (2026-12-22): **llama.cpp b13639** (new `--prompt-hints [on|off]` / `LLAMA_ARG_PROMPT_HINTS`, default `on`; XDG `config.ini` migration to `${XDG_CONFIG_HOME:-~/.config}/llama/config.ini`; Llama Chat `ui.json` via `/storage/settings`; `llama service` socket `~/.llama/service.sock`), **MLX v0.33.0** (GitHub release published Dec 22: `MLX_ENABLE_INT8_QMM=1`, `MLX_COMPILE_RECOMPUTE=1`, Metal SDPA/conv1d/GEMM updates; no prebuilt wheels for macOS 14 / Python 3.10 / Ubuntu 22.04), **SGLang v1.0.1** (`SGLANG_USE_MLX` moved to `environ.py:1377`, MPS Unlimited-OCR v2 KV pool sizing/warmup), **uzu 0.7.16** (no release notes body; `storage/path.rs` 404 at tag 0.7.16, UNVERIFIED), **LM Studio** changelog Bionic 1.2.8 / 1.2.7 notes, and **vllm-metal** dev build check.
- [skills/local-inference-pirateface.md](skills/local-inference-pirateface.md): updated from pf 0.3.7 to **pf 0.3.10** (covering v0.3.8, v0.3.9, and v0.3.10, all uploaded Dec 22, 2026): `pf seed --budget` now announces every model to the account's seeding tracker (#479); new `pf seed --budget SIZE --build` and `--budget 0 --build` (#517, #527), `pf work --seed --budget SIZE` (#510), `pf work --status` / `--log-json` (#492, #518); seeding no longer pauses torrents beyond the first 5 (#515); breaking short flags (`--b`/`--bu`, `--s`); updated `spill` latest version (v0.9.3); updated upstream issue status (#467 closed Dec 22 with `packs[]` and `/api/torrents/v11-map`; new open issues/PRs #534/#535, #514, #461, #477; older issues rate-limited and marked UNVERIFIED).
- [skills/README.md](skills/README.md): updated sync header and Pirate Face Part summary for pf 0.3.10 and the Dec 22 engine checks.

## 2026-12-21 · skills/: engines-and-settings release refresh (oMLX v0.8.8, llama.cpp b13584, mlx-vlm v0.8.6, NeuralSplice v1.1.0, Splash 1.9.1) and Pirate Face pf 0.3.7

- [skills/local-inference-engines-and-settings.md](skills/local-inference-engines-and-settings.md) and the engines-and-settings Part in [skills/local-inference-setup.md](skills/local-inference-setup.md):
  - Refreshed engine release checks (2026-12-21): oMLX **v0.8.8** (stable, tag commit `9e7ef0703f90`: new `integrations.omp_model` key, INT8 Activation Prefill `a8_prefill_enabled` extended to `muse_glimmer` on M5+, LoRA profile sharing without reload, BF16-preserving pre-quantized DFlash2 drafters, literal special-token output fix, stricter `omlx stop` and free-space checks; no new security advisories), mlx-vlm **v0.8.6** (Mistral 5 Nano/Flash + MTP, Muse Glimmer 1.5 images/video/DFlash-2, `qat` quantization; `mlx_vlm/server/cli.py` unchanged and default host still `0.0.0.0`), llama.cpp **b13584** (b13576 added `--kv-offload-dir DIR` / `LLAMA_ARG_KV_OFFLOAD_DIR`, default off, sparse-attention layers only, Linux/macOS only), and Splash **1.9.1**.
  - Added field lesson (2026-12-21): **NeuralSplice v1.1.0** inference compositor & **oMLX v0.8.8** (pinned tag `3cf35b75`, loopback defaults `127.0.0.1:18092` / `:18090`, verified Apple Silicon compatibility matrix, and benchmark scope discipline).
  - Added field lesson (2026-12-21): **Splash 1.9.1** (tag `4250b866`, new `--expert-file-cache off|on` flag, `--kv-format q4_gs32_zpf16` for Muse Glimmer, top-level `lm_head` MLX checkpoints, Meta INT4 draft support, and 128 GB KV A/B tuning note).
- [skills/local-inference-pirateface.md](skills/local-inference-pirateface.md): updated from pf 0.3.6 to **pf 0.3.7** (tag `v0.3.7`, commit `dbe2bb8a`, PyPI 2026-12-21 9:23 AM CST). Adds HF shared blob store symlink support in `pf seed` (#450, closing #449), `--stats-dir PATH` for live Smart Seeding JSON snapshots (#496), `pf work --drain` and `--allowance` (#494, #489), resume checkpoint/block verification (#498, #448), and `WorkUnreachable` on span fetch exhaustion (#481). Updated open/closed upstream issue status (#449 and #485 closed Dec 21; #433 and #497 open; #419 and #426 still open, so Smart Seeding stays "wait") and confirmed `seed/command.py:289` still writes seed `.torrent` files with the default umask.
- [skills/README.md](skills/README.md): updated sync header and Pirate Face Part summary for pf 0.3.7 and oMLX 0.8.8.

## 2026-12-21 · weekly refresh

Weekly refresh per [METHOD.md](METHOD.md). Sources fetched this run: GitHub API (stars, last push, archived flag, license, latest release, newest tag) for every GitHub repo in the lists and pool; Hugging Face API (`author=` filter, case-sensitive, newest 20, plus model counts) for every HF org/author in the lists and pool; X user lookup for all 56 listed X handles/accounts plus 9 newly seen accounts; X recent posts since 2026-12-14 for watch-list accounts (@jundotkim, @Prince_Canuma, @Darkolorin, @ddalcu, @rapidmlx, @elder_plinius, @benthecarman, @CerebralCoding_, @zach0028_, @ivanfioravanti, @anemll, @OrcaRouter, @pratikg, @vanchYe, @cguldogan, @_aug11_, @awnihannun) and three X searches (Apple Silicon/MLX engines and releases, uncensored/abliteration, quantization/MTP/DFlash). VERIFIED = existence, activity and bio/description re-fetched this run. Vendor and author speed/quality numbers stay vendor-run and were not re-measured.

| List | File in latest/ | Entries | VERIFIED | UNVERIFIED | ARCHIVED | NOT FOUND |
|---|---|---|---|---|---|---|
| Category 1: inference engines, kernels, servers | [latest/inference-engines.md](latest/inference-engines.md) | 50 | 42 | 8 | 0 | 0 |
| Category 2: uncensored / abliteration | [latest/uncensored-abliteration.md](latest/uncensored-abliteration.md) | 50 | 40 | 9 | 1 | 0 |
| Category 3: model makers, quantizers, MLX community | [latest/model-engineering-quantizers.md](latest/model-engineering-quantizers.md) | 50 | 48 | 2 | 0 | 0 |
| All rows, machine-readable | [latest/ecosystem.csv](latest/ecosystem.csv) | 150 | 130 | 19 | 1 | 0 |
| Watch list | [latest/watch-list.md](latest/watch-list.md) | 34 X handles (+4), 19 GitHub repos (+6), 29 HF orgs (+6) | n/a | n/a | n/a | n/a |

**Category 1: inference engines, kernels, servers**
- New in: Sushi (beamivalice) (#33, VERIFIED), NeuralSplice (JoshuaSWarren) (#38, UNVERIFIED), Genie (GPUStack) (#39, VERIFIED).
- Dropped out of top 50 (stay in pool): @haider1 (was #46, UNVERIFIED), @HessianFree (was #47, UNVERIFIED), @u1tra_instinct (was #49, UNVERIFIED).
- Biggest rank changes (old -> new; shifts come from new inserts above them and from dropped rows below them): @twid (DaywardAI / SparkESP32) 37 -> 40, @MichaelGannotti 38 -> 41, exo 39 -> 42, Rapid-MLX server 40 -> 43, @hnshah 41 -> 44, @gerdelgado 42 -> 45.
- Other: OXIL reached v0.2.1 (2026-12-20); Splash 1.9.1, oMLX v0.8.7, Rapid-MLX v1.2.3, TensorFold v1.4.7, MLX v0.33.0 recorded in row evidence. @iustintudor_'s PrismMLX (GitHub tudor-22/PrismMLX) and ANEMLL Forge were added to the pool only.

**Category 2: uncensored / abliteration**
- New in: spellbreak (HF org) (#12, VERIFIED), vanch007 (HF) (#43, VERIFIED), pastashrimps (HF) (#44, VERIFIED).
- Dropped out of top 50 (stay in pool): eralbania2024 (was #44, UNVERIFIED), ArliAI (was #46, UNVERIFIED), Magnum (was #48, UNVERIFIED).
- Biggest rank changes (old -> new; shifts come from new inserts above them and from dropped rows below them): bydlosoft 42 -> 45, peterclift 43 -> 46, OS-Software 45 -> 47, Jakevin 12 -> 13, hletrd 13 -> 14, dealignai 14 -> 15.
- Other: Heretic (p-e-w/heretic) is still ARCHIVED on GitHub. Dropped rows were UNVERIFIED entries near the bottom (eralbania2024's only HF repo is unrelated; ArliAI's newest upload is 2026-04-30; Magnum has no link).

**Category 3: model makers, quantizers, MLX community**
- New in: LookAtMyQuant (ShinMegamiBoson) (#14, VERIFIED), Meta Muse (meta-models) (#15, VERIFIED), beamster (Sushi STQ quants) (#30, VERIFIED).
- Dropped out of top 50 (stay in pool): @0xAIGOAT / LookAtMyQuant (was #18, UNVERIFIED), Recursive / Flint (was #37, UNVERIFIED), thelogicalgate (WSQ quants, Swift-Qwen4) (was #49, UNVERIFIED).
- Biggest rank changes (old -> new; shifts come from new inserts above them and from dropped rows below them): pipenetwork 14 -> 16, harness-hub 15 -> 17, ISTA-DASLab 16 -> 18, @WescheNex1q 17 -> 19, ddalcu 29 -> 31, Jundot (oQ / oQh quants) 30 -> 32.
- Other: LookAtMyQuant, recorded as NOT FOUND on 2026-12-10, was found this run as GitHub ShinMegamiBoson/lookatmyquant (MIT, 1.5k stars). The old @0xAIGOAT / LookAtMyQuant row (UNVERIFIED, no confirmed link to the project) left the top 50 and stays in the pool.

**Other notable changes**
- **Watch list:** 4 new X handles (@GPUStack_ai, @JoshuaSWarren, @shinboson, @pastashrimps), 6 GitHub repos, 6 HF orgs added. X @beamivalice NOT FOUND (Sushi lives at GitHub beamivalice/sushi). Splax (Splash fork announced by @rio_u0w0u): no code repo found, pool only as NOT FOUND.
- **Pool:** 179 -> 193 candidates (14 new, first_seen 2026-12-21: 9 ranked new entries + PrismMLX, warpgrid, ANEMLL Forge, joshuaswarren HF, Splax); pool only grows. All existing rows kept; last_seen set to 2026-12-21 for every re-checked row.
- Safety flags: Sushi license field is NOASSERTION; spellbreak NemoChonk build is safetensors with license "other" (mistral-5-ecosystem-open-weight-license). Uncensored picks remain opt-in.

## 2026-12-20 · skills/: engines-and-settings release refresh and Splash 1.9.0 field lesson

- [skills/local-inference-engines-and-settings.md](skills/local-inference-engines-and-settings.md) and the engines-and-settings Part in [skills/local-inference-setup.md](skills/local-inference-setup.md):
  - Refreshed engine release checks (2026-12-20): llama.cpp **b13559** (`common/arg.cpp`, `common/arg.h`, `common/common.h`, `include/llama.h` and `tools/server/README.md` byte-identical to b13526; no flag or documented default changed), Ollama **v0.40.25** (Homebrew formula `ollama` and cask `ollama-app` now 0.40.25), and LM Studio **0.4.32** (build 3, 2026-12-19: model-provided GGUF sampling defaults, MLX `generation_config.json` sampling defaults on Mac, auto flash attention/load mode for llama.cpp, per-model oMLX RAM prompt-cache limits and RAM-only caching on Mac, LM Link fixes).
  - Added 2026-12-20 field lesson on **Splash 1.9.0** (`incoai/tap/splash`, M3+ / macOS 26.4+): native safetensors + DFlash2 auto-pairing for Meta's Muse Glimmer 1.5 30B (images, inline video up to 64 MiB, 1M context), verified CLI defaults (`--kv-format int8`, `--max-concurrent-requests 4` up to 64, `--persistent-cache` off by default), and 128 GB Mac tuning note to A/B `--kv-format bf16` vs default `int8`.
- Other skills and helper scripts were compared and have no content changes. No ranked list changed.

## 2026-12-19 · skills/: engines-and-settings release refresh and Muse Glimmer 1.5 field lesson

- [skills/local-inference-engines-and-settings.md](skills/local-inference-engines-and-settings.md) and the engines-and-settings Part in [skills/local-inference-setup.md](skills/local-inference-setup.md):
  - Refreshed engine release checks (2026-12-19): oMLX **v0.8.7** (hotfix superseding v0.8.6; new `tls` section, `skip_vision_encoder`, and 2026-12-18 security advisories GHSA-fg8r-qhxx-w47c, GHSA-9gf4-gpm8-3532, GHSA-xw6q-hg94-xgmf, GHSA-xgxq-jm3c-49h9, GHSA-j869-9622-w8wg), MLX **v0.33.0** (macOS 15+ / Python 3.11+ wheels only; pin `mlx<0.33` on macOS 14), mlx-vlm **v0.8.5**, llama.cpp **b13526** (new disk prompt cache and MoE/KV flags), Ollama **v0.40.25** (MLX conversation disk cache env vars since v0.40.22), mlx-serve **v26.12.6** (`ds4` engine retired, `--strict-model-ids`, `stream_experts`, `--glp`, NemoChonk OOM fix), vllm-metal **v0.35.0** (drops vLLM 0.34.0 compatibility), and MTPLX **v3.1.0** (`--no-chat-model`, `--repair-file`, strict vision preflight).
  - Added 2026-12-19 field lesson on Meta's Muse Glimmer 1.5 30B (`muse_glimmer`) on MLX: native `mlx-vlm==0.8.5` support and caveats (`DEFAULT_SERVER_HOST=0.0.0.0`, ignored `use_ij_pos_encoding`), hybrid SWA KV cache math (13 KiB/token bf16; 1.70 GiB at 128K, 13.08 GiB at 1M), card sampling/reasoning defaults, and verifying "Uncensored" claims against the model card.
- Other skills and helper scripts were compared and have no content changes. No ranked list changed.

## 2026-12-18 · skills/: Pirate Face pf 0.3.6

- [skills/local-inference-pirateface.md](skills/local-inference-pirateface.md): updated from pf 0.3.3 to pf 0.3.6 (tag v0.3.6, commit d4980a47, PyPI Dec 18, 9:32 AM CT). Adds 0.3.4 `pf seed --dual-seed` (v1.1 twins hardlinked alongside v1.0 torrents, #422), 0.3.5 dual-seed batching (`--limit`, `--max-ram-gb`, #430), and 0.3.6 `pf status`, the stale-torrent warning on `pf download` and `pf seed` (#452), per-file swarm first for v2 files (#428), credential skip patterns `.ppk .p12 .pfx .kdbx` (#443), NAT-PMP disabled (#468), and `--no-upload` / `PF_NO_UPLOAD=1` capping swarm uploads at 1 byte/s, not zero. Smart Seeding: #400 and #405 fixed in 0.3.5, #438 and #471 fixed in 0.3.6, but #419 and #426 are still open, so it stays "wait"; open issues #449, #467 and #431 noted. Step 0 now re-checks anything newer than 0.3.6, the pinned install is `pirateface==0.3.6`, the Step 7 umask note cites seed/command.py:289 at v0.3.6, and the UNVERIFIED list notes that no Mac run of 0.3.4-0.3.6 exists yet. Existing redactions kept.
- [skills/local-inference-pirateface/scripts/lock_seed_torrents.sh](skills/local-inference-pirateface/scripts/lock_seed_torrents.sh): comment notes that pf 0.3.1 to 0.3.6 (seed/command.py:289 at v0.3.6) still writes seed .torrent files with the default umask. Script logic unchanged.
- [skills/README.md](skills/README.md): Pirate Face version notes updated to pf 0.3.6.
- Other skills and helper scripts have no content changes. No ranked list changed.

## 2026-12-18 · skills/: engines-and-settings field lesson (Mistral 5 Nano / NemoChonk)

- [skills/local-inference-engines-and-settings.md](skills/local-inference-engines-and-settings.md) and the engines-and-settings Part in [skills/local-inference-setup.md](skills/local-inference-setup.md): new field lesson on the Mistral 5 Nano (NemoChonk) day-one MLX format split across engines — flat `nemochonk` community checkpoints (`sh0wie/NemoChonk-Nano-95B-A7B-Preview-Q6-MXFP4-MTP-MLX`) vs oMLX v0.8.6 (`3fa9e6ef`) registering only VLM-wrapped `mistral_large5`, checking whether open `mlx-lm` PR #2203 (`dsif2012/mlx-lm` @ `80cb13a8`) strips `mtp.*` weights and handles `tekken.json` without `tokenizer_config.json`, NemoChonk hybrid DSA/GDP KV cache math (8 KiB/token bf16 = 1.00 GiB at 128K, leave KV quant off on 128 GB Macs), and trunk-only quantization for native-MXFP4 MoEs.
- Other skills and helper scripts were compared and have no content changes. No ranked list changed.
## 2026-12-17 · skills/: engines-and-settings mlx-lm layout and per-folder model_type check

- [skills/local-inference-engines-and-settings.md](skills/local-inference-engines-and-settings.md) and the engines-and-settings Part in [skills/local-inference-setup.md](skills/local-inference-setup.md): updated the 2026-12-12 dev-commit/fork field lesson with the new `mlx-lm` package layout (PR #2082, verified at main `bd0c171`: architectures under `mlx_lm/models/<pkg>/`, lookup moved to `mlx_lm/models/__init__.py` `model_package(config)`, old `mlx_lm/models/<name>.py` raw URLs 404) and a rule to verify each MLX folder's own `config.json` `model_type` rather than assuming a sibling folder's tag (citing `joshuaswarren/SelfForge-35B` @ `64f1593d`).
- Other skills and helper scripts were compared and have no content changes. No ranked list changed.

## 2026-12-16 · skills/: engines-and-settings field lesson (Anemll Forge)

- [skills/local-inference-engines-and-settings.md](skills/local-inference-engines-and-settings.md) and the engines-and-settings Part in [skills/local-inference-setup.md](skills/local-inference-setup.md): new field lesson on app-bundled engines with built-in downloaders (Anemll Forge, Qwen4-35B-A3B): pin by branch commit (01eb6cf) rather than a tag, pre-stage the pinned HF revision instead of the app's unpinned `main` downloader, read the per-chip HardwareProfile in source, embedded OpenAI server facts from source (port 8081, 127.0.0.1 unless Allow LAN, no auth, sampling UNVERIFIED), peak vs sustained decode, and a quality A/B of the IQ2_S build against an 8-bit oMLX build.
- Other skills and helper scripts were compared and have no content changes. No ranked list changed.

## 2026-12-15 · skills/: Pirate Face pf 0.3.3

- [skills/local-inference-pirateface.md](skills/local-inference-pirateface.md) updated for Pirate Face `pf` 0.3.3 (was 0.3.1): new pins (`uv tool install pirateface==0.3.3`, tag v0.3.3), the 0.3.2 torrent naming (`<org>--<repo>@<commit_12>`) and 0.3.3 change rows, `--accept-terms TERMS_ID` for terms-gated listings on `pf download` and `pf seed` (setup step 6, recommendation matrix, troubleshooting), `pf seed` never removing a torrent qBittorrent already had (fix for #403) with two troubleshooting rows, the key now sent as a Bearer header on pirateface.co lookups, `pf restore` stripping the private tracker (resolved from source), Step 0 re-checking releases newer than 0.3.3, and the refreshed open/closed issue list. Smart Seeding stays "not yet": #401, #402, #406 and #407 are fixed, but #400, #405 and #419 are open. The 0.3.3 `--accept-terms` flow and the #403 fix are not yet run on a Mac (UNVERIFIED).
- [skills/local-inference-pirateface/scripts/lock_seed_torrents.sh](skills/local-inference-pirateface/scripts/lock_seed_torrents.sh): comment notes that pf 0.3.3 still writes seed .torrent files with the default umask.
- [skills/README.md](skills/README.md): Pirate Face version note updated to pf 0.3.3.
- The repo has no Pirate Face Part inside skills/local-inference-setup.md. Other Parts and helper scripts were compared and have no content changes. No ranked list changed.

## 2026-12-15 · skills/: synced from the live bot

- [skills/local-inference-engines-and-settings.md](skills/local-inference-engines-and-settings.md) and the engines-and-settings Part in [skills/local-inference-setup.md](skills/local-inference-setup.md): new field lesson of 2026-12-15 (adapter-only LoRA releases such as PQ4A, checking MLX architecture support before defaulting to it, the Psionic v0.4.1 darwin-arm64 sidecar and its real server flags, README flags drifting from source, release assets ahead of HF main).
- The other Parts were compared with the live skills and have no content changes. No ranked list changed.

## 2026-12-14 · skills/: synced from the live bot

- [skills/local-inference-pirateface.md](skills/local-inference-pirateface.md) rebuilt for Pirate Face `pf` 0.3.1 (was 0.2.44): qBittorrent required to seed existing files since 0.3.0, Smart Seeding and the Seed Fleet page, intake questions, recommendation matrix, fully automated setup flow, settings page and privacy presets, troubleshooting. Owner-specific details replaced with generic wording.
- Added [skills/local-inference-pirateface/scripts/](skills/local-inference-pirateface/scripts/): the six helper scripts that Part refers to.
- [skills/local-inference-engines-and-settings.md](skills/local-inference-engines-and-settings.md) and the engines-and-settings Part in [skills/local-inference-setup.md](skills/local-inference-setup.md): oMLX 0.8.6rc2+ DFlash and oQ naming; MTPLX updated from v2.13.3 to v3.0.0 (config keys, defaults, traps); field lessons of 2026-12-12 (new architecture support in dev commits or forks) and 2026-12-13 (partial-edit community packs, SSD-streaming engines).
- [skills/README.md](skills/README.md): Pirate Face entries added.
- The other Parts were compared with the live skills and have no content changes (only formatting and combined-Part cross-reference wording differ). The hash-pinned scripts `verify_download.py` and `omlx_budget.py` are unchanged. No ranked list changed.

## 2026-12-14 · weekly refresh

Weekly refresh per [METHOD.md](METHOD.md). Sources fetched this run: GitHub API (stars, last push, archived flag, license) and `releases/latest` redirect for every GitHub repo in the lists; Hugging Face API (`author=` filter, case-sensitive, newest 8) for every HF org/author; X user lookup for all 47 watch-list handles plus 11 new ones; X recent-week searches (Apple Silicon/MLX releases, uncensored/abliteration, quantization/MTP/DFlash) and recent posts of @jundotkim, @Darkolorin, @Prince_Canuma, @ddalcu, @rapidmlx, @elder_plinius. VERIFIED = existence, activity and bio/description re-fetched this run; rows with no fetchable link this run were downgraded to UNVERIFIED ("not re-checked this run"). Vendor and author speed/quality numbers stay vendor-run and were not re-measured.

| List | File in latest/ | Entries | VERIFIED | UNVERIFIED | ARCHIVED | NOT FOUND |
|---|---|---|---|---|---|---|
| Category 1: inference engines, kernels, servers | [latest/inference-engines.md](latest/inference-engines.md) | 50 | 40 | 10 | 0 | 0 |
| Category 2: uncensored / abliteration | [latest/uncensored-abliteration.md](latest/uncensored-abliteration.md) | 50 | 37 | 12 | 1 | 0 |
| Category 3: model makers, quantizers, MLX community | [latest/model-engineering-quantizers.md](latest/model-engineering-quantizers.md) | 50 | 45 | 5 | 0 | 0 |
| All rows, machine-readable | [latest/ecosystem.csv](latest/ecosystem.csv) | 150 | 122 | 27 | 1 | 0 |
| Watch list | [latest/watch-list.md](latest/watch-list.md) | 34 X handles (+8), 19 GitHub repos (+5), 29 HF orgs (+5) | n/a | n/a | n/a | n/a |

**Category 1: inference engines, kernels, servers**
- New in: oxil (@zach0028_) (#33, VERIFIED), Qwegn (@bangkokru) (#34, VERIFIED), nanoattention (@rachpradhan) (#35, VERIFIED), MonoKernel (deeflect) (#36, VERIFIED), WSQ plugin for MLX-Serve (@thelogicalgate) (#43, UNVERIFIED).
- Dropped out of top 50 (stay in pool): @natolambert (was #50, UNVERIFIED), @turboderp_ (was #49, UNVERIFIED), @_philschmid (was #48, UNVERIFIED), @VikParuchuri (was #47, UNVERIFIED), @mervenoyann (was #45, UNVERIFIED).
- Biggest rank changes (old -> new; most are +1..+5 shifts from new inserts above them): @TeksEdge 39 -> 44, @bleysg 40 -> 45, @haider1 41 -> 46, @HessianFree 42 -> 47, @SteveSTechMan 43 -> 48, @u1tra_instinct 44 -> 49.

**Category 2: uncensored / abliteration**
- New in: Malibu (@malibuonbase / @_aug11_) (#40, UNVERIFIED), mlx-community Heretic builds (Qwen4-35B-A3B-Heretic-V2) (#41, VERIFIED).
- Dropped out of top 50 (stay in pool): cognitivecomputations / Dolphin (was #23, NOT FOUND), @fabien_elharrar (was #48, UNVERIFIED).
- Biggest rank changes (old -> new; most are +1..+5 shifts from new inserts above them): Vinay-Umrethe/heretic 49 -> 9, Heretic (p-e-w) 9 -> 23, FailSpy/abliterator 10 -> 20, bydlosoft 40 -> 42, peterclift 41 -> 43, eralbania2024 42 -> 44.

**Category 3: model makers, quantizers, MLX community**
- New in: ACE-Music V1 Flash (ACE-Music) (#27, VERIFIED), cguldogan (MLX converter, ACE-Music / Transcribe) (#28, VERIFIED), Jundot (oQ / oQh quants) (#30, VERIFIED), rapid-mlx (HF org) (#31, VERIFIED), ukisai (Swift-Qwen4 builds) (#32, VERIFIED), inferencerlabs (MLX Q-series) (#33, VERIFIED), thelogicalgate (WSQ quants, Swift-Qwen4) (#49, UNVERIFIED).
- Dropped out of top 50 (stay in pool): DiffuCoder (was #48, UNVERIFIED), SongGeneration (was #47, UNVERIFIED), ACE-Step (was #46, UNVERIFIED), LongCat (Meituan) (was #45, UNVERIFIED), Olmo (Ai2) (was #39, UNVERIFIED), Phi (Microsoft) (was #38, UNVERIFIED), Maple (was #34, UNVERIFIED).
- Biggest rank changes (old -> new; most are +1..+5 shifts from new inserts above them): nemotron-mlx (rachittshah) 28 -> 42, ale-che 29 -> 34, lmstudio-community 30 -> 35, ggml-org 31 -> 36, Recursive / Flint 32 -> 37, Bonsai ternary (Prism ML) 33 -> 38.

**Other notable changes**
- Heretic (p-e-w/heretic) is now ARCHIVED on GitHub (47.1k stars, last push 2026-11-28, final tag v2.1.0): moved down; the live continuation Vinay-Umrethe/heretic (1.1k stars, pushed 2026-12-13) moved up to #9. cognitivecomputations HF org lists 0 models now: NOT FOUND, dropped from the table.
- Stale GitHub projects (last push before 2026-08-16: FailSpy/abliterator, rachittshah/nemotron-mlx) moved down 10 places.
- oMLX 0.8.6rc2 (2026-12-14) introduces the oQh quantization (author claim: up to 78% lower KL than oQe at the same size); newest GitHub tags re-fetched this run (e.g. mlx-serve v26.12.4, uzu 0.7.14, mlx v0.32.5, Ollama v0.40.22, MTPLX v3.0.1) are recorded in each row's evidence.
- Safety flags: thelogicalgate WSQ (closed-source .dylib plugin, pickle-type file in HF repo) kept UNVERIFIED and low; ukisai and mlx-community Heretic V2 repos ship .py files, so trust_remote_code must stay off.
- **Watch list:** 8 new X handles (@zach0028_, @bangkokru, @rachpradhan, @TheDavidTai, @thelogicalgate, @cguldogan, @_aug11_, @vanchYe), 5 GitHub repos, 5 HF orgs added. `Beamsters1`, `johnnyasantos`, `TedCai233` (HF authors named in X posts) returned no models: NOT FOUND, pool only.
- **Pool:** 162 -> 179 candidates (17 new, first_seen 2026-12-14); pool only grows.

## 2026-12-10 · skills/: four UNVERIFIED items checked against source

Research on the box from shallow clones at pinned tags (source reads plus measured runs); full notes are kept outside this repo. Checked versions: LM Studio app 0.4.31 build 1 (closed source; lms CLI f2451dc, lmstudio-js 27b3c19, docs 8c7159b), vllm-metal v0.34.0 (pins vLLM v0.34.0), SGLang v1.0.0, mlx-lm v0.32.2, mlx-vlm v0.8.4, oMLX v0.8.6rc1, exo v1.0.71 (fd707de) and main a60b956.

1. **LM Studio per-model defaults (partly verified).** File: `<home>/.internal/user-concrete-model-default-config/<publisher>/<model>[/<file>.gguf].json`, known only from bug-tracker reports (#1540, #969, #1678, #2061). Schema `{preset, operation:{fields}, load:{fields:[{key,value}]}}` and key names verified from the open SDK and docs. Config layers `apiOverride` > `userModelDefault` > `modelDefault`, last layer wins. Still UNVERIFIED: the app-side merge order and the exact file-name form on 0.4.31; each has a read-only confirm command in the text.
2. **vllm-metal and SGLang precedence (verified).** CLI flag > YAML `--config` > defaults (vLLM `argparse_utils.py:565-592`; SGLang `server_args_config_parser.py:94,120`, also measured). Env vars are separate switches, except the flag wins in `--api-key` > `VLLM_API_KEY` and `--admin-api-key` > `SGLANG_ADMIN_API_KEY`.
3. **MLX KV cache dtype (verified).** With no `--kv-bits`, the cache is unquantized and takes the dtype of the checkpoint's stored weights or scales (`mlx_lm/models/cache.py:355-356`; measured). Quantized KV is CLI-global in mlx-lm (no per-request or per-model field; `RotatingKVCache` raises `NotImplementedError`), server-wide and live-patchable in mlx-vlm, and per model in oMLX (`turboquant_kv_*` in `~/.omlx/model_settings.json`).
4. **exo remote code (verified).** `ModelCard.trust_remote_code` defaults to True and no built-in card overrides it (0 of 138 at v1.0.71, 0 of 176 at main); only custom cards from `POST /models/add` are False. The Kimi-K2 tokenizer execs model-folder Python regardless of the flag. v1.0.71's pinned mlx-lm fork runs a `config.json` `model_file` with no trust gate; main pins upstream mlx-lm, which has the gate.

Files changed: `skills/local-inference-engines-and-settings.md`, `skills/local-inference-setup.md` (its engines-and-settings and multi-mac-cluster Parts), `skills/local-inference-multi-mac-cluster.md`, `skills/local-inference-safety.md` (download safety gate step 3 now names `model_file`; new "Engine-side remote code: exo" note). The hash-pinned scripts `verify_download.py` and `omlx_budget.py` are unchanged. No ranked list changed.

## 2026-12-10 · skills/ added

Added [skills/](skills/): the full reference Parts (safety, setup, run, engines-and-settings, multi-mac-cluster) and two hash-pinned scripts that the Local Inference Optimizer Grok Bot template fetches at runtime. No ranked list changed.

## 2026-12-10 rev 2 · Shag's revised Category 1 (inference engines)

Shag sent a revised Category 1 (inference engines, Apple Silicon kernels and servers, including key people), ranked top 50. It replaces the 21-row Category 1. His ranking order is kept; nothing was re-ranked. Same-day revision, so `snapshots/2026-12-10/inference-engines.md` was updated to match `latest/` (both carry "(rev 2, Shag's revised list)" in the header).

| List | File in latest/ | Entries | VERIFIED | UNVERIFIED | NOT FOUND |
|---|---|---|---|---|---|
| Category 1: inference engines, kernels, servers (rev 2) | [latest/inference-engines.md](latest/inference-engines.md) | 50 | 36 | 14 | 0 |
| Category 2: uncensored / abliteration (unchanged) | [latest/uncensored-abliteration.md](latest/uncensored-abliteration.md) | 50 | 38 | 12 | 0 |
| Category 3: model makers, quantizers, MLX community (unchanged) | [latest/model-engineering-quantizers.md](latest/model-engineering-quantizers.md) | 50 | 39 | 11 | 0 |
| All rows, machine-readable | [latest/ecosystem.csv](latest/ecosystem.csv) | 150 | 113 | 37 | 0 |
| Watch list | [latest/watch-list.md](latest/watch-list.md) | 26 X handles, 14 GitHub repos, 24 HF orgs | n/a | n/a | n/a |

**New in Category 1 (30):** #9 @CerebralCoding_, #10 @rapidmlx (Rapid-MLX), #15 @zachnagengast (Argmax / WhisperKit), #16 @pratikg, #17 @StijnSmits (qwen4-mlx-ring), #18 @iustintudor_, #19 @saurabh_works (metal-megakernel), #20 @awnihannun, #26 macMLX, #27 MLX Studio, #28 @WescheNex1q, #29 @yume_arasaki, #32 TensorFold, #33 @twid, #34 @MichaelGannotti, #36 Rapid-MLX server, #37 @hnshah, #38 @gerdelgado, #39 @TeksEdge, #40 @bleysg, #41 @haider1, #42 @HessianFree, #43 @SteveSTechMan, #44 @u1tra_instinct, #45 @mervenoyann, #46 @alexocheema, #47 @VikParuchuri, #48 @_philschmid, #49 @turboderp_, #50 @natolambert.

**Dropped out of Category 1 (1):** mlx-community (was #9). It stays in [data/pool.csv](data/pool.csv) with in_latest=no and in Category 3 (#1).

**Biggest rank changes (old -> new):** @ivanfioravanti 10 -> 4; ANEMLL 11 -> 5; Draw Things (@liuliu) 12 -> 6; aurora-lily 4 -> 8; @SelfHostedSI 5 -> 7; llama.cpp 13 -> 22; Ollama 14 -> 23; LM Studio 15 -> 24; Kapitsa 18 -> 30; Magnitude 19 -> 31; Splash 6 -> 11; BaseRT 7 -> 12; MTPLX 8 -> 13; exo 21 -> 35.

**Corrections:**
- #3: github.com/Blaizzy/mlx-vlm now 301-redirects to github.com/Neywa-Labs/mlx-vlm; link replaced.
- #2: Shag's link github.com/trymirai is the Mirai Labs org; the engine repo trymirai/uzu was added.
- #8: aurora-lily / @AuroraSilicon is a Vulkan engine for Linux/Windows on Apple hardware, **not macOS**; kept at rank 8, UNVERIFIED.
- #30 Kapitsa: "Community benchmarks" replaced by github.com/nace-ai/kapitsa.
- #32 TensorFold: "Community polls" replaced by github.com/ashhart/TensorFold. It is a Zig engine with Metal/CUDA/HIP kernels, not MLX-based.
- #36 Rapid-MLX server: "Community" replaced by github.com/raullenchai/Rapid-MLX. Same project as #10 @rapidmlx (listed twice, as Shag ranked it).
- #6 Draw Things (@liuliu): UNVERIFIED -> VERIFIED (GitHub liuliu links twitter=liuliu and is top contributor to draw-things-community; liuliu.me mentions Draw Things).
- #14 @N8Programs: UNVERIFIED -> VERIFIED (GitHub N8python/mlx-pretrain).
- #33 @twid: SparkESP32 is a status display for the NVIDIA DGX Spark, not an Apple Silicon inference project; UNVERIFIED.

**UNVERIFIED rows (14):** #8, #33, #34, #37, #39, #40, #41, #42, #44, #45, #47, #48, #49, #50. All exist; the "known for" claim was not confirmed from a live source.

**Watch list:** 15 new VERIFIED X handles added (11 -> 26).

**Pool:** 132 -> 162 candidates (30 new, first_seen 2026-12-10); pool only grows.

## 2026-12-10 · initial snapshot

First dated snapshot of the atlas. Commit history before this: the initial upload of the three verified category tables (see git log).

| List | File in latest/ | Entries | VERIFIED | UNVERIFIED |
|---|---|---|---|---|
| Category 1: inference engines, kernels, servers | [latest/inference-engines.md](latest/inference-engines.md) | 21 | 18 | 3 |
| Category 2: uncensored / abliteration | [latest/uncensored-abliteration.md](latest/uncensored-abliteration.md) | 50 | 38 | 12 |
| Category 3: model makers, quantizers, MLX community | [latest/model-engineering-quantizers.md](latest/model-engineering-quantizers.md) | 50 | 39 | 11 |
| All rows, machine-readable | [latest/ecosystem.csv](latest/ecosystem.csv) | 121 | 95 | 26 |
| Watch list | [latest/watch-list.md](latest/watch-list.md) | 11 X handles, 14 GitHub repos, 24 HF orgs | n/a | n/a |

- Category 1 has 21 entries, not 50: rows 21-50 of Shag's original Category 1 list were search targets, not entries, so they are not counted. It will grow toward 50 as real engines are verified.
- Snapshot folder: [snapshots/2026-12-10/](snapshots/2026-12-10/) (identical copy of latest/).
- Pool: [data/pool.csv](data/pool.csv) starts with 132 candidates = the 121 ranked rows + 11 dropped/wrong links marked NOT FOUND.
- Movers: none (baseline). New in / dropped out / biggest rank changes start with the next weekly run.
