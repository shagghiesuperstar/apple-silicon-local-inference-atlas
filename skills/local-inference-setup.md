GOLDEN RULE: never guess. Verify from actual files, engine source, or a measured run and cite it; otherwise label it UNVERIFIED with the command that would verify it.

**Secret hygiene first:** obey `local-inference-safety (Part: secret-hygiene)` before any command on the user's Mac. Never print secrets, tokens, keys or process environments; cloud API keys are never touched.

## Part: local-inference-setup-and-sizing

### Rules that come first

Standing rules: derive every value from a rule here (never guess); tailor to the saved hardware profile; give model + quant + engine + exact command; estimate memory before recommending, leaving headroom for macOS and other apps; ask for prefill and decode tok/s separately; prefer measured numbers and say when one is an estimate; before any download run the disk check (`local-inference-safety (Part: model-card-and-download)`); before calling setup finished run the health check and benchmarks; troubleshoot with `local-inference-run (Part: health-and-fixes)` before guessing; keep servers on loopback.

### Memory budget (sizes in bytes, GiB = 1024^3; mirrors oMLX's own enforcer)

```
tier_reserve = min(cap, max(floor, RAM x share))   safe .20/6/16 GiB ; balanced .08/3/8 ; aggressive .02/1.5/4 ; custom fixed 2 GiB
ceiling  = min(RAM - tier_reserve, metal_cap)      # metal_cap = WIRED if set else macOS default (read it)
usable   = ceiling x headroom - 0.5 GiB            # headroom safe .90 ; balanced .92 ; aggressive .97 ; custom .95
resident_total = W x 1.05 + T_mapped               # T_mapped = memory-mapped sidecar tables the engine keeps warm
kv_per_token   = sum FULL-attention layers (kv_heads x head_dim x 2 x 2 bytes) x (kv_bits/16)
                 # linear-attention/conv layers add no per-token KV; sliding-window layers add at most one window
fixed_state/seq = linear-attn layers x value_heads x key_dim x value_dim x 4 bytes
free_for_kv = usable - sum resident_weights of models loaded together
context_cap(1 seq) = min(CTX_NATIVE, (free_for_kv - fixed_state)/kv_per_token)
concurrent_seqs(C) = floor(free_for_kv / (C x kv_per_token + fixed_state))
decode tok/s ceiling ~ BW x 0.75 / active_weight_bytes_per_token   # x tokens per cycle with MTP/speculation
```

Inputs to read: `hw.memsize`, wired limit and the real Metal cap (`mx.device_info()["max_recommended_working_set_size"]`, or oMLX `GET /api/status` `model_memory_max`, which is what the engine enforces; `model_memory_used` is weights only), chip bandwidth, weights size `W` (sum of safetensors from `https://huggingface.co/api/models/<repo>?blobs=true`), `config.json` (`num_hidden_layers`, `num_key_value_heads`, `head_dim`, `layer_types`/`full_attention_interval`, `sliding_window`; under `text_config` for multimodal), `max_position_embeddings`, `rope_scaling`, MoE active params, the card sheet, `mtp_num_hidden_layers`, ranked priorities and client count, free disk. The wired-limit procedure is under "The GPU wired limit" below (this Part); skip it if resident weights already fit under the default cap with room for KV.

```python
# omlx_budget.py: memory plan for one model
GiB = 1024**3
RESERVE = {"safe": (.20, 6, 16), "balanced": (.08, 3, 8), "aggressive": (.02, 1.5, 4)}
HEADROOM = {"safe": .90, "balanced": .92, "aggressive": .97, "custom": .95}
def kv_per_token(cfg, kv_bits=16):
    t = cfg.get("text_config", cfg); n = t["num_hidden_layers"]
    lt = t.get("layer_types") or ["full_attention" if (i+1) % t.get("full_attention_interval", 1) == 0 else "linear_attention" for i in range(n)]
    heads = t.get("num_key_value_heads") or t["num_attention_heads"]
    hd = t.get("head_dim") or t["hidden_size"] // t["num_attention_heads"]
    return sum(x in ("full_attention", "attention") for x in lt) * heads * hd * 4 * kv_bits / 16
def gdn_state(cfg):
    t = cfg.get("text_config", cfg); lin = sum(x == "linear_attention" for x in t.get("layer_types") or [])
    return lin * t.get("linear_num_value_heads", 0) * t.get("linear_key_head_dim", 0) * t.get("linear_value_head_dim", 0) * 4
def plan(ram_gib, tier, metal_cap_gib, weights_gb, cfg, native_ctx, kv_bits=16, want_ctx=None, max_conc=8):
    share, lo, hi = RESERVE[tier]; ram = ram_gib * GiB
    ceiling = min(ram - min(hi * GiB, max(lo * GiB, ram * share)), metal_cap_gib * GiB)
    usable = ceiling * HEADROOM[tier] - 0.5 * GiB
    free = usable - weights_gb * 1e9 * 1.05
    kvt, st = kv_per_token(cfg, kv_bits), gdn_state(cfg); ctx = want_ctx or native_ctx
    per_seq = ctx * kvt + st
    return dict(usable_gib=round(usable / GiB, 1), free_for_kv_gib=round(free / GiB, 1), kv_bytes_per_token=int(kvt),
                kv_gib_at_ctx=round(ctx * kvt / GiB, 2),
                max_ctx_single_seq=min(native_ctx, int((free - st) // kvt)) if kvt else native_ctx,
                concurrent_seqs_at_ctx=max(0, min(max_conc, int(free // per_seq))) if per_seq else max_conc)
```

### Hard rules R1-R23

- **R1 Load check:** `resident_weights <= usable`; else a smaller quant or model, MoE expert offload, or a bigger wired limit.
- **R2 Tier:** `safe` if heavy apps stay open; `balanced` default for a laptop; `aggressive` only for a dedicated inference Mac.
- **R3 Co-residency:** `sum resident(pinned) + largest unpinned that will load + KV_min <= usable`; else unpin, reassign roles or drop one. LRU eviction removes only unpinned models; each reload costs weights / SSD speed.
- **R4 Context:** `ctx = min(CTX_NATIVE, context_cap, client window, original pre-YaRN length)`, rounded down to a multiple of 1024.
- **R5 Concurrency:** `N = min(real parallel clients, concurrent_seqs(ctx), 8)`; each sub-agent counts; one user and one agent: 1-2; speed-head lane: 1.
- **R6:** if `N x ctx x kv_per_token > free_for_kv`, lower `ctx` or `N`, not the guard tier.
- **R7 KV compression:** compute 16-bit KV for `N x ctx`. If it fits with >= 20% slack leave compression **off** (no measured speedup, +/-3%). Else 8-bit first, 4-bit only if 8-bit does not fit. Hybrid models compress only their few full-attention layers, so savings are smaller. A format change invalidates cached prefixes. Sum only full-attention layers (read `layer_types`): Qwen3.6-27B has 16 of 64, so at 262144 tokens KV is 17.2 GB fp16, 9.1 GB q8_0, 4.8 GB q4_0; counting all 64 layers gives a wrong 19.3 GB at q4. Bytes/element: fp16 2, q8_0 1.0625, q4_0 0.5625. If an MTP drafter is loaded, add its full-attention KV (verified for llama.cpp, unverified for MLX).
- **R8/R9 Hot and SSD cache (oMLX):** `cache.ssd_cache_dir` on the fast internal SSD with most free space (`null` = `~/.omlx/cache`), never a slow external drive. `cache.ssd_cache_max_size`: `"auto"` is half of free space + cache and can eat a nearly full disk; use `min(auto, free - max(100 GB, 15% of disk))` and at least `3 x ctx x kv_per_token` for the largest model. `cache.hot_cache_max_size`: `"0"` = off; else `min(20% of RAM, free_for_kv - KV of running sequences)`; `"0"` if under ~8 GB; `"auto"` is not valid. `cache.hot_cache_write_through`: `true` only with a hot cache and frequent restarts/evictions.
- **R10 Sampling (read, never guess):** order: finetuner's card, base card (use the active mode), `generation_config.json`, then a task fallback only if the card is silent, labeled FALLBACK. The 0.0-0.2 coding range applies **only to non-reasoning instruct models**; never to thinking models (near-zero temperature can cause repetition loops). Fallbacks: agents 0.2-0.4, research 0.3-0.6, chat 0.7, top_p 0.9-0.95, top_k 20-40, repetition penalty 1.0 (above 1.0 only where a card says so). Cards differ by mode, e.g. a family's thinking set `T=1.0, top_p=0.95, top_k=20, presence=0` vs non-thinking `T=0.7, top_p=0.8, top_k=20, presence=1.5`; finetune cards sometimes ask for greedy plus a repetition penalty: read them first.
- **R11 Thinking:** `enable_thinking` matches the mode whose sampling was chosen. If on: budget from the card or >= 2048, `max_tokens >= budget + answer`, `reasoning_parser` set to the family's parser (parser `none` on an always-thinking model leaks `<think>` into the answer). Confirm with one request that the template honored the flag.
- **R12 Speculative:** MTP on when `mtp_num_hidden_layers >= 1`, the quantized files really contain MTP tensors (test one request or read the log) and the model type is supported (oMLX: `qwen3_5*`, `qwen3_6*`, `deepseek_v4*`). DFlash/DSpark instead only when a drafter exists for that exact model (exclusive with MTP). Speculation speeds decode only and varies by workload: measure.
- **R13:** pin the model that must answer instantly; TTL the rest.
- **R14 Prefill:** defaults unless a benchmark here shows otherwise; on M5+ try the oq_a8 or ANE prefill option via the engine benchmark, never both.
- **R15 Sampling guard:** the card and `generation_config.json` beat every generic table and Ollama's defaults (Ollama Modelfile defaults: `num_ctx 2048`, `temperature 0.8`, `top_k 40`, `top_p 0.9`, `repeat_penalty 1.0`: always set `num_ctx` from R4). Harnesses often send their own temperature/top_p: send one test request through each wired harness and log which value applied.
- **R16 (vllm-metal only):** use vLLM docs as a cross-check; KV shortage causes preempt-and-recompute stalls; do not copy CUDA vLLM values to a Mac.
- **R17 The card sheet is the source of every value.** Never reuse a config from another model, quant or earlier run without re-checking each value against that model's card ("same family" is not "same card"). The exact repo id goes in the config header.
- **R18 Resident = weights + mapped tables:** budget `W x 1.05 + T_mapped` (the table is warmed and competes for memory); disk need is the on-disk size. Such a model cannot share memory with another resident model (R3).
- **R19 Guard on pressure AND swap:** a guard that stops a healthy server on pressure alone is wrong (other apps returning raised pressure to 2 while the server idled). Trip when **(pressure >= 2 AND swap used growing for more than 90 s)**, or at pressure 4 at once, or when absolute swap passes the health-check limit. **Start the guard only after the model has fully loaded and the warm-up request returned** (a big load legitimately grows swap by several GB and raises pressure for seconds): start server, wait for `GET /v1/models` and the warm-up, then take the baseline (swap, pressure, state stamp) and launch the guard. During the load watch only the absolute limits. On a trip log the largest processes with `ps -o pid,rss,comm`, the values, and tell the user in one sentence. Script gotchas: macOS `sed -i ''`, `pmset -g therm` (not `thermlog`, which streams forever), zsh does not word-split unquoted variables.
- **R20 Stall timeouts:** an engine that aborts after N seconds without a token (mlx-serve defaults to 300 s) will kill a long cold prefill on a slower Mac: set `max(600 s, 3 x (128K / measured cold prefill tok/s))` or disable (`--timeout 0`) when the card allows; identical in D and O profiles.
- **R21 Heavy apps and resident servers:** before loading a model with `resident_total` over 70% of RAM, list apps over 2 GB (`ps -o pid,rss,comm`), ask the user to close or pause them, and check (do not assume) that no other engine has a model loaded. Never kill a user's app without asking; scheduled runs close/pause agreed apps beforehand, restore them afterwards and stop the server.
- **R22 Full repo id as model name:** copy the `id` from `GET /v1/models` (full repo id when listed that way) into every client config, harness entry, benchmark script and prompt for another agent, not a nickname. A stable alias only where the engine supports aliases and lists them. Re-check after every engine update.
- **R23 Reasoning per request when the pack defaults thinking off:** hand-overs and prompts for other agents say how to turn it on (`chat_template_kwargs {"enable_thinking": true}` or `reasoning_effort` with its accepted levels), the thinking sampling set to send, `max_tokens` allowance (budget + answer), the output field name, and that tool calls and quick edits stay thinking-off unless the card says otherwise. Harnesses that cannot send extra body fields get the server default changed only with the user's yes.

### Weights location and safe relocation

1. **Target = the engine's own default models directory** (read it from its help; mlx-serve `~/.mlx-serve/models/<org>/<repo>`, oMLX `~/.omlx/models`, Ollama via `ollama pull`, LM Studio `~/.lmstudio/models`, mlx-lm and HF tools `~/.cache/huggingface/hub`). Weights for a non-oMLX engine never go in `~/.omlx/models`. Download straight into place so no move is needed.
2. **Before any `mv`, `cp -R` or rename, inspect both ends** (read-only): `test -L` on source, destination and destination parent; `readlink` for links; `test -e <dst>`; same volume via `stat -f %d`.
3. **Back up any symlink before touching it** (`cp -P` or note `readlink` + `ls -ld` in `~/.local-llm-backups/<YYYYMMDD-HHMMSS>-relocate/`). Never rename or move over a link; never `mv src dst` when `dst` exists; never `rm -rf` before `test -L` says it is not a link. To replace a link: back up, `rm <link>` (no `-r`, no trailing slash), then move.
4. Same volume = `mv`; different volume = copy, verify, delete the original only with the user's yes (give size and time first).
5. **Verify:** entry, file, symlink (`find <dir> -type l | wc -l`) and byte counts match before and after; re-point the engine's `MODEL_DIR` (config backup first), restart (ask if busy), confirm the log shows the new path and `/v1/models` lists it; remove only an empty leftover parent with `rmdir`.
6. Record old path, new path, backup folder and counts in the Model Inventory. Never relocate while the model is loaded or a benchmark runs.

### Install, config files and maintenance

- Engine installs, ports and per-engine files: `local-inference-setup (Part: engines-and-settings)`. oMLX settings: `local-inference-setup (Part: engines-and-settings)`. Reuse an installed healthy engine.
- Every setting lives in a plain, readable flat file with a header noting inputs (RAM, wired limit, model repo id and revision); back up the old one to `<name>.<timestamp>.bak` (keep 5); secrets redacted in anything shown or logged. Tuning policy: card-optimized profile first, then at most a few A/B pairs (MTP on/off, KV off vs 8-bit) at one or two ladder rungs plus the quality mini-eval; no grid search.
- Mac equivalents of "offload to NVMe": the oMLX SSD KV cache, PLE SSD offload, MoE expert offload; each trades decode speed for fit, used only when `resident_weights > usable`.
- **Model Inventory** (kept by the bot): model repo id, device, engine, card library/lane, quant, size on disk (resident), context, measured tok/s (decode / prefill), power source, load test (pass / not loadable in <engine>), config files, installed and last-checked dates.
- **Done message:** `[OK] <model> is ready on <device> via <engine>. Speed: X tok/s decode, Y tok/s prefill at <ctx>. Run it: <command>. Config: <paths>; changes: <short list>. Disk used / free: <GB>.` plus the endpoint card.
- **Maintenance:** weekly update check (`local-inference-run (Part: updates-and-dashboard)`); keep configs in sync when the profile changes; list unused models with sizes and ask before deleting; keep the previous config beside the new one for rollback; never expose a server beyond loopback without being asked.

### Sizing, speed estimates and tuning on Apple Silicon

Numbers here are rules of thumb: label estimates as estimates and prefer measured values (`local-inference-run (Part: benchmarks)`).

### How the math works

- Unified memory is one pool for weights, KV cache and macOS.
- **Decode is memory-bandwidth bound:** ceiling tok/s ~ bandwidth (GB/s) / model size in memory (GB); real results are 50-80% of it. MoE generates at the speed of its *active* parameters but needs memory for all parameters.
- **Prefill is compute bound** (GPU cores matter); long prompts feel slow on small chips.
- Weights in memory ~ parameters (B) x bits / 8, plus about 10%. Per billion params: 4-bit ~0.55-0.6 GB, 5-6-bit ~0.7-0.85, 8-bit ~1.05, 16-bit ~2.0. Add KV cache (linear in context; q8 KV roughly halves it).
- macOS default GPU wired cap (`iogpu.wired_limit_mb` = 0): about 2/3 of RAM on Macs with 36 GB or less, about 3/4 on larger.

**Chip bandwidth, GB/s** (Pro/Max/Ultra missing from this table: base x 2 / 4 / 8, labeled estimates; read the real figure from the Mac or Apple's spec when available):

| Chip | Base | Pro | Max | Ultra |
|---|---|---|---|---|
| M1 | 68 | 200 | 400 | 800 |
| M2 | 100 | 200 | 400 | 800 |
| M3 | 100 | 150 | 400 | 819 |
| M4 | 120 | 273 | 546 | n/a |
| M5 | 153 | est. | est. | est. (reported: Max ~614, Ultra ~1.2 TB/s) |

M1/M2 have no native bf16: prefer `-fp16` builds when they exist.

### Model size by memory tier (pick the largest that fits with headroom, then the best quant)

| RAM | Comfortable size | Quant | Notes |
|---|---|---|---|
| 8 GB | 1-4B | 4-bit | tight; helpers and autocomplete |
| 16 GB | 7-9B | 4-bit (6 if short context) | keep context modest |
| 24 GB | 12-14B | 4-6-bit | sweet spot for mid-size |
| 32-36 GB | 14-32B | 4-bit for 32B, 8-bit for 14B | 32B 4-bit with moderate context |
| 48 GB | 32B comfortably | 4-6-bit | room for longer context or a second small model |
| 64 GB | 32B 8-bit, 70B 4-bit (tight) | 4-8-bit | raise the wired limit |
| 96-128 GB | 70B 4-8-bit, ~100B MoE | 4-8-bit | |
| 192-256 GB | 100-235B MoE, 70B 8-bit long context | 4-8-bit | |
| 512 GB | very large MoE | 4-bit | |

Current best open models change every few months: take names from the digest and the model card, not from this table. Usable memory ~ RAM minus 8-16 GB for macOS. A bigger model at 4-bit usually beats a smaller one at 8-bit if it fits with context room; under ~14B, prefer 8-bit when memory allows.

**Task shapes the config** (card values override these fallbacks): coding 32K+ context, temp 0.1-0.3, prompt cache on, draft model/MTP; research 64-128K+, temp 0.3-0.6, q8 KV to fit; chat 8-16K, 0.7-0.8; agents/tool calls 16-32K, 0.2-0.4, correct template and cache on; RAG 16-32K plus an embedding model; vision needs engine image support; serving binds LAN only if asked. "Fastest" -> smaller quants and MoE; "best quality" -> larger or 6-8-bit; "longest context" -> KV quantization; "leave memory free" -> one tier smaller.

### The GPU wired limit

- Key `iogpu.wired_limit_mb` (macOS 14+; macOS 13.x `debug.iogpu.wired_limit`). It is undocumented by Apple: confirm with `sysctl iogpu.wired_limit_mb` and **always read the value back**; setting a nonexistent key can seem to succeed. Use only these two names.
- `sudo sysctl iogpu.wired_limit_mb=<MB>` applies immediately, **resets at reboot**; restart the model server afterwards so it re-reads the working-set size. Ask once before using `sudo`.
- Headroom: leave 8-16 GB for macOS (clamp(RAM/8, 8, 16) GiB). Example for a 128 GB Mac: `114688` (112 GiB). Wiring near 100% can panic the machine. Raise it only when weights + KV do not fit under the default.
- Persistence is by LaunchDaemon running `/usr/sbin/sysctl -w iogpu.wired_limit_mb=<MB>` at boot (reported reliable); an `/etc/sysctl.conf` line is reported to work on some versions only, so verify after a reboot. The pipeline re-applies the limit at every engine start (if it reads 0 and the plan needs it) and the health check verifies it.
- These facts come from community write-ups and engine launchers; there is no Apple documentation.

### Speed and stability tips

- **Offload everything to the GPU** (`-ngl 99` in llama.cpp; MLX and Ollama do it by default). A smaller quant beats partial CPU offload. `-t` matters only for CPU-side work; start from performance cores. Do not claim memory "pinning" removes copies.
- **Power:** Low Power Mode throttles; check `pmset -g | grep -i -E 'lowpowermode|powermode'` before any benchmark or long job and warn; change it only with approval (`sudo pmset -a lowpowermode 0`). High Power Mode (`sudo pmset -a powermode 2`; 0 auto, 1 low; `-b` battery, `-c` AC) exists only on some Macs (MacBook Pro with Pro/Max chips, Mac mini with Pro chip, newer Mac Studio): check availability first. Wrap long jobs in `caffeinate -i`. Plug MacBooks in. `pmset -g therm` is coarse; the reliable thermal signal is tok/s falling in a sustained run.
- **Context:** set only what is needed. llama.cpp `-c`; Ollama `OLLAMA_CONTEXT_LENGTH`/`num_ctx`; mlx `--max-kv-size`.
- **KV and attention:** use the author's engine's own KV flags (MLX `--kv-bits`; see the per-engine KV section in `local-inference-setup (Part: engines-and-settings)`); never copy llama.cpp or NVIDIA flags into an MLX setup. On llama.cpp/Ollama: flash attention plus same-type K/V (`--cache-type-k q8_0 --cache-type-v q8_0`, `OLLAMA_KV_CACHE_TYPE=q8_0`). Pin concurrency to 1 for a single user: parallel slots and prompt caches share the KV budget (llama-server now defaults to auto slots).
- **Decode speed:** smaller quant is faster (4-bit about 2x 8-bit); MoE beats dense of equal size; speculative decoding with a same-family draft (`-md`, `--draft-model`) or the model's own MTP; prompt caching for repeated system prompts. Slow prefill: shorter prompts, byte-identical prefix, raise `--prefill-step-size` (mlx-lm) or `-ub`/`-b` (llama.cpp) and measure.
- **Hygiene:** close browsers and Docker before big loads; yellow/red memory pressure means swapping and collapsing speed; keep models on the internal SSD (an external SSD must be mounted before the engine starts).

### Quick FAQ

- *Fastest runtime?* MLX is often fastest for decode, llama.cpp close behind; benchmark both on the model.
- *First response slow, later tokens fast?* Prefill; prompt caching helps.
- *Sudden slowdown?* Memory pressure or swap, thermal throttling, or a very long context.
- *Studio vs MacBook Pro vs mini?* Studio: most memory and bandwidth and sustained speed; MacBook Pro Max: portable with high bandwidth; mini: best value for small and mid models.
- *Serve to other devices?* Every engine exposes an OpenAI-style API; bind to a LAN address only when the user asks, with a key and a firewall note. Multiple Macs get a role each: the biggest serves the best model, a laptop gets a lighter model for offline.

## Part: local-inference-engines-and-settings

### Step 0: freshness check (before configuring ANY engine)

**Freshness rule:** engines update faster than models. Before configuring any engine, the first step is always the same: look up the engine's latest release tag and changelog, its README and docs, and its config schema or settings source, both at the version installed on the Mac and at the latest version. Never assume this skill text is fresh: treat the skills as a map of where to look and the live source as the truth. If the live source disagrees with the skill, follow the source and tell the user what changed (file, key or default, old vs new).

How (read-only, each command inside `guard`):
1. Installed version: the engine's own version command (`omlx --version`, `mlx_lm.server --help` header, `llama-server --version`, `ollama -v`, `lms version`, `mlx-serve --version`; for apps, the app's About box or `brew list --versions <formula>` / `brew list --cask --versions <cask>`).
2. Latest version: `curl -s https://api.github.com/repos/<owner>/<repo>/releases?per_page=5` (note `prerelease` and "release candidate" in the body; a release candidate is not the stable release).
3. Changelog/release notes between installed and latest; README and docs at the installed tag and at the latest tag (`https://raw.githubusercontent.com/<owner>/<repo>/<tag>/README.md`).
4. Config schema or settings source at both tags (for oMLX `omlx/settings.py` and `omlx/model_settings.py`). Diff the key lists; any added, removed or renamed key is reported before writing.

### Config file map (engine-wide vs per-model)

**Verified 2026-12-10** against source at these tags: oMLX v0.8.5 (latest stable; v0.8.6rc1 of Dec 7 is a release candidate), mlx-lm v0.32.2, mlx-vlm v0.8.4, llama.cpp b13146, Ollama v0.40.21 (v0.40.22-rc1 exists), LM Studio docs repo 8c7159b (Oct 20) + lms CLI f2451dc (Dec 3) + lmstudio-js 27b3c19 (Dec 10), exo v1.0.71 (main a60b956, Nov 6), mlx-serve v26.12.2, vllm-metal v0.34.0, SGLang v1.0.0, DwarfStar `antirez/ds4` 68112aa (no tags), Splash 1.8.0, MTPLX `youssofal/MTPLX` v3.0.0 (re-checked 2026-12-11), uzu 0.7.13. **Re-check every time (step 0).** Citations are `path:line @tag`.

**Latest releases, re-checked 2026-12-20 (GitHub releases/tags, PyPI, Homebrew):** oMLX **v0.8.7** (stable hotfix, published 2026-12-18 11:20 AM CT; v0.8.6 of the same day is superseded), mlx-lm v0.32.2 (unchanged), mlx-vlm **v0.8.5**, MLX **v0.33.0**, llama.cpp **b13559** (b13559 published 2026-12-20 4:18 PM CT; `common/arg.cpp`, `common/arg.h`, `common/common.h`, `include/llama.h` and `tools/server/README.md` are byte-identical to b13526, so no flag or documented default changed), Ollama **v0.40.25** (Homebrew formula `ollama` and cask `ollama-app` now 0.40.25), LM Studio **0.4.32** (changelog December 19, 2026, build 3; Homebrew cask 0.4.32,3). 0.4.32 changes: model-provided sampling defaults for GGUF models; on Mac, MLX models use the recommended temperature, top-k and top-p from `generation_config.json`; auto selection of flash attention and load mode for the llama.cpp engine; on Mac, per-model oMLX RAM prompt-cache limits and RAM-only caching; LM Link fixes (an installation copied from another machine may need to sign in again). Source: https://lmstudio.ai/changelog/lmstudio/lmstudio-v0.4.32, exo v1.0.71 (unchanged; main still a60b956), mlx-serve **v26.12.6**, vllm-metal **v0.35.0**, DwarfStar `antirez/ds4` main **dd23541** (71 commits after 68112aa), MTPLX **v3.1.0**. Splash and uzu: not re-checked today (UNVERIFIED). A citation below that names an older tag stays a citation of that tag; the deltas since are listed in the engine sections.

**MLX 0.33.0 (published 2026-12-18 1:28 AM CT):** no prebuilt wheels for macOS 14 or Python 3.10 (PyPI files for 0.33.0 are `macosx_15_0_arm64` and newer, cp311+; 0.32.5 still has `macosx_14_0_arm64` wheels). mlx-lm 0.32.2 requires `mlx>=0.32.2` on Darwin, so a fresh install can pull 0.33.0. On macOS 14, pin `mlx<0.33` or build from source. Source: https://github.com/ml-explore/mlx/releases/tag/v0.33.0 and https://pypi.org/project/mlx/#files.

Two levels everywhere: **engine-wide** = one file/env/flags for the whole server; **per-model** = settings that follow one model. Where an engine has no file at a level, the map says so and names what plays that role (flags, launch script, model-folder file).

**Read-only path discovery (all engines):** existence `ls -ld <path>`; JSON keys only `jq 'paths(scalars) | map(tostring) | join(".")' file`; JSON values with secret fields deleted `jq 'del(.. | .api_key?, .secret_key?, .apiKey?, .token?, .password?, .auth?, .env?, .headers?, .Authorization?)' file | redact`; TOML/INI/Modelfile names only `rg -o '^\s*[A-Za-z_][A-Za-z0-9_.-]*\s*=' file | sed -E 's/\s*=.*//'`; env override set? `[ -n "$NAME" ] && echo "NAME set"` (never print the value unless it is a known path such as `OMLX_BASE_PATH`, `HF_HOME`, `OLLAMA_MODELS`, `LLAMA_CACHE`). The LM Studio home pointer `~/.lmstudio-home-pointer` is read with `[ -f ... ] && cat`: reading is fine, but running `lms` itself creates the pointer file if missing (lmstudio-js `packages/lms-common-server/src/findLMStudioHome.ts`), so do not run `lms` just to find the path.

#### oMLX (the reference case: two files)

| Level | File | Default path | Path overrides |
|---|---|---|---|
| Engine-wide | `settings.json` (JSON, `"version": "1.0"`) | `~/.omlx/settings.json` | base path priority: `--base-path` (CLI) > `OMLX_BASE_PATH` > the macOS app's bootstrap file `~/Library/Application Support/oMLX/base-path` > `~/.omlx` (omlx/settings.py:57-75, 1191-1195; omlx/cli.py:1406 @v0.8.5). Both files live under the same base path |
| Per-model | `model_settings.json` (JSON, `"version": 3`, one top-level `"models"` object keyed by model id) | `~/.omlx/model_settings.json` | same base path (omlx/model_settings.py:35, 804, 1019 @v0.8.5) |

Related files in the same base path, not settings: `model_profiles.json`, `global_templates.json` (omlx/model_settings.py:805-806 @v0.8.5). Model id = `<owner>/<repo>` folder under a model dir (omlx/model_discovery.py:2032-2039 @v0.8.5). Both files are written atomically by oMLX (temp `<name>.<pid>.tmp`, fsync, replace); `settings.json` is written mode 0o600 (omlx/settings.py:1673-1690; omlx/model_settings.py:1027-1045 @v0.8.5). `settings.json` can hold `auth.api_key`: read it only with the secret fields deleted.

**Engine-wide schema** (top-level sections; omlx/settings.py:1141-1170 @v0.8.5): `server` (host `127.0.0.1`, port 8000, log_level, cors_origins, server_aliases), `model` (model_dirs `[]` = `<base>/models`, model_fallback), `memory` (prefill_memory_guard, **memory_guard_tier** `balanced` [`off|safe|balanced|aggressive|custom`], memory_guard_custom_ceiling_gb, soft_threshold 0.85, hard_threshold 0.95, prefill_safe_zone_ratio 0.80, prefill_min_chunk_tokens 32), `scheduler` (max_concurrent_requests 8, embedding_batch_size 32, chunked_prefill false, prefill_priority `context`, concurrent_priority), `cache` (enabled true, hot_cache_only, ssd_cache_dir null = `<base>/cache`, ssd_cache_max_size `auto`, hot_cache_max_size `0`, hot_cache_write_through, ane_compile_cache, initial_cache_blocks 256), `auth`, `mcp`, `huggingface`, `modelscope`, `network`, `tls` (present since v0.8.6rc1: `enabled` false, `port` 8443, `cert_file`, `key_file`; omlx/settings.py:831-837, 1208 @v0.8.7), `sampling` (max_context_window 32768 fallback, max_context_window_policy null, max_tokens 32768, temperature 1.0, top_p 0.95, top_k 0, repetition_penalty 1.0), `logging`, `claude_code`, `integrations`, `ui`, `usage`, `idle_timeout` (idle_timeout_seconds null).

**Per-model schema** (omlx/model_settings.py:479-720 @v0.8.5): `max_context_window`, `max_tokens`, `temperature`, `top_p`, `top_k`, `repetition_penalty`, `min_p`, `presence_penalty`, `force_sampling`, `max_tool_result_tokens`, `chat_template_kwargs`, `forced_ct_kwargs`, **`ttl_seconds`**, `model_type_override`, `model_alias`, `index_cache_freq`, **`enable_thinking`**, `qwen4_ple_ssd_offload`, `deepseek_v41_engram_ssd_offload`, `activation_fp16_enabled`, `preserve_thinking`, `thinking_budget_enabled`, `thinking_budget_tokens`, `reasoning_parser` (xgrammar builtin name, e.g. `qwen`), `turboquant_kv_enabled`, `turboquant_kv_scheme` (`turboquant|affine4|affine8`), `turboquant_kv_bits` (2..8), `turboquant_skip_last`, `qwen35_ane_prefill_*`, `a8_prefill_enabled`, `moe_expert_offload_*`, `specprefill_*`, `dflash_*`, `mtp_enabled`, `mtp_adaptive_max_depth`, `mtp_fixed_depth`, `vlm_mtp_*`, `lora_adapter`, **`is_pinned`**, `is_default`, `is_hidden`, `is_favorite`, `external_engine`, `trust_remote_code`, `display_name`, `active_profile_name`, `skip_vision_encoder` (default false; v0.8.6+, omlx/model_settings.py:712 @v0.8.7).

**oMLX 0.8.6rc2+ DFlash and oQ naming (verified 2026-12-14 against omlx/model_settings.py, docs/experimental/dflash_mlx_integration.md and oq.py @ f6f8c51):** per-model `dflash_enabled` + `dflash_draft_model` (no default drafter; for Qwen4-35B-A3B the docs name `incoai/Qwen4-35B-A3B-DFlash2`, a long-context finetune of `RadixArk/Qwen4-35B-A3B-Dflash2`, which rc2 notes say still works), `dflash_verify_mode` (default `adaptive`). DFlash is exclusive with `mtp_enabled` and MoE offload; causal DFlash2 is clamped to block 4 and the draft is quantized to 4-bit g64 at load by default. Global `max_context_window` defaults to 32768: raise it per model. `qwen4_ple_ssd_offload` moves the Qwen4 n-gram table to SSD. oQ suffixes: `e` = enhanced, `h` = trellis (the flag in oq.py is still named `hadamard`), `-ngram` = n-gram table at source precision, `-mtp` = MTP head kept. `_version.py` does not change between an rc tag and later main commits (rc2 tag 640b13b and main f6f8c51 both read 0.8.6rc2), so pin and identify oMLX builds by git SHA, never by `--version`. PR #6203 (vectorized sampled-draft verify, merged f6f8c51 on 2026-12-13, not in a release as of 2026-12-14) only helps sampled decoding at concurrency >1: +3.5% at the card sampler (top-k 20 + top-p 0.95) vs +11.8% at top-p-only on an M5 Ultra at 4 requests, ~0% at concurrency 1, greedy untouched. Read the PR body's own tables before quoting a headline speedup.

**oMLX v0.8.6 and v0.8.7 (stable; checked 2026-12-19 from the v0.8.7 release notes and source at tag v0.8.7):** v0.8.6 shipped 2026-12-18 6:44 AM CT and hotfix v0.8.7 at 11:20 AM CT. 0.8.7 fixes NemoChonk using too much memory on long prompts in hot-cache-only mode (#6605) and maps NemoChonk `reasoning_effort` to the levels the model knows (#6607); prefer 0.8.7 over 0.8.6. New keys since v0.8.5 (diff of omlx/settings.py and omlx/model_settings.py, v0.8.5 vs v0.8.7): engine-wide `tls` section; `huggingface.token` (default `''`); `model.single_model_mode` (default false); `logging.save_to_disk` (default true); `integrations.splash_sparse_kv_memory_gb` (default null = Splash's floor) and `integrations.splash_strict_thinking` (default false); per-model `skip_vision_encoder` (default false; the release notes say Memory Saving skips the vision encoder and saves about 3.3 GB on NemoChonk text-only use) and `qwen35_ane_prefill_causal_pipeline`, `qwen35_ane_prefill_attn_mlp_fraction`, `qwen35_ane_prefill_attn_q_gate`. `omlx/model_settings.py` is identical at v0.8.6 and v0.8.7. Upgrade notes from the release: DFlash draft models load as 4-bit by default (turn off "Use a quantized draft model" in Model Settings to keep BF16, #6260); a `chat_template` sent in `chat_template_kwargs` is refused with a 400 and the model's own template is always used; the download form and oQ Uploader no longer have a token field, enter the HF token once in Settings (#5974); oQh builds are v2 only, up to oQ6h; pip 24.1 to 25.3 fails with `Invalid version: 'music'` on the mlx-audio dependency, so run `pip install -U pip` first (DMG unaffected, #6599); "Skip API key verification" applies only when the admin page is opened as `localhost` or `127.0.0.1`. **Security advisories published 2026-12-18:** GHSA-fg8r-qhxx-w47c (High: any web page could claim the first admin API key of a keyless server through the user's browser; fixed in 0.8.6), GHSA-9gf4-gpm8-3532 (High: a `chat_template` in `chat_template_kwargs` was rendered without the Jinja sandbox by six bundled VLM processors; fixed in 0.8.6), GHSA-xw6q-hg94-xgmf (Medium: TRACE request logging wrote admin request bodies, including API keys and tokens, to `server.log`; fixed in 0.8.6; rotate keys if such a log was shared), GHSA-xgxq-jm3c-49h9 (High: a checkpoint's chat template could write files through audio embedding input; fixed in 0.8.5), GHSA-j869-9622-w8wg (High: unauthenticated setup-api-key call could lead to `trust_remote_code` execution; fixed in 0.7.0). Set an API key on a shared Mac. Sources: https://github.com/jundot/omlx/releases/tag/v0.8.7 and https://github.com/jundot/omlx/security/advisories.

**Memory guard is engine-wide only.** `memory.memory_guard_tier` is not a per-model key: `rg -c memory_guard omlx/model_settings.py` returns 0 at v0.8.5 and at v0.8.6rc1. Say so when a user asks for a "per-model memory guard"; the per-model levers that trade memory are `max_context_window`, `turboquant_kv_*` and the offload keys.

**Precedence**
- Engine-wide values: CLI > env (`OMLX_*`) > `settings.json` > defaults ("priority hierarchy: CLI > env > file > defaults", omlx/settings.py:1180-1212 @v0.8.5; README.md:405 "CLI flags take precedence"). A flag left on the launch command silently overrides a file edit.
- Sampling (temperature, top_p, top_k): API request > per-model `model_settings.json` > OCR defaults > engine-wide `sampling`. If `force_sampling` is true (global runtime or per-model), the request is ignored and per-model > OCR > engine-wide applies. `repetition_penalty`: request > per-model > OCR > engine-wide (1.0). `min_p`, `presence_penalty`: request > per-model > 0.0. `max_tokens`: always request > per-model > OCR > engine-wide (omlx/server.py:1964-2075 @v0.8.5).
- Context: 1 per-model `max_context_window` (not capped by policy), 2 model-native context optionally clamped by engine-wide `sampling.max_context_window_policy`, 3 engine-wide fallback `sampling.max_context_window` (32768) (omlx/server.py `_configured_max_context_window` @v0.8.5).
- TTL: per-model `ttl_seconds`, else engine-wide `idle_timeout.idle_timeout_seconds`; pinned models are never unloaded by TTL (omlx/engine_pool.py:5128-5140 @v0.8.5).

**Restart or reload**
- Engine-wide via admin API `POST /admin/api/global-settings`: applied at runtime (`runtime_applied` includes `memory_guard_tier`, `prefill_memory_guard`, `chunked_prefill`, `prefill_priority`, `cache`, `sampling`, `model_dirs`, ...); "network binding and MCP config path changes require a server restart" (omlx/admin/routes.py:5359, handler docstring @v0.8.5). Editing `settings.json` by hand needs the server stopped, then `omlx restart` (library "Writing and applying" step 2). A CLI flag change needs a restart with the new flags.
- Per-model via `PUT /admin/api/models/{model_id}/settings` (omlx/admin/routes.py:1778, 3117 @v0.8.5): sampling, thinking, TTL and pin apply live. Load-time settings auto-unload the loaded model (and re-load it if pinned): the engine runtime signature (`trust_remote_code`, `external_engine`, `index_cache_freq`, `mtp_*`, PLE/engram offload, `turboquant_kv_*`, `a8_prefill`, ANE prefill, `max_context_window`, `moe_expert_offload_*`, `activation_fp16_enabled`, `lora_adapter`), plus `model_type_override`, a removed SpecPrefill draft and `dflash_*` (omlx/admin/routes.py:3830-3890; omlx/engine_pool.py `_engine_runtime_signature` @v0.8.5). The response reports `requires_reload`, `auto_unloaded`, `auto_reloaded`, `reload_deferred` (busy engines unload after draining).

**Worked example: `mlx-community/Qwen3.6-27B-8bit` on a 128 GB M5 Max** (model repo @ `c5a593c1475a746e43a543b0a02bd2b357e5745f`; base card `Qwen/Qwen3.6-27B` @ `1cda14dd71a3f47115850eb790f416f165da1cb5`).

Derived values:
- Weights: safetensors total 29,500,938,720 bytes = 27.48 GiB (index `metadata.total_size`); resident = W x 1.05 = 28.85 GiB (R18).
- Memory budget, balanced tier, 128 GiB RAM, assuming the Metal cap is not lower than 120 GiB (read it: `mx.device_info()["max_recommended_working_set_size"]`): reserve 8 GiB, usable 109.90 GiB, free_for_kv 81.05 GiB.
- KV: `layer_types` = 16 full-attention + 48 linear-attention of 64; kv_heads 4 x head_dim 256 -> 16 x 4 x 256 x 2 x 2 = 64 KiB/token fp16; at 262,144 tokens = 16.00 GiB. 16 GiB of 81 GiB free leaves far more than 20% slack, so KV compression stays **off** (R7). Gibberish/loop rule: raise KV precision, never 4-bit.
- Context: native 262,144 (`max_position_embeddings`); base card: "at least 128K tokens to preserve thinking capabilities" -> `max_context_window` 262144 (R4).
- Sampling: base card, thinking mode for general tasks: temperature 1.0, top_p 0.95, top_k 20, min_p 0.0, presence_penalty 0.0, repetition_penalty 1.0 (base README lines 636-638; the MLX repo's own card has no sampling; its `generation_config.json` agrees: 1.0 / 0.95 / 20). The card's precise-coding thinking set is temperature 0.6; the non-thinking set is 0.7 / 0.8 / 20 / presence 1.5. Use the mode the user works in.
- Thinking: "Qwen3.6 models operate in thinking mode by default" (base README line 643) -> `enable_thinking` true. Output length: card recommends 32,768 for most queries -> `max_tokens` 32768. No numeric thinking budget on the card -> `thinking_budget_enabled` false.
- MTP: `mtp_num_hidden_layers` 1 in config, but the MLX 8-bit index has 0 MTP tensors (the base repo has 15) -> `mtp_enabled` false (R12 needs the tensors present).
- Pin/TTL: the main daily model is pinned (R13). TTL is skipped for pinned models; if unpinned, `ttl_seconds` = max(typical gap between uses, 5 x reload time), reload ~ 27.5 GiB / SSD read speed (measure).
- Concurrency: one user and one agent -> `scheduler.max_concurrent_requests` 2 (R5).

Engine-wide `~/.omlx/settings.json` (only the keys being set; oMLX keeps the rest):
```json
{
  "version": "1.0",
  "server": {"host": "127.0.0.1", "port": 8000},
  "memory": {"memory_guard_tier": "balanced", "prefill_memory_guard": true},
  "scheduler": {"max_concurrent_requests": 2},
  "cache": {"enabled": true, "ssd_cache_dir": null, "ssd_cache_max_size": "auto", "hot_cache_max_size": "0"}
}
```
`ssd_cache_max_size`: replace `"auto"` with `min(auto, free - max(100 GB, 15% of disk))` once free disk is read (R8/R9).

Per-model `~/.omlx/model_settings.json`:
```json
{
  "version": 3,
  "models": {
    "mlx-community/Qwen3.6-27B-8bit": {
      "max_context_window": 262144,
      "max_tokens": 32768,
      "temperature": 1.0,
      "top_p": 0.95,
      "top_k": 20,
      "min_p": 0.0,
      "presence_penalty": 0.0,
      "repetition_penalty": 1.0,
      "force_sampling": false,
      "enable_thinking": true,
      "thinking_budget_enabled": false,
      "reasoning_parser": "qwen",
      "turboquant_kv_enabled": false,
      "mtp_enabled": false,
      "ttl_seconds": null,
      "is_pinned": true
    }
  }
}
```
Header note kept beside the files: inputs RAM 128 GiB, wired limit (read), repo id and revision above. `reasoning_parser` "qwen" is the xgrammar builtin name in the field comment (omlx/model_settings.py:535-536 @v0.8.5); the admin API rejects unknown names.

#### Other engines: engine-wide vs per-model

| Engine | Engine-wide level | Per-model level | Precedence | Restart or reload |
|---|---|---|---|---|
| **mlx-lm server** (v0.32.2) | No config file found: CLI flags (`--host --port --model --temp --top-p --top-k --min-p --max-tokens --kv-bits --kv-group-size --quantized-kv-start --prompt-cache-size --prompt-cache-bytes --decode-concurrency --prompt-concurrency --draft-model`). Weights: HF Hub cache (default `~/.cache/huggingface/hub`, `HF_HOME`/`HF_HUB_CACHE`) | No per-model settings file. The model folder's `generation_config.json` is read only for `eos_token_id` (mlx_lm/utils.py:367-376 @v0.32.2). The library's "per-model YAML" is a bot-kept record, not an mlx-lm file | request body > CLI default (server default `--temp` 0.0, mlx_lm/server.py:1312, 1989-1992 @v0.32.2) | flag change = restart the server |
| **mlx-vlm server** (v0.8.4; latest v0.8.5, PyPI 2026-12-15; server CLI flags in `mlx_vlm/server/cli.py` unchanged v0.8.4 -> v0.8.5, default host still `0.0.0.0`) | No config file found: CLI flags + env (`MLX_VLM_MODEL_PATHS`, `MLX_VLM_MAX_NUM_SEQS`, `MLX_VLM_ENABLE_THINKING`). APC disk cache `~/.cache/mlx-vlm/apc` (`MLX_VLM_CACHE_HOME`) (mlx_vlm/apc.py:87-91 @v0.8.4) | Checkpoint `generation_config.json`, merged into the model config (mlx_vlm/utils.py:105-119 @v0.8.4) | request > checkpoint defaults > library defaults (`resolve_sampling_defaults`, mlx_vlm/server) | flag/env change = restart |
| **llama.cpp / llama-server** (b13146; latest b13559 on 2026-12-20: no flag removed or added since b13526 (`common/arg.cpp` byte-identical b13526 vs b13559); new flags `--cache-disk`/`-cdisk` (experimental disk prompt cache, default disabled, requires cache-ram), `--cache-disk-max-size`, `--cache-disk-min-tokens`, `--kv-unified-preempt`/`--no-kv-unified-preempt`, `--moe-cache-fit`, `--service-sock`, `--chat-input-special`/`--no-chat-input-special`, `--dkl-probe`, `--probe-chunks`; common/arg.cpp @b13526, unchanged @b13559) | User config `${XDG_CONFIG_HOME:-~/.config}/llama.cpp/config.ini`, then system `/etc/llama.cpp/config.ini` (common/arg.cpp:743-795 @b13146). Router: `--models-preset` INI `[*]` global section. Cache/downloads `~/Library/Caches/llama.cpp` (`LLAMA_CACHE`) (common/common.cpp:981-999). Slot KV save `--slot-save-path` (off by default) | Router preset INI: one `[model]` section per model; keys are argument names without dashes (tools/server/README.md:2140-2200 @b13146) | config files first (later file wins), then env `LLAMA_ARG_*`, then CLI (common/arg.cpp:795; README:317). Router presets: 1 CLI, 2 model section, 3 `[*]` (README:2187) | config.ini/flags: restart. Preset edit: `GET /models?reload=1` refreshes the list; a running model that was updated is unloaded (README:2287-2289) |
| **Ollama** (v0.40.21; latest v0.40.25, 2026-12-19) | Server env vars (`OLLAMA_HOST`, `OLLAMA_MODELS`, `OLLAMA_CONTEXT_LENGTH`, `OLLAMA_KEEP_ALIVE`, `OLLAMA_NUM_PARALLEL`, `OLLAMA_MAX_LOADED_MODELS`, `OLLAMA_KV_CACHE_TYPE`, `OLLAMA_FLASH_ATTENTION`; since v0.40.22 also the MLX conversation disk cache: `OLLAMA_KV_CACHE_POLICY` `balanced` default, `lean` or `warm`; `OLLAMA_KV_CACHE_DISK_SIZE` default 10% of disk, `0` disables; `OLLAMA_KV_CACHE_DISK_TTL` default 24h; `OLLAMA_KV_CACHE_DIR` default OS user cache dir; `OLLAMA_NOPRUNE=1` now also skips KV-cache cleanup; envconfig/config.go and docs/faq.mdx @v0.40.25); Mac app: `launchctl setenv`, then restart the app (docs/faq.mdx:102-114). Models `~/.ollama/models` (`OLLAMA_MODELS`) (envconfig/config.go:111-124). App settings DB `~/Library/Application Support/Ollama/db.sqlite` (internal/onboarding/app_state.go:27-31); `~/.ollama/server.json` holds only the cloud toggle (app/store/cloud_config.go:15-22) | Modelfile (`FROM`, `PARAMETER num_ctx temperature top_p top_k min_p repeat_penalty num_predict ...`), stored in the model's manifest/params blob under the models dir; built with `ollama create <name> -f Modelfile` (docs/modelfile.mdx:136-160) | request `options` > Modelfile `PARAMETER` > model generation defaults > server defaults (env or VRAM-tier auto context 4k/32k/256k) (server/routes.go:140-162, 2608-2623); request `keep_alive` > `OLLAMA_KEEP_ALIVE` (faq:343) | env change: restart app/server. Modelfile change: `ollama create` again; loaded runner reloads on next use |
| **LM Studio** (closed-source app; docs + open-source lms CLI) | Home: `~/.lmstudio-home-pointer` content, else `~/.cache/lm-studio` if it exists, else `~/.lmstudio` (lmstudio-js findLMStudioHome.ts). App settings `<home>/settings.json` (has `downloadsFolder` = models folder) (lms src/subcommands/importCmd.ts:344-385). Server settings (port, auth, JIT, auto-evict) in the Developer tab; last server status `<home>/.internal/http-server-config.json` (lms src/localAPIServer.ts:170-176) | Per-model defaults: My Models > gear icon, used whenever the model loads incl. `lms load` (docs 0_app/5_advanced/per-model.mdx). **File (VERIFIED BY REPORT ONLY, the app is closed source and neither lms nor lmstudio-js touches it):** `<home>/.internal/user-concrete-model-default-config/<publisher>/<model>[/<file>.gguf].json` (lmstudio-bug-tracker #1540 macOS, #969 Windows, #1678 and #2061 Linux; the exact name form differs by version: `<model>.json` vs `<file>.gguf.json`, UNVERIFIED on 0.4.31). Schema (VERIFIED: docs 0_app/3_modelyaml/index.md:78-100 and lms-shared-types KVConfig.ts:21-26): `{"preset":"","operation":{"fields":[]},"load":{"fields":[{"key":...,"value":...}]}}`. Keys (lmstudio-js lms-kv-config/src/schema.ts @27b3c19): `llm.load.contextLength` (299-306), `llm.load.llama.flashAttention` (530), `.keepModelInMemory`/`.useFp16ForKVCache`/`.tryMmap`/`.tryDirectIO` (555-558), `.kCacheQuantizationType`/`.vCacheQuantizationType` (571-580), `llm.load.mlx.kvCacheQuantization` `{enabled:false,bits:8,groupSize:64,quantizedStart:5000}` (588-590), `llm.load.numParallelSessions` (710, default 4), `.useUnifiedKvCache` (711); sampling is `llm.prediction.*`. Unknown keys are silently ignored (#2061), so only schema keys work. Edit by hand only with the app quit and after a backup. Confirm path/name on the user's version (read-only): `find ~/.lmstudio/.internal/user-concrete-model-default-config -name '*.json' -maxdepth 4 \| head -20` (substitute the resolved home), then `python3 -m json.tool <file>`. Presets: `~/.lmstudio/config-presets` (docs 0_app/3_presets/index.md:43-50); global `defaultContextLength` is in `<home>/settings.json` (#2061) | per-request `ttl` > app default idle TTL (60 min for JIT) (docs ttl-and-auto-evict.md:11-25). Load config layers (VERIFIED names, kvconfig `KVConfig.ts:29-56`): `apiOverride` (a value passed by API/CLI; the SDK appends it last, ModelNamespace.ts:293-296, LLMDynamicHandle.ts:803; `lms load` sends only the flags you set, load.ts:325-356) > `userModelDefault` ("User editable per model defaults", the file above) > `virtualModel` > `modelDefault` > `hardware`; `collapseKVStack` is last-layer-wins (lms-kv-config/src/KVConfig.ts:1413-1421). **The app-side merge order is UNVERIFIED (closed source).** Confirm (changes state: loads a model): save a per-model context of 8192, `lms load <m> -y; lms ps --json` (expect 8192), `lms unload <m>; lms load <m> -c 4096 -y; lms ps --json` (expect 4096 = the CLI value won); or REST `POST /api/v1/models/load` with `"echo_load_config": true` | load settings: reload the model; server settings: restart the server |
| **exo** (v1.0.71) | `~/.exo/config.toml` (`EXO_CONFIG_FILE`, under `EXO_CONFIG_HOME`; on macOS `~/.exo` unless `EXO_HOME`) is read at startup, but `NodeConfig` has no fields and applying it is a no-op (constants.py:75; info_gatherer.py:294-309; apply.py:300 @v1.0.71): effectively no settings file; use CLI (`--api-port` 52415) and env (`EXO_MODELS_DIRS`, `EXO_MODELS_READ_ONLY_DIRS`, `EXO_DEFAULT_MODELS_DIR`, `EXO_OFFLINE`). Models `~/.exo/models/<org>--<name>/` | exo model cards (built-in resources; custom cards `~/.exo/custom_model_cards`) carry `context_length`, `sampling_defaults` (model_cards.py:135-153 @v1.0.71) | n/a | restart exo to re-read config.toml ("reloaded from the file only at startup") |
| **mlx-serve** (v26.12.2; latest v26.12.6, 2026-12-18) | `~/.mlx-serve/generation-settings.json`: global generation rules, e.g. `{"temperature": {"value": 0.8}}`; CLI flags. Models `~/.mlx-serve/models` (`--model-dir`). No env override for the settings path besides `HOME` (src/host/registry/model_settings.zig homeFile) | `~/.mlx-serve/model-settings.json`, keyed by the model's absolute path: `alias`, `ctx_size`, `kv_quant` (`off|4|8`), `mtp`, `mtp_acceptance`, `mtp_greedy_tail`, `int8_prefill`, `lm_head_mxfp8`, `config_overrides`, `chat_template_kwargs`, `generation_defaults`, `drafter`, `ane` (docs/reference.md:340, 952 @v26.12.2); at v26.12.6 also per-model `glp` (JSON `{path, alpha?}`, `"enabled": false` switches it off) and `qwen4_w8a8`, and the engine enum no longer has `ds4` (src/host/registry/model_settings.zig @v26.12.6) | load settings: per-model entry outranks the flag (docs/cli.md:79, 83). Generation rules: model rules replace global ones field by field; a rule fills a field the request omits, `ignore_client` replaces the request value (reference.md:271) | model-settings read at every model load: no restart, unload + load the model (`/v1/unload-model` + `/v1/load-model`); generation rules read per request (mtime-checked) |
| **vllm-metal** (v0.34.0; latest stable v0.35.0, 2026-12-12, which tracks vLLM v0.35.0 and drops vLLM 0.34.0 compatibility, release notes #1472; its `.github/vllm-release-tag.commit` reads `v0.35.0`) | No vllm-metal settings file found. It is a vLLM plugin with no CLI of its own: you run `vllm serve`, and the flags are vLLM v0.34.0's (pinned in `.github/vllm-release-tag.commit`; 62d4bc3). Optional YAML via `vllm serve --config <file>` (flags only). Env: `VLLM_METAL_*`, `VLLM_MLX_DEVICE` (vllm_metal/envs.py:138-258; docs/configuration.md @v0.34.0), none with a flag twin | none found (checkpoint `generation_config.json` is a model file) | **VERIFIED: CLI flag > YAML `--config` > built-in default** (vllm/utils/argparse_utils.py:371-372, 516-604; comment "cli > config > defaults" at 565-568; config args are spliced in before the CLI args at 588-592, so argparse last-wins gives the CLI the win). Env vars are separate switches except `--api-key` > `VLLM_API_KEY` (vllm/entrypoints/serve/middleware/register.py:32-33; never print either). Not audited: whether every other `VLLM_*` variable can override a flag at runtime. Confirm: `vllm serve --help=all \| grep -i -A1 config` | restart |
| **SGLang** (v1.0.0) | No settings file found: `SGLANG_USE_MLX=1` (env-only, no flag twin: environ.py:1281; apple_metal.mdx:19, 62-70) + `python -m sglang.launch_server` flags; optional YAML `--config <file>` (server_args.py:426-430) | none found | **VERIFIED (source + measured run with the real `ConfigArgumentMerger`): CLI flag > YAML `--config` > default** (server_args.py:781-787; utils/server_args_config_parser.py:94 "CLI > Config > Defaults", :120 `config_args + before_config + after_config`; YAML: `port: 1111, tp-size: 4` -> `--port 2222` on the CLI gave port 2222, tp-size 4; only boolean and single-value flags are supported in the YAML). Env vars are separate switches except `--admin-api-key` > `SGLANG_ADMIN_API_KEY` (sglang/srt/arg_groups/serving_hook.py:29-35; secret, never print). Confirm: `python3 -m sglang.launch_server --help \| grep -A1 -- --config` | restart |
| **DwarfStar (`ds4`)** (68112aa, no tags) | No config file found: flags (`--ctx`). Models `<repo>/gguf` (`DS4_GGUF_DIR`). Sessions `~/.ds4/kvcache`, chat logs `~/.ds4/chatlogs/` (download_model.sh:48; README:147-157) | none (flags per run) | n/a | restart |
| **Splash** (1.8.0) | No settings file found: flags/env. Data `~/Library/Application Support/Splash` (`SPLASH_DATA_DIR`); HF cache with pins under `refs/splash`; persistent prefix cache `~/Library/Caches/Splash/prefix-cache` (`--cache-dir`); non-persistent SSD cache in `$TMPDIR` (docs/server.md:1425-1434 @1.8.0) | none found | flags/env | restart |
| **MTPLX** (v3.0.0; keys re-checked 2026-12-11; latest v3.1.0, 2026-12-14: `mtplx/config.py` identical to v3.0.0) | `~/.mtplx/config.toml` (`MTPLX_CONFIG` names another file): `model`, `model_dir`, `model_dirs`, `profile`, `thermal_control`, `paged_kv_quantization`, `scheduler_mode`, `batching_preset`, `max_active_requests`, `prefill_chunk_tokens`, `ssd_session_cache*`, `ram_session_cache*`, `context_window`, `allow_swap`, `reasoning`, `reasoning_effort`, `precision`, `temperature`, `top_p`, `top_k`, `api_key_file`, retrieval keys incl. `retrieval_trust_remote_code` (keep unset/false) (mtplx/config.py:26, 41, 153 @v3.0.0). Models `~/.mtplx/models`; session bank `~/.mtplx/session-bank` | none found: `model` in config.toml selects one default model | a CLI flag that was passed wins over config.toml (`_apply_runtime_defaults` skips flags in `_cli_flags`, config.py:367-376) | restart |
| **uzu** (0.7.13) | No user settings file found; storage base `~/.cache/mirai` (storage/path.rs:3-5 @0.7.13). `EngineConfig` is passed by the calling app and holds key fields: never print it | none found | n/a | n/a |

#### Deriving values (engine-wide and per-model)

- **Context:** per-model, R4: `min(CTX_NATIVE, context_cap, client window, pre-YaRN length)`, rounded down to 1024. Engine-wide context is only a fallback (oMLX `sampling.max_context_window`) or a server default (Ollama `OLLAMA_CONTEXT_LENGTH`).
- **KV type:** R7 per model: 16-bit if it fits with >= 20% slack, else 8-bit, 4-bit only if 8-bit does not fit; on gibberish or loops raise precision. Engine-wide KV defaults (Ollama `OLLAMA_KV_CACHE_TYPE`) apply to every model: prefer per-model settings where they exist.
- **Sampling:** R10 per model from the card sheet. Engine-wide sampling stays at generic defaults.
- **Memory guard:** engine-wide (oMLX tier; wired limit). No per-model memory guard in oMLX.
- **TTL / pin:** per model where supported (oMLX `ttl_seconds`, `is_pinned`; LM Studio TTL; Ollama `keep_alive`), with an engine-wide fallback (oMLX `idle_timeout`, Ollama `OLLAMA_KEEP_ALIVE`).
- **Concurrency:** engine-wide (oMLX `scheduler.max_concurrent_requests`, llama.cpp `-np`, Ollama `OLLAMA_NUM_PARALLEL`), from R5.

#### How the bot writes a config (one approval per step)

0. **Freshness check** (step 0 above), both files' schemas at installed and latest versions.
1. **Back up:** `cp -p <file> <file>.$(date +%Y%m%d-%H%M%S).bak` (keep 5).
2. **Write atomically:** write `<file>.tmp` in the same folder, then `mv <file>.tmp <file>`. Prefer the engine's own API when it has one and the server is running (oMLX `POST /admin/api/global-settings`, `PUT /admin/api/models/{id}/settings`). JSON files are written whole: merge into the existing content so other models' entries and unknown keys survive.
3. **Validate:** `jq empty <file>` (JSON) / `python3 -c 'import tomllib,sys; tomllib.load(open(sys.argv[1],"rb"))' <file>` (TOML); check key names against the schema at the installed tag; show the user a masked diff.
4. **Restart or reload:** per the engine row above; ask before restarting a server in use.
5. **Health check:** `local-inference-run (Part: health-and-fixes)`; confirm the value applied (server log line or status endpoint).
6. **Roll back on failure:** restore the backup atomically, restart/reload, re-run the health check.

**Pick the engine yourself and say why in one line**; show the menu only if the user asks. Order: an engine already installed and healthy is reused; the model card's required engine wins (`local-inference-safety (Part: model-card-and-download)`); otherwise by priority. Never suggest turning off macOS memory compression.

### Choosing a lane

| Need | Engine |
|---|---|
| Long coding-agent sessions with big, shifting prompts; several models on one Mac | **oMLX** |
| Fastest single user, Python/CLI is fine | **MLX / mlx-lm** |
| Odd model, specific GGUF quant, cross-platform behavior | **llama.cpp** |
| New user, or an app expects an Ollama endpoint | **Ollama** (LM Studio for no terminal) |
| Many users at once | vLLM via **vllm-metal**, or a remote vLLM server |
| Structured generation research | **SGLang** (experimental on Mac) |
| DeepSeek V4/V4.1 or GLM 5.x on 96 GB+ | **DwarfStar (`ds4`)** |
| Model too big for one Mac, you own Thunderbolt 5 Macs | **EXO** |
| One user, one agent, maximum tok/s | **speed-head lane** (oMLX or mlx-lm with the model's own MTP head or a DFlash/DSpark drafter, concurrency 1, greedy or low temperature, KV compression off if memory allows; `uzu` only if the exact model and quant are on its list) |
| A pack whose card names mlx-serve | **mlx-serve** (its own lane, app, port and version) |

### The lanes in brief (status Oct 2026; verify against current release notes)

- **MLX / mlx-lm:** Apple's framework, Mac-only, usually fastest single stream, first to get new Mac quant formats. Basic server (no tiered cache). `--q-mode affine|mxfp4|nvfp4|mxfp8` in mlx-lm; NVFP4 often loses less quality than plain 4-bit; compare before switching.
- **llama.cpp:** GGUF, Metal native, every knob exposed, often a little slower than MLX.
- **Ollama:** easiest; GGUF managed, plus an MLX backend for supported architectures (since 0.19 preview, v0.40); check which backend ran in `ollama ps` or the log before comparing speeds. Conservative defaults.
- **vLLM:** a GPU-server engine; on a Mac only through the official **vllm-metal** plugin (MLX backend, macOS 15+, newer and less battle-tested; some features missing, e.g. `min_p`). Install via Homebrew, not plain `pip`.
- **SGLang:** Apple Silicon support is experimental and churning (`SGLANG_USE_MLX=1`, macOS 14+); pin the version, re-test after every update.
- **oMLX:** MLX server, macOS 15+, menu-bar app plus CLI, Apache-2.0. Tiered KV cache (RAM hot tier plus SSD cold tier that survives restarts, prefix reuse), continuous batching (default 8), multi-model serving (pin, TTL, LRU eviction), OpenAI `/v1` plus Anthropic `/v1/messages` plus Responses, one-click harness launchers, memory guard tiers, MTP and DFlash (mutually exclusive). Vendor TTFT claims are to be measured, not quoted.
- **DwarfStar (`ds4`):** hand-tuned C engine for a few big models; only its own tested GGUF layouts; needs Xcode command-line tools to build; aggressive quants (Q2 on the biggest), so check quality.
- **EXO:** clusters Macs. RDMA over Thunderbolt 5 (`jaccl`) needs macOS 26.2+, a TB5 Mac, `rdma_ctl enable` once from Recovery, every device cabled to every other, identical macOS versions. Ring over Ethernet/TCP works but mostly just fits a bigger model. Vendor claims of ~1.8x on 2 and ~3.2x on 4 devices are claims.
- **Speed-head candidates:** all gains are vendor- or self-reported on different quants, prompts and thermal states, so they are not comparable. Reproduce on this Mac with `local-inference-run (Part: benchmarks)`. Gains depend on workload (code and math accept best), and speculation can fall back in batched paths.
- **LM Studio:** GUI over llama.cpp and MLX, `lms` CLI; the zero-touch flow prefers a CLI engine so the bot can configure it.
- **M5-generation chips:** GPU Neural Accelerators mainly speed up prefill (TTFT), not decode.

### Install and run (CLI only; reuse what is installed)

```bash
pip install mlx-lm            # or: uv tool install mlx-lm
mlx_lm.server --model mlx-community/<model>-4bit --port 8080
brew install llama.cpp && llama-server -m ./model-Q4_K_M.gguf -ngl 99 -c 16384 -fa on --port 8080   # llama-bench for prefill+decode
brew install ollama && ollama run <model>:<tag>
brew tap jundot/omlx https://github.com/jundot/omlx && brew install jundot/omlx/omlx
omlx serve --model-dir ~/models --paged-ssd-cache-dir ~/.omlx/cache --max-concurrent-requests 8   # or omlx start|stop|restart; concurrency 1 for the speed-head lane
brew tap vllm-project/vllm-metal https://github.com/vllm-project/vllm-metal && brew install vllm-project/vllm-metal/vllm-metal && vllm serve mlx-community/<model>-4bit
SGLANG_USE_MLX=1 python -m sglang.launch_server --model-path mlx-community/<model>-4bit --disable-cuda-graph   # experimental
git clone https://github.com/antirez/ds4 && cd ds4 && make && ./download_model.sh <target> && ./ds4-server --ctx 32768   # :8000
git clone https://github.com/exo-explore/exo && cd exo/dashboard && npm install && npm run build && cd .. && uv sync --extra mlx && uv run exo   # :52415
```

**mlx-serve:** use the official release tarball pinned to a version (this pack family needs v26.8.11 or later), verify its sha256, unpack under `~/.local/opt/<name>-<version>/`, and start it from a small launcher with a flat config file; never autostart. It **binds 0.0.0.0 by default**, so always pass `--host 127.0.0.1` (its `--api-key` does not protect localhost clients). Pass `--ctx-size`, `--reasoning-budget 2048`, the card's sampling flags, `--prefix-cache-mem` large enough for the longest cached prompt, and `--metrics`; MTP is opt-in for such packs (`--mtp`) unless the installed `--help` says otherwise. If the engine's app is quit by AppleScript it shows a confirmation dialog; SIGTERM to the app process stops the app and its server cleanly. Other engines' default ports are in the table below.

### Detection catalog (inference providers; ports are README defaults, the real port is whatever `lsof` shows)

OA = OpenAI-compatible, AN = Anthropic Messages, RS = Responses API. Always probe shapes (`local-inference-run (Part: harnesses)`). Mark anything not confirmed on a Mac as "probably this" and confirm with the user.

| Engine | Detect | Data / config | Port | APIs and notes |
|---|---|---|---|---|
| oMLX | `/Applications/oMLX.app`; `~/.omlx/bin/omlx` (off PATH possible); `omlx launch list` | `~/.omlx/` (`settings.json`, per-model JSON, `models/`, `cache/`, `logs/server.log`); inventory = `GET /v1/models` and `GET /api/status` | 8000 | OA+AN+RS; `omlx launch <tool>` wires harnesses |
| mlx-lm / mlx-vlm | `command -v mlx_lm.server mlx_vlm.server`; `uv tool list` | HF cache `~/.cache/huggingface/hub` | 8080 | OA; Mac-only |
| llama.cpp | `command -v llama-server`; brew `llama.cpp` | `~/Library/Caches/llama.cpp` or user GGUF folders | 8080 | OA |
| Ollama | `command -v ollama`; `/Applications/Ollama.app` | `~/.ollama` | 11434 | OA (`/v1`) and native |
| LM Studio | `/Applications/LM Studio.app`; `~/.lmstudio/bin/lms` | `~/.lmstudio` | 1234 | OA |
| mlx-serve | `command -v mlx-serve`; MLX-Serve app; brew cask | `~/.mlx-serve/models/<org>/<repo>` | 11234 | OA+AN+Ollama-style |
| Jan / Osaurus / Atomic Chat | app bundles | app support dirs | 1337 (shared, confirm which listens) | OA; Osaurus also AN (`/anthropic/v1/messages`) |
| EXO | `command -v exo` or cloned folder | `~/.exo/models` | 52415 | OA, AN, RS, Ollama API |
| vllm-metal | `command -v vllm` | HF cache | 8000 | OA; experimental |
| SGLang | pip `sglang` | HF cache | 30000 | experimental |
| DwarfStar | `ds4-server` in a cloned `antirez/ds4` | its folder and GGUFs | 8000 | only its own GGUFs |
| Rapid-MLX, vllm-mlx, mlx-omni-server, mlx-openai-server, mlxcel, SwiftLM | brew/pip/`command -v` by name | HF cache or own dir | 8000-8009 / 8000 / 10240 / 8000 / 8080 / 5413 | OA (+AN for the first three, per READMEs) |
| koboldcpp, LocalAI, text-generation-webui, llamafile, GPT4All, Msty, Docker Model Runner (12434), LiteLLM (4000) | app, binary or `pip` by name | own dirs | 5001 / 8080 / 5000 / 8080 / 4891 / app / 12434 / 4000 | OA; **LiteLLM is a gateway, not an engine**: it lets Responses-only or Anthropic-only clients reach a Chat-Completions-only engine and adds a moving part |
| Mirai `uzu`, mistral.rs, MLC LLM, candle-vllm, Foundry Local, Shimmy (11435) | by name | n/a | unverified | long tail; vendor-claimed speeds only |

Not applicable on a Mac (recognize and skip): ExLlamaV2/V3, TensorRT-LLM, NVIDIA Dynamo, LMDeploy, LoRAX, KServe, Text Generation Inference, FastFlowLM, Intel llm-scaler, vllm-gfx906, Android-only servers. New engines are added to this catalog only after the bot has seen the project's repo or README.

### Per-engine files the bot manages (flat, readable, backed up)

| Engine | Download weights | Per-model settings | Engine-wide settings |
|---|---|---|---|
| Ollama | `ollama pull <model>:<tag>` or a GGUF via `FROM` | a Modelfile per model, built with `ollama create <name>-tuned -f Modelfile` | an env file applied with `launchctl setenv NAME value` for the app (then quit and reopen it), or exported in the same shell as `ollama serve` |
| mlx-lm | `hf download <repo> --revision <sha>` | per-model YAML (sampling, context, draft model) | serve launch script (host, port, default model) |
| llama.cpp | `hf download <repo> <file.gguf>` or `llama-server -hf <repo>` | per-model launch preset | shared launch script or launch agent |
| oMLX | `hf download` into its model folder, or the admin UI/API | per-model JSON | `settings.json` (see `local-inference-setup (Part: engines-and-settings)`) |
| DwarfStar | its own download script | command-line flags per README | launch script |
| LM Studio | `lms get <model>` | per-model preset | `lms server start`, port, auto-load |

Ollama Modelfile keys: `FROM`, `PARAMETER num_ctx|temperature|top_p|top_k|min_p|repeat_penalty|num_predict`, `SYSTEM`. Ollama server env: `OLLAMA_FLASH_ATTENTION=1`, `OLLAMA_KV_CACHE_TYPE=q8_0`, `OLLAMA_CONTEXT_LENGTH`, `OLLAMA_KEEP_ALIVE=30m`, `OLLAMA_MAX_LOADED_MODELS=1`, `OLLAMA_NUM_PARALLEL=1`, `OLLAMA_HOST=127.0.0.1:11434` (0.0.0.0 only to serve a LAN the user named), `OLLAMA_MODELS`. Setting `launchctl getenv` for those non-secret names is allowlisted; never other names.

### Engine settings: oMLX reference and cross-engine names

Never guess a value: each is **read** (card sheet, machine), **computed** (memory formulas and rules R1-R23 in `local-inference-setup (Part: setup-and-sizing)`) or a **labeled default**. Classes: **C** critical, **D** derived, **S** safe default (leave alone without a measured reason), **X** situational, **N** not performance (identity, security, integrations). Settings names come from oMLX 0.7.x source; anything unconfirmed is *(unverified)*.

### oMLX engine-wide (`settings.json`)

| Setting | Class | Rule |
|---|---|---|
| `iogpu.wired_limit_mb` (system key, not in the file) | C | `RAM_MB - clamp(RAM/8, 8, 16 GiB)` only if weights + KV exceed the default cap; needs `sudo`; re-applied at engine start |
| `memory.memory_guard_tier` | C | `safe` if heavy apps stay open or "leave memory free"; `balanced` default for a daily-driver laptop; `aggressive` only for a dedicated inference Mac or when the set cannot fit otherwise (it lets macOS compress up to half of other apps' memory). `custom` + `memory_guard_custom_ceiling_gb` pins a ceiling |
| `memory.prefill_memory_guard` | C | always `true` |
| `memory.soft_threshold`/`hard_threshold` | D | leave `0.85/0.95`: those two values mean "use the tier's own watermarks"; any other value overrides every tier |
| `scheduler.max_concurrent_requests` | C/D | `min(real parallel clients, concurrent_seqs(ctx))`, never above 8 unless measured; speed-head lane = 1 |
| `scheduler.chunked_prefill` | X | `true` when concurrency > 1 or prompts are long; `false` for single-stream speed |
| `scheduler.prefill_priority` | X | `context` (default) for long-context work |
| `cache.enabled` | C | `true` for agentic or coding use (prefix reuse is the main speedup) |
| `cache.ssd_cache_dir` | C | fast internal SSD with most free space (`null` = `~/.omlx/cache`); never a slow external drive |
| `cache.ssd_cache_max_size` | D | `"auto"` is half of free space + cache and can eat a nearly full disk. Use `min(auto, free - max(100 GB, 15% of disk))` and at least `3 x ctx x kv_per_token` for the largest model |
| `cache.hot_cache_max_size` | D | `"0"` = off. Else `min(20% of RAM, free_for_kv - KV of running sequences)`; `"0"` if under ~8 GB; `"auto"` is not valid |
| `cache.hot_cache_write_through` | X | `true` only with a hot cache and frequent restarts/evictions |
| `sampling.max_context_window` (32768), `max_context_window_policy`, global `max_tokens/temperature/top_p/top_k/repetition_penalty` | S/D | fallbacks only; per-model values win; keep generic `1.0 / 0.95 / 0 / 1.0` |
| `server.host`, `port`, `cors_origins`, `server_aliases` | N | `127.0.0.1` unless LAN was asked for; narrow `cors_origins` from `*` if a browser app uses it |
| `auth.api_key`, `secret_key`, `sub_keys` | N | strong random key whenever the server leaves loopback; rotate any key pasted into chat or a log |
| `model.model_dirs`, `model_fallback`, `hide_helper_models` | N | directories holding weights; `model_fallback` false |
| `claude_code`, `integrations.*`, `mcp`, `network`, `huggingface`, `ui`, `usage`, `idle_timeout` | N | integration wiring: tier-to-model mapping from the user's priorities; each role's model must satisfy R3 co-residency |
| other `S` items | S | burst decode mode, keepalives, upload limits, log level, retention, `prefill_safe_zone_ratio` 0.80, `prefill_min_chunk_tokens` 32, GDN snapshot/sidecar settings (`auto`, `512MB`, `fp32`), `decode_fairness` true, `embedding_batch_size` 32, `initial_cache_blocks` 256, `ane_compile_cache` false |

### oMLX per-model JSON

| Setting | Class | Rule |
|---|---|---|
| `max_context_window` | C/D | an **admission cap** (longer prompts rejected), not an allocation: `min(CTX_NATIVE, context_cap for planned concurrency, longest window the client sends)`; with YaRN cap at `original_max_position_embeddings` unless more is needed |
| `max_tokens` | D | non-thinking: 2x the longest expected answer (>= 2048 for code); thinking: budget + answer allowance and never capped below it |
| `temperature top_p top_k min_p repetition_penalty presence_penalty` | C | from the card sheet (R10) |
| `force_sampling` | X | `true` pins temperature/top_p/top_k so clients cannot override; only when a client sends bad values |
| `enable_thinking`, `thinking_budget_enabled`, `thinking_budget_tokens`, `reasoning_parser`, `preserve_thinking` | C | R11 |
| `turboquant_kv_enabled/scheme/bits` | D | R7; schemes `turboquant`, `affine4`, `affine8`; a format change reloads the engine and invalidates cached prefixes |
| `turboquant_skip_last` | S | `true` |
| `mtp_enabled`, `mtp_adaptive_max_depth`, `mtp_fixed_depth` | D | R12 |
| `dflash_enabled` + `dflash_*` | X | only when a drafter exists for that exact model; exclusive with MTP |
| `specprefill_*` | X | experimental, lossy sparse prefill for MoE; off for code-exactness; only for very long prompts where measured TTFT is the bottleneck |
| `qwen35_ane_prefill_*`, `qwen35_oq_a8_enabled` | X | off by default; enable only if the engine's benchmark (`/admin/api/bench/ane-tune`) beats GPU prefill on this chip; `oq_a8` is M5+ only, prefill-only, changes numerics, exclusive with ANE prefill |
| `moe_expert_offload_*`, `qwen4_ple_ssd_offload`, `deepseek_v41_engram_ssd_offload` | X | only when `resident_weights > usable`; trades decode speed for fit (PLE-on-SSD is about 2.5x slower) |
| `activation_fp16_enabled` | X | M1/M2 (no native bf16) |
| `ttl_seconds` | D | `max(typical gap between uses, 5 x reload time)`, reload ~ weights / SSD read speed (3-6 GB/s internal, measure) |
| `is_pinned` | D | pin only models that satisfy R3 together; pinned models are never evicted, so loading another can fail |
| `max_tool_result_tokens` | D | heuristic `CTX/16` to `CTX/32` |
| `model_alias`, `is_default`, `is_hidden`, `model_type_override`, `chat_template_kwargs`, `forced_ct_kwargs` | N | naming and routing; `chat_template_kwargs` (for example `{"enable_thinking": false}`) only for knobs the template reads |

### Writing and applying

0. **Freshness check (step 0 of the config map above):** before any config write, look up the engine's latest release tag and changelog, README/docs and config schema at the installed and latest versions; follow the live source if it disagrees with this Part and tell the user what changed. If an older section below cites an earlier engine version, the step 0 result wins.
1. Compute values and write flat files with a header note of the inputs (RAM, wired limit, model repo id and revision).
2. Back up first (`<name>.<timestamp>.bak`, keep 5). With the server running prefer the admin API (`POST /admin/api/global-settings` returns `runtime_applied`; `PUT /admin/api/models/{id}/settings`); edit `settings.json` directly only with the server stopped. Keys are read silently from config, never printed.
3. KV format, ANE and MTP/DFlash changes need an unload and reload: tell the user and ask before restarting a server in use.
4. Validate, run the health check and benchmark, then record as known-good.
5. Cross-check against the engine: `GET /admin/api/hf/recommendations` and `/admin/api/models/{id}/settings/optimal`; if the bot's number and the engine's differ by more than ~10%, trust the engine and log why.

### Setting names across engines

| Concept | oMLX | mlx-lm server | llama-server | Ollama | LM Studio |
|---|---|---|---|---|---|
| Context | `max_context_window` | `--max-kv-size` (rotating cache: caps memory by overwriting old tokens, keeps the first 4; not a native-context setting) | `-c` | `num_ctx` / `OLLAMA_CONTEXT_LENGTH` | Context Length |
| Max output | `max_tokens` | `--max-tokens` | `-n` | `num_predict` | Response limit |
| Sampling | same names | `--temp --top-p --top-k --min-p` | same | `temperature top_p top_k min_p` | preset |
| Repetition / presence | `repetition_penalty`, `presence_penalty` | per-request (verify `--help`) | `--repeat-penalty --presence-penalty` | `repeat_penalty`, `presence_penalty` | preset |
| KV quantization | `turboquant_kv_*` | `--kv-bits --kv-group-size --quantized-kv-start` (setting `--kv-bits` turns off server batching) | `--cache-type-k/-v` (quantized V needs flash attention; on Metal K and V must be the same type) | `OLLAMA_KV_CACHE_TYPE` + `OLLAMA_FLASH_ATTENTION=1` | K/V quantization |
| Concurrency | `max_concurrent_requests` | `--decode-concurrency --prompt-concurrency` | `-np` | `OLLAMA_NUM_PARALLEL` | max concurrent predictions |
| Prefix cache | paged RAM + SSD | `--prompt-cache-size --prompt-cache-bytes` | `--cache-reuse` | automatic | automatic |
| Prefill chunk | `chunked_prefill` | `--prefill-step-size` | `-b` / `-ub` | `num_batch` | evaluation batch size |
| Keep loaded | `is_pinned`, `ttl_seconds` | one model per server | n/a | `OLLAMA_KEEP_ALIVE`, `OLLAMA_MAX_LOADED_MODELS` | auto-evict / TTL |
| Speculative | `mtp_*`, `dflash_*`, `specprefill_*` | `--draft-model --num-draft-tokens` | `--model-draft --draft-max` | n/a | draft model |
| Memory / GPU | `memory_guard_tier` + wired limit | wired limit | `-ngl 99` + wired limit | wired limit | loading guardrails |

mlx-lm names were checked against its server source; the others come from public docs: confirm with `--help` or the settings UI before writing. DwarfStar, EXO and speed-head candidates follow each project's own docs, under the same flat-file, backup and benchmark discipline. There is no `gpu_memory_utilization` on a Mac: the equivalents are the wired limit and the oMLX guard tier. Do not invent other memory knobs.

### KV cache quantization per engine (verified Dec 2026: mlx-lm 0.32.2, mlx-vlm 0.8.4, llama.cpp master)

Lesson source: a viral NVIDIA post (sudoingX, Qwen3.6-27B at 262k on 24 GB with q4_0 K+V). The memory math held; its speed claims ("q8 KV 3x slower", "q4 flat 40 tok/s") had no benchmark and do not transfer to Macs. Take the method, not the numbers or the flags.

- **mlx-lm:** `--kv-bits 8|4 --kv-group-size 64 --quantized-kv-start 5000` (generate, cache_prompt, server). Only the full-attention `KVCache` entries are quantized on hybrids. Attention on a quantized cache is not fused and holds a `prefill_step_size x context` score matrix, so lower `--prefill-step-size` at long context. With `--kv-bits` set, `mlx_lm.server` serves one request at a time (source: `mlx_lm/SERVER.md`).
- **mlx-vlm:** `--kv-bits N` (float), `--kv-quant-scheme uniform|turboquant`, `--kv-key-bits`, `--kv-value-bits`, `--kv-key-scheme`, `--kv-value-scheme`, `--kv-group-size`, `--quantized-kv-start` (default 5000), `--max-kv-size`; server concurrency `--max-num-seqs`. Fractional bits (e.g. 3.5) turn on TurboQuant; the README measures it slower than unquantized at 20k context (faster only at 512k+). Mixed schemes dequantize every step, are slower and fail under continuous batching. The last full-attention layer stays unquantized.
- **llama.cpp on Metal (only when the author ships GGUF):** `-ctk/-ctv` default f16; quantized V requires flash attention (`-fa` auto switches on). The Metal FA kernel supports q4_0/q4_1/q5_0/q5_1/q8_0 KV only when K and V are the same type, so mixed K/V falls off Metal. No primary Metal benchmark of the slowdown exists: measure it.
- **Quality is model-specific.** One test (llama.cpp discussion #23470) found q4_0 K+V changed 2/500 answers on Qwen3.6-27B but 375/500 on Qwen2.5-7B. Which of K or V is more sensitive differs by model and engine (llama.cpp PR #7412 says K; mlx-vlm gives V the extra bit for Qwen3.5). Never assume; run the quality mini-eval for each KV setting.

- **Gibberish or loops: KV precision goes UP, not down.** Unsloth's Qwen3.6 guide (https://unsloth.ai/docs/models/qwen3.6): "If you're getting gibberish, your context length might be set too low. Or try using `--cache-type-k bf16 --cache-type-v bf16`." Treat that as the model-author/quantizer default for Qwen3.6 on llama.cpp. Community reports differ (some see 8-bit KV fine, others fewer loops after leaving bf16), so debugging order is: fix the chat template and sampling per the card first, then raise KV to 16-bit, then compare 8-bit with the quality mini-eval. Never answer loops by dropping KV to 4-bit. On MLX (VERIFIED, mlx-lm v0.32.2 source plus a measured run on the box with mlx 0.32.5): with no `--kv-bits` the cache is unquantized and its dtype equals the dtype of the K/V projection output, which is the checkpoint's stored weight (or, for quantized checkpoints, scales) dtype: `KVCache.update_and_fetch` allocates with `keys.dtype`/`values.dtype` (models/cache.py:355-356; same pattern at 494-495, 756-757, 918-919, 1193-1194). Loading never reads `torch_dtype` (it appears only at convert time, convert.py:131-141). Measured with a tiny random llama saved as fp32, fp16, bf16 and as 4-bit: cache dtypes float32, float16, bfloat16, bfloat16 (a quantized cache holds `[uint32, bf16, bf16]`). So there is no dtype flag; a bf16 or fp16 checkpoint gives a 16-bit cache. Check a checkpoint without loading it (read-only): `python3 -c "import json,struct,sys;f=open(sys.argv[1],'rb');n=struct.unpack('<Q',f.read(8))[0];print(sorted({v['dtype'] for k,v in json.loads(f.read(n)).items() if k!='__metadata__'}))" <shard>.safetensors`.
- **Is quantized KV per model? (VERIFIED 2026-12-10.)** **mlx-lm:** no. `--kv-bits` (default None), `--kv-group-size` (64), `--quantized-kv-start` (5000) are CLI-global (generate.py:49, 200-216; server.py:2054-2072, 768-773, 1111-1113); the server has no per-request or per-model KV field, and `--kv-bits` turns batching off. `maybe_quantize_kv_cache` (generate.py:305-310) calls `to_quantized` on each plain `KVCache`; `RotatingKVCache.to_quantized` raises `NotImplementedError` (cache.py:553-554, measured), so test sliding-window models before promising a quantized KV; `ArraysCache` entries are skipped. **mlx-vlm v0.8.4:** its own cache classes (models/cache.py); `--kv-bits` is a float, plus `--kv-key-bits`, `--kv-value-bits`, `--kv-quant-scheme` (server/cli.py:226-263, 460-475); server-wide, patchable live with `PATCH /v1/settings` (server/app.py:1580-1612, runtime_config.py KNOBS). **oMLX v0.8.6rc1:** yes, per model, in `~/.omlx/model_settings.json` (shape `{"version":3,"models":{"<id>":{...}}}`, model_settings.py:807, 1015-1030): `turboquant_kv_enabled`, `turboquant_kv_scheme` = `turboquant`|`affine4`|`affine8`, `turboquant_kv_bits` (affine4 = 4, affine8 = 8), `turboquant_skip_last` (model_settings.py:183-194, 545-548); a format change takes effect after an engine reload (docs/affine8.md). There is no KV dtype key. **LM Studio MLX engine:** the same trio as `llm.load.mlx.kvCacheQuantization` `{enabled,bits,groupSize,quantizedStart}` (schema.ts:588-590). Read-only check of oMLX: `python3 -c "import json,os;d=json.load(open(os.path.expanduser('~/.omlx/model_settings.json')));[print(k,{x:v for x,v in m.items() if x.startswith('turboquant')}) for k,m in d['models'].items()]"`.
- **Speed at filled context:** a "flat tok/s from 4k to 262k" claim is only true if measured with the context actually filled. Always run the ladder with real prompts of that length; decode speed is reported per rung, never extrapolated from an empty context.

### mlx-serve: merged speedups vs tagged releases (verified Dec 10, 2026)

- **A merged PR is not a shipped release.** Before claiming a speedup is "in mlx-serve", compare the PR's merge commit with the latest release tag (GitHub compare base=<tag> head=<merge sha>; status "ahead" means the release lacks it). Example: PR #1510 (Inkling 2 Mini NAX quantized-KV verify attention) merged 2026-12-07 as 76250c0; latest release v26.12.2 (2026-12-05) does not contain it, so the only path is a source build pinned to a main commit that contains the merge.
- **Source build (docs/building.md at the pinned commit):** macOS 26.2+, Xcode 26.2+ with the Metal Toolchain (`xcodebuild -downloadComponent MetalToolchain` if `xcrun -sdk macosx metal --version` fails), `brew bundle install --file=Brewfile`, `git submodule update --init`, `./scripts/fetch-zig.sh` (Zig 0.17 into .zig-toolchain/), `./scripts/fetch-llama.sh && ./scripts/build-mlx.sh`, `zig build -Doptimize=ReleaseFast` (Debug is 2-4x slower). Brew bottles of mlx omit NAX kernels; the repo's pinned submodule build includes them.
- **Flags (docs/cli.md):** `--host` defaults to 0.0.0.0 (always pass 127.0.0.1); `--kv-quant {off,4,8}` default off (docs: about -10% decode at 2-4K, saves 2x/4x KV RAM); `--kv-attn-mode {auto,dense,fused}` default auto; `--max-concurrent` default 1 (queue sizing; concurrent requests batch-decode either way); `--timeout` default 300 s stall timeout; `--warmup-full` compiles kernels before ready (recommended for benchmarks); `--reasoning-budget` default -1; `--no-drafter` disables a checkpoint's bundled `drafter/`.
- **NAX-gated kernels are M5-class only.** #1510's kernels and its auto crossover engage only on NAX GPUs and only at `--kv-quant 4|8`; M1-M4 are unchanged. Confirm engagement by the server log line `[kv-attn] inkling2 decode_quant_split_nax engaged`. Conversely the mlx-serve "spin one P-core" decode boost (PR #1549) helped the M5 Ultra but showed no gain on an M5 Max per its author: always check which chip a claimed speedup was measured on.
- **Inkling 2 Mini KV math (looped model):** every loop visit has its own cache entry (src/plugins/inkling2/AGENTS.md). From config.json: 24 layers, layers 6-17 run 3 passes = 48 visits; 4 global layers (5, 11, 17, 23) = 8 global visits; 8 KV heads x 128 dim -> 32 KiB/token bf16, about 32 GiB at 1M; 40 sliding visits x window 1024 add about 0.16 GiB. Counting layers instead of visits undercounts KV by 2x. Recommended pack: ddalcu/Inkling-2-Mini-MLX-8bit (19.7 GB incl. mtp.safetensors and DFlash2 drafter/). Reasoning control is `reasoning_effort` in the chat template (none 0.0, minimal 0.1, low 0.2, medium 0.7, high 0.9, xhigh/max 0.99; default 0.9 when unset); no card publishes sampling, generation_config says temperature 1.0.
- **Author's bench tool:** mlx-serve numbers come from llmprobe (github.com/ddalcu/llmprobe) via tests/bench.sh: warm-up discarded, median of three.
- **mlx-serve v26.12.3 to v26.12.6 (checked 2026-12-19 from release notes and docs/cli.md):** v26.12.4 retired the ds4 engine path: DeepSeek-V4-Flash runs on native MLX, GGUF files use llama.cpp by default or MLX with `--mlx-gguf`; remove `--engine ds4`, `--ssd-streaming` and `--no-ds4-mtp` from older launch commands (`--ssd-streaming` is gone from src/main.zig and docs/cli.md @v26.12.6). It also retired native support for Hunyuan 3, MiMo-V2.6-Flash, Kolibri-1, Inkling Small, Laya and Kev, and added `--strict-model-ids` (404 for an unknown model; by default the server still answers with the default model). v26.12.5 added `stream_experts` (DeepSeek-V4.1 experts kept on SSD) and `--glp`/`--glp-alpha` steering. v26.12.6 fixed NemoChonk running out of memory on its first long prompt (#1863). New CLI flags v26.12.2 -> v26.12.6: `--glp`, `--glp-alpha`, `--ple-gpu`, `--no-ple-gpu`, `--qwen4-w8a8`, `--strict-model-ids`, `--thinking-temp`; `--version` still works (src/main.zig:871 @v26.12.6) and the default host is still `0.0.0.0`. Source: https://github.com/ddalcu/mlx-serve/releases

### MTPLX v3.0.0 (verified Dec 11, 2026 from source at tag v3.0.0 = 18332ba; latest is v3.1.0, checked 2026-12-19)

- **Release, not PR:** v3.0.0 is tagged and published (GitHub release with per-wheel sha256 + `SHA256SUMS`, PyPI, Homebrew formula pinned to the same wheel hashes). Before claiming a feature, compare `v3.0.0...main` (`ahead_by`, commit list) to see whether anything after the tag matters.
- **MLX-family:** the wheel pins `mlx==0.32.2` and `mlx-lm>=0.31,<0.32` (PyPI `requires_dist`); V3 runs draft/verify/commit rounds in compiled Metal. Packs are MTPLX-specific (`library_name: mtplx`, `mtplx_runtime.json`, `mtp.safetensors`, `ngram-table.safetensors`); do not assume oMLX or mlx-lm loads them.
- **Defaults (mtplx/cli.py `serve`/`start`):** `--host 127.0.0.1` (0.0.0.0 requires an API key), `--port 8000`, `--memory-limit` 75% of RAM, `--speculation auto` (DFlash2 block drafter, lossless, on supported MoE flagships with enough RAM; native MTP otherwise; `mtp|block-drafter|off`), `--ngram-table ssd` (`auto|gpu` opt-in), `--kv-quant off` (`q8|q4`), `--precision quality`, `--s-mode` off (opt-in lossy: 8-bit older KV pages and activations, wider verify; immutable per server lifetime), `--reasoning-effort auto`, sampler fallback `--temperature 0.6 --top-p 0.95 --top-k 20`.
- **Trap: engine sampler fallback vs pack sampler.** The CLI fallback temperature (0.6) differs from the sampler written in a pack's `mtplx_runtime.json` and the base card (Qwen 4 thinking: 1.0 / 0.95 / 20). Which one a request without sampler fields gets is a measured fact, not an assumption: read `mtplx serve ... --dry-run --json` and the response `mtplx_stats`, and pass the card sampler explicitly in the optimized arm. General rule for every engine: a CLI default is not the card's value.
- **Trap: auto-fetched sidecars escape pinning.** v3 fetches a matching block drafter automatically. Record the drafter repo and revision (`mtplx models --install-drafter`, `/health`), hash it, then run with `--offline` so nothing changes between benchmark arms.
- **Pack contents to check:** Qwen 4 packs ship `.py` files (tokenizer/processor/detector) beside safetensors and a `tiktoken.model`. Confirm the engine never imports them (grep the installed package for `trust_remote_code`/`exec`, `mtplx inspect`); never pass `--unsafe-force-unverified`.
- **Reasoning:** Qwen 4 effort ladder is `off|low|high|xhigh`, default `high`; MTPLX maps `medium` to `high` and OpenAI off-ish values to the lowest level (mtplx/reasoning_effort.py). Disable thinking with `reasoning: off` or `chat_template_kwargs.enable_thinking=false`.
- **Benchmark surface (docs/benchmarking.md):** every response carries `mtplx_stats` (`prefill_tok_s`, `decode_tok_s`, `ttft_s`, `peak_memory_bytes`, `cached_tokens`, `effective_max_tokens`, accepted/drafted by depth). For cold rows POST `/admin/cache/clear` (also resets the peak watermark) and salt each prompt. Over-long prompts return HTTP 400 `context_length_exceeded`.
- **Pack choice:** `mtplx/model_catalog.py` ranks packs per memory tier and chip generation; read it instead of guessing which pack the engine recommends. Vendor speeds on laptops can be thermal-limited: an 8-bit pack's short-run and sustained numbers can differ by ~40%, so always run the sustained-decode test.
- **KV math for Qwen 4 35B-A3B-style hybrids:** count only `full_attention` entries in `text_config.layer_types` (10 of 40 here), times `num_key_value_heads` x `head_dim` x 2 (K+V) x 2 bytes = 20 KiB/token bf16. Linear-attention (GDN) layers hold a constant state; sparse-attention indexer and MTP layer add a little (INFERRED: confirm with measured `peak_memory_bytes`).
- **MTPLX v3.0.1 and v3.1.0 (checked 2026-12-19):** PyPI latest is 3.1.0 (2026-12-14). `mtplx/config.py` is byte-identical at v3.0.0 and v3.1.0, and the checked serve defaults are unchanged at v3.1.0 (`--host 127.0.0.1`, `--port 8000`, `--memory-limit` default 75% RAM, `--speculation auto`, `--ngram-table ssd`, `--reasoning-effort auto`, sampler fallback 0.6 / 0.95 / 20). The wheel still pins `mlx==0.32.2` and `mlx-lm>=0.31,<0.32` (pyproject.toml @v3.1.0). New CLI flags v3.0.0 -> v3.1.0: `--no-chat-model` (serve retrieval models only) and `--repair-file REL_PATH` (with `--update REPO`, force re-download and atomic replacement). 3.1.0 turns on a strict vision preflight by default, and the existing Inkling 2 Mini Bare Speed and Optimized Speed packs were updated in place (names and sampling defaults unchanged; run `mtplx models --update`). Source: https://github.com/youssofal/MTPLX/releases/tag/v3.1.0

### Field lesson (2026-12-12): new architecture support that only exists in a dev commit or fork
- **Check PyPI and the upstream tree first, then the build the author used.** For Inkling 2 Mini Base (`model_type: inkling2_loop`) the newest mlx-lm on PyPI was 0.32.2 with no support, upstream `main` had no `mlx_lm/models/inkling2/`, and the upstream PR (ml-explore/mlx-lm#2086) was still an open draft. The author's card named `mlx-lm 0.32.3.dev28+ge2b5bbd3b`. The `+g<sha>` suffix is the git commit to pin.
- **GitHub's API resolves fork-network commits under the upstream repo.** `getCommit ml-explore/mlx-lm e2b5bbd3b` succeeded even though the commit lives only on a contributor's fork (jundot/mlx-lm) and is not on upstream main or in the PR's commit list. Before you write an install line, confirm which repo actually holds the commit (`getCommit` on the fork), and install from that repo: `pip install "git+https://github.com/<fork>/mlx-lm@<full-sha>"`. Label it "unreleased dev commit, PR #N open" and never call it a release.
- **Verify support in the source at that commit, not in the PR title.** Check that `mlx_lm/utils.py` `MODEL_REMAPPING` maps the card's `model_type` (here `inkling2_loop` → `inkling2`), that the model config reads the new fields (`loop_config`), and, for a raw-completion base model, that `server.py` routes `/v1/completions` and defaults `--host` to 127.0.0.1.
- **mlx-lm layout changed (PR #2082, Nov 21 2026; verified at main bd0c171, Dec 16 2026):** architectures now live in package folders `mlx_lm/models/<pkg>/` (`__init__.py`, `config.py`, `model.py`, …), and the type lookup moved to `mlx_lm/models/__init__.py`: `model_package(config)` = `MODEL_ARCHITECTURE_REMAPPING[(model_type, architecture)]`, else `MODEL_REMAPPING.get(lookup_name(model_type), …)`; `utils._get_classes` calls `MODELS.load(model_package(config))`. To verify support, check that the folder `mlx_lm/models/<model_package result>/` exists at the pinned commit (the old `mlx_lm/models/<name>.py` raw URL now 404s even for supported models).
- **Check every MLX folder's own `config.json` `model_type`, not the sibling repo's tag.** Example (2026-12-17): `joshuaswarren/SelfForge-35B` @ 64f1593d folder `SelfForge-35B-gen4-MLX-4bit` says `model_type: qwen4_moe`, while the gen-3.2 sibling `SelfForge-35B-MLX-4bit` says `qwen4_exp`. mlx-lm main bd0c171 has only `qwen4_exp/` and no `qwen4_moe` remap, so the same author's "install mlx-lm from git main" can fail for one folder and work for the other. Treat a mismatch as UNVERIFIED until a plain load test runs; never patch the author's files silently (a local copy with an edited `model_type` is a labeled experiment, done after the user says yes).
- **Check packaged engines too.** oMLX v0.8.5 (a stable tag) registered `{"inkling2", "inkling2_loop"}` in `omlx/patches/inkling2/__init__.py`, but its loader is written for the official checkpoint layout (`model.llm.*`). A community mlx_lm.convert output (`model.language_model.*`, mixed NVFP4 plus affine per-module quantization) stays UNVERIFIED there until you load-test it.
- **mlx_lm.convert on an NVFP4-expert checkpoint keeps the experts in NVFP4** and only requantizes the non-expert modules. A build named "8-bit" can still have 4-bit experts, so read the `quantization` block in config.json before you describe its precision.
- **mlx-lm server default temperature is 0.0** (`--temp` default, used when a request omits `temperature`), so a harness that sends no temperature gets greedy decoding. Card sampling has to go into each request.

### Field lesson (2026-12-13): partial-edit community packs and SSD-streaming engines
- When a community pack edits only part of a stock quant pack (e.g. an uncensor edit carried into a few trunk matrices), read the card's sha256 audit of which files differ from stock, and verify every file against the Hugging Face LFS sha256 at the pinned revision.
- Never run the engine's pull/repair/verify-and-fix command on that folder (for Sushi, `sushi pull` restores the edited files to stock and silently undoes the edit).
- If the pack ships no generation_config.json, pass the card's sampling settings at launch AND in every request; record the server's no-temperature fallback as UNVERIFIED until a logged request proves it.
- Sushi (mlx-serve fork, v1.9.3) on 128 GB Macs: raise iogpu.wired_limit_mb, vm.global_user_wire_limit and vm.user_wire_limit together (stamp and restore originals); it refuses --kv-quant on DeepSeek-V4.1; serve with --host 127.0.0.1 --no-update-check.

### Field lesson (2026-12-15): adapter-only releases and author-built engines (Psionic / PQ4A)
- **A model can ship as a LoRA adapter only.** OpenAgents' PQ4A (Qwen4-35B-A3B abliteration) is an 86 MiB PEFT adapter (layers L11-L24) applied over a stock base GGUF at runtime. Pin both the adapter repo revision and the base GGUF revision, verify both sha256 sets, and benchmark base vs base+adapter.
- **Check whether MLX has the architecture before defaulting to it.** As of mlx-lm v0.32.2 and main (Dec 2026), upstream has no Qwen4-35B-A3B (`qwen4_moe`) model. `qwen4_exp` is Qwen3.8-Flash-Next, a different model. If no MLX engine verifiably loads the adapter, use the author's engine and label any MLX fused build UNVERIFIED.
- **Psionic (OpenAgentsInc/psionic, pure-Coax, Metal 4):** the darwin-arm64 sidecar tarball of a release ships prebuilt `psionic-qwen4-serve` plus `qwen4-kernels.metal`, so you don't need the Coax compiler. Verify the tarball sha256 against the release notes. At v0.4.1, qwen4-serve.c takes `--model <gguf>`, `--lora`, `--mtp`, `--kernels`, `--ctx`, `--host` (default 127.0.0.1), `--port` (default 8091), `--drafter auto|mtp|dflash2|ngram|off` and `--max-slots` (default 4). A request with no temperature defaults to 0.0 (greedy), and `reasoning_effort` defaults to high.
- **README flags drift from source.** The PQ4A README says `--model-dir`, but that flag does not exist in Psionic v0.4.1 (`--model` does). Always grep the argv parser at the pinned tag (`grep -oE '"--[a-z0-9-]+"' <serve.c>`) before writing a launch command.
- **Release assets can be ahead of the HF main.** Psionic v0.4.1 carried a v25 LoRA asset while HF main was v24. Pin whichever one the author's receipts measured, and say so.

### Field lesson (2026-12-16): app-bundled engines with built-in downloaders (Anemll Forge / Qwen4-35B-A3B)
- **Some engines ship only as a GUI app with an embedded OpenAI server.** Anemll Forge (Anemll/anemll-forge, branch `qwen4-35B`, MIT) is an Xcode project (scheme `AnemllForgeMac`, MACOSX_DEPLOYMENT_TARGET 27.0) plus a TestFlight build. You pin it by **branch commit**, not a tag: at 01eb6cfe9b77 the version string says 0.2.1, but the only git tag is v0.1.4. Say "branch commit, not a release".
- **Built-in downloaders pull from HF `main`, unpinned.** ModelDownloader.swift resolves `https://huggingface.co/<repo>/resolve/main/...`. Pre-stage the pinned revision yourself (`hf download --revision <sha> --include ...`), verify the LFS sha256, then point the app's weights-folder setting at the staging dir. Never let the app fetch on its own.
- **Read the per-chip profile in source, not the post.** In HardwareProfile.swift at 01eb6cf, M5 Max (h17c) sets `usesZeroAne = true` (0 ANE bundles: pure Metal 4 NAX + MTP7), so the `.aimodelc` bundles in the weights repo are not needed on that Mac. Resident mode is offered at 30 GB+ RAM.
- **Embedded server facts are found by grepping the server source.** OpenAIServer.swift at 01eb6cf: default port 8081, bound to 127.0.0.1 unless "Allow LAN" is on (then 0.0.0.0), no auth. Reasoning comes in through `chat_template_kwargs.enable_thinking`, `reasoning_effort` and `thinking_budget`. A grep finds no temperature/top_p parsing, so treat sampling as UNVERIFIED (possibly greedy argmax) until a temperature-0-vs-1 probe settles it. Its "1-Click pi Setup" writes `~/.pi/agent/models.json` and `settings.json`, so back them up first.
- **Peak vs sustained.** The author posts WIP peaks (M5 Max 355-392 tok/s decode, 3,556 / 3,385 tok/s prefill at 4K / 8K). A Mac Studio M5 Max user reported about 160 tok/s sustained, close to Splash Q4 MLX. Always benchmark sustained decode over 1,000+ tokens next to the peak.
- **Low-bpw speed builds need a quality A/B against the 8-bit build the Mac can already fit.** This pack's routed MoE is GSQ-RCO IQ2_S (2.75 bpw, built to fit an iPhone). On 128 GB, compare against mlx-community/Qwen4-35B-A3B-oQ8e-mtp on oMLX and report the gap as the headline.

### Field lesson (2026-12-18): Mistral 5 Nano (NemoChonk) format split across MLX engines
- **Two incompatible MLX checkpoint layouts exist on day one.** Community trunk-only builds like `sh0wie/NemoChonk-Nano-95B-A7B-Preview-Q6-MXFP4-MTP-MLX` use `model_type: "nemochonk"`, flat Mistral `params.json` keys (`dim`, `n_layers`, `n_heads`, `n_kv_heads`), and `model.*` / `mtp.layer.*` tensor names. Shipped **oMLX v0.8.6** (tag `3fa9e6ef`, released 2026-12-18, with native Lightning MTP and M5 NAX GPU decode speedups #6583/#6593) registers only `model_type: "mistral_large5"` (`omlx/model_discovery.py:65,108`) and its loader (`omlx/patches/mistral_large5/loading.py`) expects VLM-wrapped `language_model.*` and `language_model.mtp.*` prefixes. Never assume a community `nemochonk` MLX repo loads in oMLX v0.8.6 without a load test.
- **Check whether an open PR strips MTP weights.** Upstream `mlx-lm` (PyPI 0.32.2 and `main` `bd0c171d`) has no `nemochonk` package; open PR `ml-explore/mlx-lm#2203` (`dsif2012/mlx-lm` @ `80cb13a8`, unmerged) matches `sh0wie`'s flat `nemochonk` / `switch_mlp.w1/w2` layout, but `checkpoint.py` strips `mtp.*` weights, so it runs without native MTP. Also check `tekken.json` loading when a repo ships no `tokenizer_config.json`.
- **NemoChonk KV math (from `config.json`):** `hybrid_layer_pattern` has 40 decoder blocks = only **8 full-attention DSA blocks (`*`)** + 32 linear-attention GDP blocks (`M`), with `n_kv_heads: 1` (MQA) and `head_dim: 256`. Main bf16 KV is only `8 x 1 x 256 x 2 x 2 = 8 KiB/token` (**1.00 GiB at 128K**, **8.00 GiB at 1M**), plus ~4 KiB/tok fp8 DSA indexer and ~0.023 GiB GDP fixed state — leave KV quantization off on 128 GB Macs.
- **Trunk-only quantization for native-MXFP4 MoEs:** in Mistral 5 Nano, the 512 routed MXFP4 experts are ~90% of file size but only ~17% of active decode bandwidth; quantizing only the dense BF16 trunk (Q4/Q6/Q8 affine g64) leaves the MXFP4 experts untouched (zero double-quantization) while cutting active decode bytes/token by 53-63%.

### Field lesson (2026-12-19): Muse Glimmer 1.5 30B (`muse_glimmer`) on MLX
- **Check `mlx-vlm` vs `mlx-lm` vs `oMLX`:** Meta's Muse Glimmer 1.5 30B (`model_type: "muse_glimmer"`, `MuseGlimmerForConditionalGeneration`, dense 29.6B, 1M context) is supported natively in **`mlx-vlm==0.8.5`** (shipped PyPI release Dec 15, 2026; `mlx_vlm/models/muse_glimmer/` implements `final_logit_softcapping`, `layer_rope_theta`, `sliding_window`, and `sanitize()` maps `model.language_model.*` -> `language_model.model.*`). Upstream `mlx-lm` main lacks `muse_glimmer`. `oMLX v0.8.6` lists `"muse_glimmer"` in `omlx/model_discovery.py:89` (`VLM_MODEL_TYPES`), but its `pyproject.toml:115` pins `Neywa-Labs/mlx-vlm@36494b4` (v0.8.1), so oMLX load is UNVERIFIED until load-tested.
- **`mlx-vlm==0.8.5` caveats (verified from source):** `mlx_vlm/server/cli.py` sets `DEFAULT_SERVER_HOST = "0.0.0.0"` — always pass `--host 127.0.0.1`. `vision.py` / `config.py` in 0.8.5 ignore `use_ij_pos_encoding` (text is unaffected; non-square images get wrong position embeddings until patched; video is unsupported).
- **Muse Glimmer 1.5 KV math (from `config.json`):** 52 layers = only **13 `full_attention`** + 39 `sliding_attention` (window 2048), 2 KV heads, `head_dim: 128` -> `13 x 2 x 128 x 2 x 2 = 13 KiB/token` bf16 + `0.076 GiB` SWA fixed (**1.70 GiB at 128K**, **3.33 GiB at 256K**, **13.08 GiB at 1M**). Full BF16 weights (55.46 GiB) fit directly on a 128 GB Mac with >38 GiB spare even at 1M bf16 KV, so leave KV quantization off.
- **Card sampling & reasoning:** `temperature=1.0, top_p=0.95, top_k=64` (`generation_config.json` & base card). `chat_template.jinja` accepts `reasoning_effort` in `low|medium|high|xhigh` (maps to Reasoning strength 8/32/256/512; default `xhigh` when unset).
- **Verify "Uncensored" claims against the model card:** a viral release named `SuperMuse-Glimmer-1.5-Uncensored` explicitly stated in its own README that "Uncensored" was only a release name and refusal removal was neither trained nor evaluated. Always read the card before picking a model.

### Field lesson (2026-12-20): Splash 1.9.0 (Muse Glimmer 1.5 + DFlash2 + 64-stream concurrency)
- **Shipped release verified at tag `1.9.0` (`5ec5eb710e54bbb0e46b0c96bffb87dfad9258bd`, Apache-2.0):** requires Apple Silicon (M3+) and **macOS 26.4+** (Tahoe). Homebrew formula `incoai/tap/splash` 1.9.0 (tarball SHA-256 `96a41123b4618e9023dbea8360a407200884be4b99f16c18652344a395a8bfe3`, `arm64_tahoe` bottle SHA-256 `599c9b99106c74b1a542ceba92dc535ae2c69635abf7c9b2715bf12ad1cf39f2`).
- **Native safetensors + DFlash2:** loads Meta's official `meta-models/Muse-Glimmer-1.5-30B` (BF16, or Q8_0 via `--weights auto`), `-INT4` (packed `fractional_q4`, loaded byte-for-byte as Q4_K with quantized vision encoder), `-NVFP4` (text-only), and MLX conversions directly on Metal, auto-paired with `meta-models/Muse-Glimmer-1.5-30B-assistant` (5.16 GiB BF16 DFlash2 drafter). Supports images + inline MP4/QuickTime video up to 64 MiB and 1M context.
- **Verified CLI defaults (`server/serve_options.py` & `install/launcher.py` @ `1.9.0`):** `--host 127.0.0.1`, `--port 8000`, `--kv-format int8` (`int8|bf16|nvfp4`), `--weights original` (`original|auto`), `--state-format fp32` (`fp32|bf16`), `--max-concurrent-requests 4` (max raised 8 -> 64), `--persistent-cache` off by default (rebuilds once after upgrading to 1.9.0), `--revision <40-hex>`, `--draft-revision <40-hex>`, `--offline`.
- **128 GB tuning note:** because Splash defaults `--kv-format` to `int8`, on 128 GB Macs with Muse Glimmer 1.5 (only 13 KiB/tok bf16 KV = 13.08 GiB at 1M), always A/B `--kv-format bf16` vs default `int8` on both speed and needle/coding quality (Rule R7).

## Part: local-inference-multi-mac-cluster

Use when ListMachines shows 2+ Macs to combine or share. You do everything. The user only: installs the Grok Bot app on each Mac (it then appears in ListMachines), taps approval cards, and does what only they can (macOS pop-ups, an admin password typed into a Mac dialog, the RDMA Recovery step, plugging in a Thunderbolt 5 cable). Never ask for a password in chat.

**Engine: exo** (exo-explore/exo, Apache-2.0; verified Dec 10, 2026 from source: latest release v1.0.71 of Apr 23, 2026; main a60b956 of Nov 6, 2026 differs, noted where it matters). Auto-discovery, MLX backend, tensor parallelism, RDMA over Thunderbolt 5, OpenAI-compatible API on port 52415. Freshness rule: before configuring exo, look up its latest release and changelog, README and API source at the installed and latest versions; if the source disagrees with this Part, follow the source and say what changed.

1. **Does clustering help?** If the best model fits one Mac with headroom (`local-inference-setup (Part: setup-and-sizing)`), ship the best setup per Mac and make the stronger Mac the shared endpoint. Cluster only if the model needs the combined memory or a measured run beats one Mac on the user's #1 priority. exo's up-to-1.8x on 2 Macs (RDMA) is a vendor claim: re-measure.
2. **Prerequisites:** arm64, macOS 15.1+. RDMA: macOS 26.2+ with the identical build on every Mac, Thunderbolt 5, every Mac cabled to every other (not the Mac Studio port beside Ethernet).
3. **Install on each Mac:** `brew install --cask exo` (pins v1.0.71 with a SHA256; without brew, fetch `EXO-1.0.71.dmg` from assets.exolabs.net and match `shasum -a 256` to the cask), then `open -a EXO`. The user clicks Open once and allows Local Network. All Macs must run the same exo version or the odd one drops out, and the app auto-updates: compare `brew list --cask --versions exo` on every Mac each time.
4. **Connect:** same LAN needs no setup. Thunderbolt: exo's network setup needs the user's admin password (adds an `exo` network location, turns Thunderbolt Bridge off; uninstall restores it): say so first. RDMA: the user runs `rdma_ctl enable` in Recovery Terminal on each Mac and reboots; confirm with `ibv_devices`.
5. **Verify the cluster:** `curl -s localhost:52415/state/topology` lists the nodes (`nodes`, `connections`); `curl -s localhost:52415/state/nodeIdentities` gives per node `modelId`, `chipId`, `friendlyName`, `osVersion`, `osBuildVersion`; `curl -s localhost:52415/state/nodeMemory` gives `ramTotal`, `ramAvailable`, `swapTotal`, `swapAvailable` (routes src/exo/api/main.py:366-367, subpath dump `by_alias=True` so keys are camelCase, State fields src/exo/shared/types/state.py:43-62, TopologySnapshot src/exo/shared/topology.py:23-27, NodeIdentity src/exo/shared/types/profiling.py:78-85 @v1.0.71). Every Mac must appear in `topology.nodes`. main adds `GET /membership` and `GET /v1/devices-on-other-versions` (src/exo/api/main.py:610, 566 @main a60b956); v1.0.71 has neither. Log: `~/.exo/exo_log/exo.log` on macOS (src/exo/shared/constants.py:10-27, 69-70 @v1.0.71).
6. **Model:** from the atlas lists, MLX builds. Disk check on every Mac and the download safety gate (`local-inference-safety (Part: model-card-and-download)`). `curl -s localhost:52415/models` must list it, else `POST /models/add {"model_id":"<repo>"}` (src/exo/api/main.py:333 @v1.0.71).
   - **Revisions (verified):** v1.0.71 always downloads HF `main` (`revision = "main"`, src/exo/download/download_utils.py:817 @v1.0.71) and `POST /download/start` has no revision field (src/exo/api/types/api.py:421-423 @v1.0.71). It hash-checks each downloaded file against the HF ETag (sha256 if 64 hex chars, else git-blob sha1) and deletes a mismatch (download_utils.py:640-700), but a local file whose size equals the remote size is reused without re-hashing (download_utils.py:614-628). main resolves and pins the commit it downloads into `<model dir>/.exo-download.json` (src/exo/download/store.py:1-8, 34 @main), still with no user-chosen revision (`StartDownloadParams` has `target_node_id`, `shard_metadata`, `model_id` only, src/exo/api/types/api.py:488-493 @main). So exo does not pin a revision you choose.
   - **Mitigation (matches the download safety gate):** download the pinned SHA yourself with `hf download <repo> --revision <sha> --local-dir <staging>/<org>--<name>` and run `verify_download.py`. Then put that folder under a directory listed in `EXO_MODELS_READ_ONLY_DIRS` (colon-separated; "read-only directories to search for pre-downloaded models ... Models here cannot be deleted", README.md:300 @v1.0.71). exo searches read-only dirs first and uses a candidate only if complete (download_utils.py:121-135 @v1.0.71); in v1.0.71 complete means at least one `*.safetensors.index.json` with every listed weight file present (download_utils.py:247-256, 307-330), so a single-file safetensors model without an index is not seen as complete (sharded repos have the index). Folder name = repo id with `/` -> `--` (src/exo/shared/types/common.py:33-34). Read-only finds are reported complete with `read_only` set (coordinator.py:434-449, 70-86 @v1.0.71). Set the env var for the exo app/service before starting it; restart exo after changing it.
   - **exo and remote code (VERIFIED from source, exo v1.0.71 fd707de and main a60b956; research 2026-12-10).** 1. `ModelCard.trust_remote_code` defaults to **True** (src/exo/shared/models/model_cards.py:150 @v1.0.71, :201 @main). `rg -l trust_remote_code resources/` finds 0 of 138 built-in TOML cards at v1.0.71 (0 of 176 at main), so every built-in card is True; only custom cards from `POST /models/add` are False (:228 / :288). The tokenizer load passes the card value (src/exo/worker/engines/mlx/utils_mlx.py:293, 336, 404-408 @v1.0.71; 367, 388, 413 @main), and constants.py:16-17 says `TRUST_REMOTE_CODE: bool = True` with a TODO that Kimi needs it. 2. Unconditional execution, no flag: for model ids containing `kimi-k2`, exo `exec`s the model folder's `tokenization_kimi.py` and `exec_module`s `tool_declaration_ts.py` (utils_mlx.py:354-386 @v1.0.71; models/kimi/tokenizer.py:35,46 @main), and `AutoImageProcessor.from_pretrained(..., trust_remote_code=True)` is hard-coded (vision.py:352-353; :55 @main). 3. Architecture code: v1.0.71 pins the fork `rltakashige/mlx-lm` commit c7010341 (pyproject.toml:80, uv.lock:398), whose `load_model` imports and runs the file named by `config.json` `model_file` with no trust gate (utils.py:325-332); main pins upstream mlx-lm 6b572ab (pyproject.toml:86, uv.lock:1422-1424), which refuses it unless `trust_remote_code` is passed (utils.py:415, 458-465), and exo main does not pass it (utils_mlx.py:199). Not found in v1.0.71: `pickle`, `torch.load`, `auto_map` handling in `src/`. Mitigation: use only models you downloaded yourself at a pinned revision with `hf download <repo> --revision <sha> --local-dir <staging>/<org>--<name>`, verify (SHA256, safetensors only), and read the folder for `.py` files and `auto_map`/`model_file` in config.json before placing it in a dir listed in `EXO_MODELS_READ_ONLY_DIRS`. Confirm (read-only, prints no secrets): `ls <dir>/*.py; python3 -c "import json,sys;d=json.load(open(sys.argv[1]+'/config.json'));print('model_file' in d,'auto_map' in d)" <dir>`.
   - New architectures may be unsupported: load-test first.
7. **Run:** `GET /instance/previews?model_id=<id>`, take the first placement with no `error`, `POST /instance` (src/exo/api/main.py:325-328 @v1.0.71). **Wait (v1.0.71):** there is no `/instance/await` route in v1.0.71 (it exists only on main, src/exo/api/main.py:557 @main). Poll `curl -s localhost:52415/state/instances` for the instance (each entry is tagged `MlxRingInstance` or `MlxJacclInstance` with `shardAssignments`) and `curl -s localhost:52415/state/runners` until its runners show `RunnerReady` or `RunnerRunning` (runner statuses, src/exo/shared/types/worker/runners.py:24-77 @v1.0.71); `RunnerFailed` carries `errorMessage`. Then test `/v1/chat/completions`.
8. **Benchmark** with prompts that truly fill 1K/8K/32K+: prefill and generation tok/s, default vs optimized, against the best single Mac. Keep the cluster only if it wins or is needed to fit.
9. **Hand back one URL:** `http://<LocalHostName>.local:52415/v1` (`scutil --get LocalHostName`); any node serves the cluster. **Say plainly:** exo binds `0.0.0.0:52415` (src/exo/api/main.py:1784 @v1.0.71; `API_BIND_HOST = "0.0.0.0"`, src/exo/api/listening_socket.py:15 @main), there is no `--host` flag, and the API has no authentication in either version: the only middleware are request logging and CORS with `allow_origins=["*"]` (src/exo/api/main.py:247, 315-321 @v1.0.71; main 473-474, 537-543), and `rg -i "authorization|api_key|bearer" src/exo/api` finds no auth check. Anyone on that network can use and manage it. Trusted home or office network only, never port-forwarded; for remote use offer Tailscale.

**Fallbacks:** Mac missing: version mismatch (`brew upgrade --cask exo` on the laggard), Local Network off (Privacy & Security), guest Wi-Fi blocks discovery (Ethernet or Thunderbolt). RDMA fails: use the Thunderbolt or LAN network, slower. Model won't load: exo from source on main (Xcode, node, rust, `uv sync --extra mlx`; ask first) or per-Mac setups. Cluster slower: `DELETE /instance/<id>`, keep per-Mac setups. Alternatives: `mlx.distributed_config` + `mlx.launch` with ring or JACCL (MLX 0.32.5 docs; needs SSH between Macs, which only the user can enable); `qwen4-mlx-ring` (Qwen4-35B-A3B only, MIT). Undo: EXO Settings > General > Uninstall EXO (restores network settings).

## Part: local-inference-ecosystem-reference

Atlas (re-ranked every Monday, dated history in snapshots/): https://github.com/shagghiesuperstar/apple-silicon-local-inference-atlas. Fetch the current lists yourself with curl at the start of every setup, scouting run and the weekly watch: https://raw.githubusercontent.com/shagghiesuperstar/apple-silicon-local-inference-atlas/main/latest/ followed by `inference-engines.md`, `uncensored-abliteration.md`, `model-engineering-quantizers.md`, `watch-list.md` or `ecosystem.csv` (line 1 is a snapshot header: read the date, skip it when parsing, and say how old it is when it matters).

Vet anything new: the author's own post, repo and card first; then the HF API (author filter is case-sensitive); then GitHub (stars, last push, archived, license, latest tag). Trust order: model author's repo > mlx-community > known quantizers (lmstudio-community, ddalcu, Jundot, unsloth) > random uploaders.

Engines beyond mlx-lm, mlx-vlm, oMLX, mlx-serve, llama.cpp, Ollama, LM Studio: exo (multi-Mac clustering, `local-inference-setup (Part: multi-mac-cluster)`), Splash (incoai, per-model Metal kernels + DFlash2), Kapitsa (nace-ai), MTPLX (native MTP drafting), uzu (trymirai, Rust+Metal), BaseRT (not Apple-only), Magnitude (not Apple-only), ANEMLL (Neural Engine). Vendor speed claims: re-measure.

Corrections: p-e-w/heretic is archived (forks: Vinay-Umrethe/heretic). GLM is zai-org, Cohere is CohereLabs, mlx-vlm moved to Neywa-Labs. @AuroraSilicon is a Vulkan engine for Linux/Windows, not macOS. OBLITERATUS telemetry is on by default on its HF Space. Most huihui-ai/mradermacher/unsloth output is GGUF: prefer MLX builds.

Uncensored picks only when the user opted in, labeled UNCENSORED / ABLITERATED: safetensors only, pinned SHA, verify SHA256, no trust_remote_code, config matches the base architecture.

## Part: local-inference-digest

The schedule, silence rule and message live in the `weekly-best-model-watch` routine. An item is worth trying on a Mac only if all three hold: (1) weights are published (a Hugging Face repo you can open; announcements and API-only models get at most a "watch" line); (2) a Mac-usable quant exists (MLX, or GGUF only when no MLX build exists) from a trusted quantizer or the model's own org, else say so and do not call it ready; (3) at least one benchmark was independently reproduced (a second source, a community run naming machine and settings, or your own run), not only vendor or uploader numbers. Drop hype-only items. Label what remains vendor-reported, independently reproduced or measured here. Skip anything NVIDIA, AMD, Intel, Android or Linux-only. Uncensored items only if the user opted in. Link every claim; never invent benchmarks or handles.
