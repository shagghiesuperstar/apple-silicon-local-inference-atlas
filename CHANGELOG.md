# Changelog

Weekly round-up of the three ranked lists. Newest first. Method: [METHOD.md](METHOD.md).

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
