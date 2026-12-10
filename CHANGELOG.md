# Changelog

Weekly round-up of the three ranked lists. Newest first. Method: [METHOD.md](METHOD.md).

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
