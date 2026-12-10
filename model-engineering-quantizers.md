> **Note (2026-12-10):** this top-level copy is kept so old links keep working. The current ranking is always in [latest/model-engineering-quantizers.md](latest/model-engineering-quantizers.md); dated history is in [snapshots/](snapshots/); the growing pool is [data/pool.csv](data/pool.csv).

# Category 3: Model makers, quantizers and the MLX community

Verified Dec 10, 2026. Counts: 39 VERIFIED, 11 UNVERIFIED.

## How to use
- New model or engine shows up: (1) read the author's own post/repo and model card, (2) check the HF API (`https://huggingface.co/api/models?author=<org>&sort=downloads&direction=-1&limit=10`; the author filter is **case-sensitive**), (3) check the GitHub repo (stars, last push, archived flag, license, newest tag), (4) only then recommend it.
- Trust order: the model author's own repo > mlx-community > well-known quantizers (lmstudio-community, unsloth, ddalcu, Jundot) > random uploaders.
- Uncensored/abliterated picks are offered only when the user has opted in. Always ask first.
- Vendor benchmark numbers (Mirai, Inco, MTPLX, Magnitude pages) are the vendor's own runs. Re-measure on the user's Mac before quoting them.
- Status words: VERIFIED = the entry exists and its main claim was confirmed on a live source on Dec 10, 2026. UNVERIFIED = it exists but the claim could not be confirmed. NOT FOUND = the handle/org/repo does not exist (those are listed under "dropped", not in the tables). Sub-claims that failed are written in the evidence column.

| # | Name | Links | What it is for | Status | Evidence |
|---|---|---|---|---|---|
| 1 | mlx-community | [hf:mlx-community](https://huggingface.co/mlx-community) | Main MLX conversion org | VERIFIED | See Cat 1 #9. oQ4e-mtp, NVFP4 and mxfp4 builds confirmed |
| 2 | Unsloth | [gh:unslothai/unsloth](https://github.com/unslothai/unsloth) [hf:unsloth](https://huggingface.co/unsloth) | Fine-tuning UI/library; huge GGUF publisher | VERIFIED | Apache-2.0, 83.1k stars, v0.1.932-beta. HF 1000+ repos but only 9 MLX-tagged; top Qwen4-35B-A3B-GGUF 22.1M dl. 'Low-KLD MLX quants' is UNVERIFIED: mostly GGUF |
| 3 | Qwen (Alibaba) | [hf:Qwen](https://huggingface.co/Qwen) | Base models | VERIFIED | 471 repos, 31 MLX-tagged. Qwen/Qwen4-35B-A3B and Qwen/Qwen3.8-27B both resolve (HTTP 200) |
| 4 | DeepSeek | [hf:deepseek-ai](https://huggingface.co/deepseek-ai) | Base models | VERIFIED | 106 repos, 0 official MLX. DeepSeek-V4.1-Flash (2026-09-10) and V4.1-Flash-1017 exist. MLX via mlx-community oQ4e-mtp, ddalcu, apetersson |
| 5 | Zhipu / GLM | [hf:zai-org](https://huggingface.co/zai-org) | GLM base models | VERIFIED | CORRECTION: HF org THUDM exists but has 0 models; use zai-org (154 repos): GLM-5.3-Flash 5.25M dl, GLM-5.2, GLM-OCR. MLX only via community (Jundot GLM-5.3-Flash-oQ4e-mtp 42k dl) |
| 6 | NetProjects | [netprojects.com/ai](https://netprojects.com/ai) [hf:netprojects](https://huggingface.co/netprojects) | MLX ports of other labs' models + LayerFit method | VERIFIED | Site: LayerFit is its own method for small MLX builds; 55 models / 236 builds (site-stated, 24 Nov 2026). HF org is lowercase netprojects ('NetProjects' returns 0): LayerFit Inkling-2-Mini MLX at 2.5/3/4-bit, ~1.6-1.8k dl each |
| 7 | Thinking Machines / Inkling | [hf:thinkingmachines](https://huggingface.co/thinkingmachines) | Inkling MoE models | VERIFIED | 10 repos: Inkling-2-Mini 417k dl, Inkling-2-Small 223k, Inkling 164k. MLX via ddalcu, pipenetwork, mlx-community (oQ4e-mtp), netprojects |
| 8 | Xiaomi MiMo | [hf:XiaomiMiMo](https://huggingface.co/XiaomiMiMo) | MiMo models | VERIFIED | 30 repos. CORRECTION: 'MiMo-V2.6-Flash' does not resolve; real ids are MiMo-V2.6-Flash-RL (47k dl) and -MOPD (46k). MLX: mlx-community/MiMo-V2.6-Flash-RL-mxfp4-q8, TensorFold 4bit-MTP |
| 9 | NVIDIA Nemotron | [hf:nvidia](https://huggingface.co/nvidia) | Nemotron models | VERIFIED | NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4 720k dl (Aug 2026). MLX of Nemotron-3-Nano via lmstudio-community |
| 10 | LiquidAI LFM | [hf:LiquidAI](https://huggingface.co/LiquidAI) | Small/edge LFM models | VERIFIED | 245 repos, 89 MLX-tagged. LFM2.5 audio GGUFs lead downloads |
| 11 | Google Gemma 4 | [hf:google](https://huggingface.co/google) | Gemma | VERIFIED | google/gemma-4-31B-it 5.2M dl, gemma-4-E4B-it 3.7M. 0 official MLX repos |
| 12 | Mistral | [hf:mistralai](https://huggingface.co/mistralai) | Mistral models | VERIFIED | 84 repos, 0 MLX. Mistral-Medium-3.5-128B (2026-03-31) exists. 'Small' not checked |
| 13 | N8Programs | [hf:N8Programs](https://huggingface.co/N8Programs) | see Cat 1 #16 | UNVERIFIED | See Cat 1 #16 |
| 14 | pipenetwork | [hf:pipenetwork](https://huggingface.co/pipenetwork) | MLX builds incl. GLM-5.3 REAP | VERIFIED | 146 repos, 142 MLX. GLM-5.3-Flash-REAP25/37/50-MLX-mixed-4_8bit exist (tiny dl: 74-219). Inkling-2-Mini-MLX-bf16 3.7k, Kimi-K3-REAP80-MLX-mxfp4-q8 |
| 15 | harness-hub | [hf:harness-hub](https://huggingface.co/harness-hub) | Harness-adapted model merges (pi/hermes/opencode) | VERIFIED | 57 repos, 0 MLX-tagged. Top: Inkling-2-Mini-pi-adapted-GGUF 67k dl. MLX versions are published by netprojects (per netprojects.com) |
| 16 | ISTA-DASLab | [hf:ISTA-DASLab](https://huggingface.co/ISTA-DASLab) | GSQ-RCO quantization research | VERIFIED | 146 repos, 0 MLX. Top: Qwen3.8-Flash-Next-GSQ-RCO-GGUF 8.16M dl. GGUF, not MLX |
| 17 | @WescheNex1q | [x:@WescheNex1q](https://x.com/WescheNex1q) | claimed: Qwen4 MLX/GGUF recipes on small Macs | UNVERIFIED | Account exists (3.2k followers): 'benchmarking frontier LLMs on 2x DGX Spark + Mac'. Claim unconfirmed (posts not read) |
| 18 | @0xAIGOAT / LookAtMyQuant | [x:@0xAIGOAT](https://x.com/0xAIGOAT) | claimed: extreme Qwen4 compression | UNVERIFIED | Account exists ('AI_GOAT', vibe coder, 2.5k followers). 'LookAtMyQuant' not found anywhere checked |
| 19 | Moonshot / Kimi | [hf:moonshotai](https://huggingface.co/moonshotai) | Kimi models | VERIFIED | 20 repos: Kimi-K3 473k dl, Kimi-K2.7-Code 311k. MLX: pipenetwork Kimi-K3-REAP80-MLX-mxfp4-q8 |
| 20 | Cohere | [hf:CohereLabs](https://huggingface.co/CohereLabs) | Command / transcribe models | VERIFIED | CORRECTION: current org is CohereLabs (59 repos); CohereForAI exists but has 0 models. 0 MLX |
| 21 | Meta Llama | [hf:meta-llama](https://huggingface.co/meta-llama) | Llama models | VERIFIED | 70 repos: Llama-3.1-8B-Instruct 3.5M dl. Gated; 0 official MLX |
| 22 | OpenAI gpt-oss | [hf:openai](https://huggingface.co/openai) | gpt-oss open weights | VERIFIED | gpt-oss-20b 5.6M dl, gpt-oss-120b exist. MLX: mlx-community/gpt-oss-20b-MXFP4-Q8 164k dl |
| 23 | Tencent | [hf:tencent](https://huggingface.co/tencent) | Hy / Youtu models | VERIFIED | 275 repos, 3 MLX. Youtu-LLM-2B exists; top Hy-MT2-7B-GGUF 1.34M dl |
| 24 | SenseNova | [hf:sensenova](https://huggingface.co/sensenova) | SenseNova-Loop models | VERIFIED | HF org is lowercase sensenova: SenseNova-Loop-9B-GGUF 209k dl. 'SenseNova' capitalized lists 0 |
| 25 | inclusionAI | [hf:inclusionAI](https://huggingface.co/inclusionAI) | Ling / Ming models | VERIFIED | 263 repos, 0 MLX. Ling-3.0-tiny exists |
| 26 | Prince Canuma | [hf:prince-canuma](https://huggingface.co/prince-canuma) | MLX conversions | VERIFIED | HF org prince-canuma: 59 repos (Cat 1 #3 for GitHub/X) |
| 27 | ddalcu | [hf:ddalcu](https://huggingface.co/ddalcu) [gh:ddalcu/mlx-serve](https://github.com/ddalcu/mlx-serve) | MLX-Serve builds (iQ MLX bpw), pairs with mlx-serve | VERIFIED | 54 repos, 53 MLX. Qwen4-35B-A3B-MLX-Serve-8bit 10.5k dl, Inkling-2-Mini-MLX-8bit 10k dl |
| 28 | nemotron-mlx (rachittshah) | [gh:rachittshah/nemotron-mlx](https://github.com/rachittshah/nemotron-mlx) | Nemotron on MLX experiment | VERIFIED | 2 stars, no description or license, last push 2026-03-19. Low signal |
| 29 | ale-che | [hf:ale-che](https://huggingface.co/ale-che) | MLX conversion (Ergo) | VERIFIED | 1 repo: Ergo-mlx-mxfp4, 1.5k dl (2026-12-03). 'Large MoE' not checked |
| 30 | lmstudio-community | [hf:lmstudio-community](https://huggingface.co/lmstudio-community) | LM Studio's MLX/GGUF mirrors | VERIFIED | 773 repos, 333 MLX. Qwen3.8-27B-MLX-4bit 2.1M dl |
| 31 | ggml-org | [gh:ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp) [hf:ggml-org](https://huggingface.co/ggml-org) | llama.cpp / GGML org | VERIFIED | Hosts llama.cpp; HF has e.g. Flint-v1.1-GGUF 173k dl |
| 32 | Recursive / Flint | [hf:ggml-org/Flint-v1.1-GGUF](https://huggingface.co/ggml-org/Flint-v1.1-GGUF) | Flint model family | UNVERIFIED | Flint models exist (ggml-org Flint-v1.1-GGUF 173k dl, unsloth flint-GGUF 111k, runmyai Flint-40B-TokenWing). The 'Recursive' attribution is unconfirmed |
| 33 | Bonsai ternary (Prism ML) | [hf:prism-ml](https://huggingface.co/prism-ml) | Ternary-weight models | VERIFIED | 44 repos, 15 MLX. Ternary-Bonsai-2-9B-gguf 2.4M dl; Splash supports Bonsai 2/2.5 |
| 34 | Maple | [hf:deepgrove/maple-preview-GGUF](https://huggingface.co/deepgrove/maple-preview-GGUF) | claimed: ternary-style on M5 | UNVERIFIED | Only small 'maple' repos found (deepgrove maple-preview-GGUF 12k dl). Claim unconfirmed |
| 35 | Nanbeige | [hf:Nanbeige](https://huggingface.co/Nanbeige) | Small models | VERIFIED | 23 repos, 0 MLX-tagged. Nanbeige4.3-3B-GGUF 30k dl. 'oQ MLX quants' unconfirmed |
| 36 | KAT-Coder | [hf:Kwaipilot](https://huggingface.co/Kwaipilot) | Coding models | VERIFIED | Kwaipilot: KAT-Coder-V2.5-Dev 186k dl. 0 MLX |
| 37 | MiniCPM | [hf:openbmb](https://huggingface.co/openbmb) | OpenBMB models | VERIFIED | 211 repos: MiniCPM5-2B 1.14M dl, MiniCPM-V-4.7-35B-A3B 828k. 0 MLX |
| 38 | Phi (Microsoft) | [hf:microsoft](https://huggingface.co/microsoft) | Phi models | UNVERIFIED | 566 repos, 0 MLX. Newest Phi seen: Phi-4-reasoning-vision-15B (Jan 2026). 'Phi with MLX ports' unconfirmed |
| 39 | Olmo (Ai2) | [hf:allenai](https://huggingface.co/allenai) | Olmo models | UNVERIFIED | Newest hits are OlmoEarth; OLMo-2 dated 2025. No current Olmo LLM or MLX quant confirmed |
| 40 | Granite (IBM) | [hf:ibm-granite](https://huggingface.co/ibm-granite) | Granite models | VERIFIED | 259 repos, 13 MLX. Top granite-embedding-small-english-r2 8.6M dl |
| 41 | ERNIE (Baidu) | [hf:baidu](https://huggingface.co/baidu) | ERNIE models | VERIFIED | ERNIE-4.5-21B-A3B-Thinking 142k dl. 0 MLX |
| 42 | MedGemma | [hf:google](https://huggingface.co/google) | Medical Gemma | VERIFIED | google/medgemma-4b-it 364k dl, medgemma-1.5-4b-it (2026-01) |
| 43 | PaddleOCR | [hf:PaddlePaddle](https://huggingface.co/PaddlePaddle) | OCR models | VERIFIED | PaddlePaddle: 169 repos (PP-OCRv5_server_det 569k dl). 0 MLX |
| 44 | KittenTTS | [hf:KittenML](https://huggingface.co/KittenML) | Tiny TTS | VERIFIED | HF org is KittenML: kitten-tts-nano-0.8-int8 312k dl. 0 MLX |
| 45 | LongCat (Meituan) | [hf:meituan-longcat](https://huggingface.co/meituan-longcat) | claimed: video/avatar | UNVERIFIED | 36 repos: LongCat-Image-Edit(-Turbo) ~20-24k dl, LongCat-Flash-Chat. No video/avatar model seen |
| 46 | ACE-Step | [hf:Comfy-Org/ACE-Step-1.5](https://huggingface.co/Comfy-Org/ACE-Step-1.5) | Music generation | UNVERIFIED | No HF org named ACE-Step (404). Models exist: Comfy-Org/ACE-Step-1.5 1.1M dl, ACE-Music/Ace-Step1.5. MLX claim unconfirmed |
| 47 | SongGeneration | [hf:lglg666/SongGeneration-v2-large](https://huggingface.co/lglg666/SongGeneration-v2-large) | Song generation | UNVERIFIED | Models exist (lglg666, GGUF by smthem 10.5k dl). No MLX build seen |
| 48 | DiffuCoder | [hf:apple/DiffuCoder-7B-cpGRPO](https://huggingface.co/apple/DiffuCoder-7B-cpGRPO) | Diffusion coder (Apple) | UNVERIFIED | apple/DiffuCoder-7B-cpGRPO exists (977 dl). No HF org named DiffuCoder. MLX claim unconfirmed |
| 49 | JetBrains Mellum | [hf:JetBrains](https://huggingface.co/JetBrains) | Mellum coding models | VERIFIED | 46 repos, 3 MLX. Mellum2.1-12B-A2.5B-Thinking 39.7k dl |
| 50 | Community MLX converters | [hf:Jundot](https://huggingface.co/Jundot) [hf:nativ-community](https://huggingface.co/nativ-community) | Pointer: other MLX builders | VERIFIED | Seen publishing MLX: Jundot (oQ4e-mtp), nativ-community (Inkling-2-Mini-nvfp4), TensorFold, apetersson, Solstice-AI |


Dropped / wrong links (NOT FOUND): HF org `THUDM` and `CohereForAI` (exist but list 0 models; use `zai-org` and `CohereLabs`), HF orgs `ACE-Step`, `DiffuCoder`, `SongGeneration`, `mlx-vlm`, `Blaizzy` (404; models live elsewhere), GitHub user `AuroraSilicon` (404), GitHub `Blaizzy/mlx-vlm` and `Blaizzy/mlx-audio` (moved to `Neywa-Labs`), `LookAtMyQuant` (no account or repo found). Category 1 rows 21-50 of the original list were search targets, not entries, and are not counted.
