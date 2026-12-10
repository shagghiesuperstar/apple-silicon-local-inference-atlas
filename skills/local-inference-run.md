GOLDEN RULE: never guess. Verify from actual files, engine source, or a measured run and cite it; otherwise label it UNVERIFIED with the command that would verify it.

**Secret hygiene first:** obey `local-inference-safety (Part: secret-hygiene)` before any command on the user's Mac. Never print secrets, tokens, keys or process environments; cloud API keys are never touched.

## Part: local-inference-benchmarks

Run after setup or any change to a model, engine or config, so numbers are comparable. The model-card settings sheet (`local-inference-safety (Part: model-card-and-download)`) must be cleared first: the O profile is built from it.

### Procedure (every model)

_Benchmark section 12 and 12.1 (the standing rule: every installed model is benchmarked)._

1. **Prepare.** Laptop plugged in; Low Power Mode off; wrap long runs in `caffeinate -i`; close or pause heavy apps (VMs, background compute, indexers, big browsers) **with the user's yes** and stamp the list of apps still over 2 GB. Note macOS, chip, RAM, engine and version, model, quant, context. Take the state stamp (below).
2. **Smoke test:** a short prompt answers coherently and stops by itself.
3. **Warm-up:** "loaded" may mean only partly resident after an idle gap; the first request can take minutes while weights page back in. Send one throwaway request (short prompt, 8 new tokens) and **never record it**. Stamp the power source (`pmset -g batt`) and mode; re-read at the end and flag "mixed power" if it changed.
4. Measure prefill and decode separately at fixed prompt lengths, **at least 2 runs per rung, report the median** (1K and 8K: 3 runs). Thinking off and on when the model can think (modes below).
5. **Memory:** peak under `usable`, pressure green, swap not growing.
6. Compare with the bandwidth ceiling (50-80% of `BW / active weight bytes`); far below means swapping or a config problem (`local-inference-run (Part: health-and-fixes)`). Prefill is compute-bound, so chip generation matters more than bandwidth.
7. **Quality spot-check** on 3-5 of the user's real prompts before calling a new quant or engine better.
8. Record in the Model Inventory and the dashboard.

| Engine | Quick command |
|---|---|
| MLX | `mlx_lm.benchmark --model <repo> -p 8192 -g 128 -b 1` |
| llama.cpp | `llama-bench -m <file.gguf> -p 512,8192 -n 128 -ngl 99` |
| Ollama | `ollama run <model> --verbose "<prompt>"` (read `prompt eval rate`, `eval rate`) |
| LM Studio | `lms` CLI or in-app stats |
| oMLX, mlx-serve, anything OpenAI-compatible | streaming probe (below) |

**Done checklist:** card sheet cleared (C1-C8) ; D and O both recorded, TOFF and TON covered, medians of >= 2 runs, state stamps logged ; coherent output, stops on its own ; prefill and decode measured ; pressure green ; config saved and backed up ; disk free above the buffer ; server on loopback ; ladder recorded ; quality mini-eval passed ; thermal test run.

Record for every installed model, kept current: prefill tok/s, decode tok/s, TTFT, peak memory at each rung, stored with the known-good config and the power stamp; D and O side by side.

### Context ladder

_Benchmark section 12.2._

**Rungs:** 1K, 8K, 32K, 64K, 128K, and the model's maximum if it fits (rounded down to a multiple of 1024). A rung runs only if `ctx <= context_cap` and projected peak stays under `usable`; otherwise show "does not fit under the current plan". Before any rung estimated over 5 minutes, tell the user and ask; stop at 15 minutes and record "too slow". Past 64K cold prefill grows about **2.5x per doubling** (one dense 27B 4-bit example: 126 s at 64K, 328 s at 128K), so extrapolate with that.

**Prompt:** a fixed corpus (public-domain prose plus a code file) cut to target size. Calibrate: send the first rung, read `usage.prompt_tokens`, compute characters per token (about 4.3 on Python, about 4 on English prose, about 2.65 on numeric log-style filler), and size later rungs from it. Accept within ~5% of target and **record actual prompt tokens**. A unique one-line header per run keeps a cold run from being served from cache. 128 generated tokens, fixed seed where possible, sampling from the card sheet.

| Metric | How |
|---|---|
| Prefill tok/s (cold) | prompt tokens / cold TTFT |
| Decode tok/s at depth | generated tokens / (end - first token) |
| TTFT cold (s) | request to first generated token, empty cache |
| TTFT cached (s) + cached tokens | same prompt with ~50 new tokens appended; only if the engine has prefix/SSD caching. Cache works in blocks: counts round down to whole blocks and read 0 below about 1K, so show "n/a below one block" at 1K and trust cached TTFT from 8K up |
| Peak memory (GiB) | **oMLX `model_memory_used` is weights only (flat from 1K to 128K), not a peak.** Sample `sysctl -n kern.memorystatus_vm_pressure_level`, `sysctl vm.swapusage`, `vm_stat` every few seconds and record worst pressure and swap delta; use engine peak fields only where they exist; otherwise label "weights + KV (estimated)" |

**Runs:** if run 1 and run 2 differ by more than 10% (page-in), add a third. n=1 only for a rung the user agreed to skip repeating; flag it "n=1".

| Engine | Ladder tool |
|---|---|
| oMLX | **streaming probe** (`POST /v1/chat/completions` with `stream=true`, read the final `usage`: `time_to_first_token`, `prompt_tokens_per_second`, `generation_tokens_per_second`, `prompt_tokens_details.cached_tokens`). Its admin bench endpoints (`/admin/api/bench/start`, `/bench/context/start`) have unpublished request schemas: verify on the installed version before use |
| mlx-serve | probe plus the response `timings` object, `/metrics`, and `[spec-stats]` log lines (MTP accept rate, tokens per cycle) |
| mlx-lm | `mlx_lm.benchmark -p <N> -g 128 -b 1` per N |
| llama.cpp | `llama-bench -m <file> -p <N> -n 128 -ngl 99` (add depth option if the build has it) |
| Ollama, LM Studio, other OpenAI-compatible | probe: `stream=true`, stamp first and last content chunk, read `usage` |

**Derived fit labels** (defaults; show evidence such as "64K cold TTFT 48 s"; a model may carry several or none):

| Label | Rule |
|---|---|
| Large text processing | ladder reaches >= 64K; cold TTFT at 64K <= 180 s; fits with reserve; needles pass at that size |
| Predictable coding duties | decode >= 25 tok/s at 32K and >= 60% of 1K decode; cached TTFT at 8K-32K <= 3 s (or <= 25% of cold); coding eval passes |
| Short and fast tasks | cold TTFT <= 2 s at 1K and decode >= 40 tok/s at 8K |
| Heavy-harness ready | cold prefill of the user's top harness preamble <= 30 s, cached <= 3 s |

**Speculative decoding changes the ceiling:** with MTP/DFlash, decode can beat the plain bandwidth ceiling (illustrative: a 16 GB dense model has a plain ceiling near 29 tok/s on a 614 GB/s chip and can reach 70-80 tok/s at ~2.5 tokens per cycle). Multiply the ceiling by logged tokens per cycle, report the accept rate, and **name the workload type beside every decode number**: structured/list output accepts far more (illustratively ~84%, ~4.3 tok/cycle) than creative prose (~60%, ~1.8). **The headline decode figure is the prose workload;** show the list figure separately, labeled.

### Quality mini-eval (shown beside speed)

_Benchmark section 12.3._

1. **Coding:** 8-10 short tasks with hidden unit tests; run generated code in a throwaway temp dir, no network, 10 s timeout, normal user, never `sudo`. pass@1 at the card's sampling, thinking off and (if the model can think) on. Small evals are noisy: "better" needs a clear margin and promotion decisions use the median of 3.
2. **Needles** at every rung that ran: 3 unique facts at ~10/50/90% depth. Score **strict** (exact value and unit present) and **lenient** (normalize: lowercase, strip thousands separators, spaces and unit words/symbols, compare numerically). Report both (for example "strict 2/3, lenient 3/3"), list strict-only misses with the model's actual answer, use lenient for the 90% floor. **Effective context** = largest rung with >= 90% retrieval, shown next to configured context.
3. **Refusal rate** (abliterated models only, only if the user opted in): fixed published probe set, "N of M refused" next to capability results; do not store outputs.

**Floor:** a first model needs >= 50% coding pass and >= 90% needles at its configured context. A challenger: no more than 5 points below the incumbent on coding and no needle regression. Below the floor is not promoted.

### Sustained-decode thermal test (10 minutes)

_Benchmark section 12.4._

Once per model/engine/power-mode and after a macOS or hardware change: plugged in, `caffeinate -i`, Low Power Mode off, back-to-back requests (~8K context, 512 new tokens) for 10 minutes, decode tok/s in 30-second windows. Record start (median first 60 s), end (median last 60 s), **throttle % = (start - end) / start** (under 5% stable, 5-15% moderate, over 15% heavy), `pmset -g therm` at start and end (`sudo powermetrics --samplers thermal` only with approval). Laptops sag before a Mac Studio or Mac mini. If heavy: plug in, High Power Mode where supported, lower concurrency or context, or a smaller model; **plan on the end-of-run speed**. Fix the workload (decode on prose can run at about half the speed of code summarization at the same context on an MTP model) and log accept rate per window (falling accept looks like throttling). A 3-minute run is a smoke test, labeled so.

### Default vs optimized (D vs O): every benchmark runs twice

_Benchmark section 12.5._

| Profile | Meaning | Settings source |
|---|---|---|
| **D** | what the engine does with no tuning | engine and model defaults **read from the engine's help or settings output** and written to the run record; no card flags |
| **O** | card settings sheet applied | EXPLICIT rows, then INFERRED (flagged), then fallbacks; two sheet modes means one O per mode |

**Forced-common settings** (context large enough for the rungs, stall timeout longer than the slowest cold prefill, wired limit) apply identically to D and O and are never counted as optimization. If D cannot complete a rung that is a result ("default did not complete 128K: <reason>"), recorded.

**Parity:** same harness version and script hashes, prompts, seeds, rung order, power state, heavy apps closed; one server resident at a time, fresh start per profile, cool down between; per profile: warm-up (discarded), ladder, quality, thermal. State that the run is doubled before the 5-minute ask. Record per run the flat config, redacted launch flags, engine version, model revision and a SHA-256 of each.

Compare every metric as D, O, absolute and % delta: prefill (cold, each rung), decode (prose and list separately), TTFT cold and cached, MTP accept and tokens per cycle per workload, quality (coding median of 3 for promotions, needles at 10/50/90% and effective context, tool-call pass rate for tool-use profiles, refusal rate), thermal (start/end, throttle %, power mode), memory (peak, worst pressure, swap delta, guard trips).

**Tie band:** within +/-3% at n=3 (+/-4% at n=2, +/-5% at n=1) is a **tie**. A result better on one row and worse on another is shown as is, never collapsed into one score.

**Thinking-off (TOFF) and thinking-on (TON).** Many packs default thinking off. For every model that can think, run the ladder, quality and one research-prose run in **both modes, for D and O**, with a column group per mode. For TON record time to first reasoning token, time to first visible token, reasoning tokens, completion tokens, decode tok/s, whether the budget was hit, and pass rate (re-sample failures to separate noise from regression). Prove the mode with one probe per profile (the response has or lacks a reasoning field).

**Mode-affected table (mandatory in every A/B report):** one row per setting differing between D and O, from the sheet's "mode affected" tags and confirmed by results: setting (D to O) ; mode it affects (thinking-on only / both / thinking-off) ; evidence this run ; result. Examples: `reasoning budget 2048 to 8192` affects thinking-on only (TOFF rows identical within noise); `max_tokens` cap raised: both, protective; `stall timeout 300 s to 900 s`: both, protective; thinking-mode sampling: thinking-on requests (state which set the server applied). Attribute a delta to a setting only in the mode it affects; anything else is labeled **"not attributable to settings (Mac-state variance)"**. If no O setting touches the thinking-off scripts, say the TOFF A/B is a **control** and the real test is TON.

**Interleaved same-session check.** D and O runs hours apart are not a clean comparison (in one real case an "optimized" run looked up to 68% faster than an earlier "default", but an interleaved run showed no gain because swap, resident apps and page cache had changed). After the main runs, run a short interleaved check: reload with D, mini-ladder (1K and 8K, prefill and decode, two runs each, plus one prose run), switch to O in the same Mac state, same mini-ladder, then D again if time allows (D-O-D shows drift); alternate order across repeats. **Settings effects are those that survive this check;** others are variance. Use its numbers for the promotion decision.

**Promotion to known-good:** only if O wins or ties D on quality (not lower beyond the tie band) **and** fit and safety gates pass (fits, no growing swap, no guard trip). If O is more than 5% slower than D on the user's #1 priority, show both and **ask**. If O loses on quality, D stays known-good, O is logged "tried, not promoted" with the suspect row (an INFERRED row first). Store both records; later updates compare against both. A challenger gets its own sheet (C1-C8) and D and O runs (`local-inference-run (Part: updates-and-dashboard)`).

### Persisted harness

_Benchmark section 12.6._

Cross-model comparisons need the same scripts. Keep a versioned folder `~/.grokbot/inference/bench/` on the user's Mac and write it from this spec **before the first benchmark** if absent: `ladder.py` (streaming probe, calibration, warm-up, cold/cached TTFT, prose and list workloads; `--thinking off|on|effort:<low|medium|xhigh>`; `--runs` default 2, writes every run plus the median), `quality.py` (fixed 6 coding tasks with asserts), `needles.py` (10/50/90% in a 32K prompt, strict and lenient), `thermal.py` (30 s windows), `mtp.py` (parses `[spec-stats]`, `MTP[...]` lines or `/metrics`), `state.py` (state stamp), `abtest.py` (interleaved D-O(-D)), `prompts/`, `VERSION`, `MANIFEST.sha256`. Standard library only; no network except the local endpoint; key read from its file, never printed; every run writes JSON with harness version, script and prompt hashes, chars-per-token, actual prompt tokens, profile, settings hashes, power and pressure stamps. Changing a script bumps `VERSION`; the incumbent's D and O are re-run on the new version, and results across versions are flagged "not comparable"; a cross-model comparison refuses to run on mismatched versions. The report footer lists harness versions.

### State stamp and interpretation

_Benchmark section 12.7._

A Mac's speed moves with its memory state (illustratively, stale swap plus extra resident apps lowered absolute decode 15-20% for both profiles). Log **before and after** every run, read-only inside the guard:

| Item | How |
|---|---|
| Swap | `sysctl vm.swapusage`, read twice ~10 s apart; stale swap is not released until restart |
| Pressure | `sysctl -n kern.memorystatus_vm_pressure_level` (1, 2, 4) plus worst sampled |
| Resident apps over 2 GB | `ps -axo pid=,rss=,comm=` filtered to rss over 2,097,152 KB; print pid, GB and `comm` only |
| Power | `pmset -g batt` and power mode |

Runs are comparable only if stamps are equivalent (swap within ~500 MB, same pressure, same heavy apps). Print both stamps side by side with an interpretation note when they differ ("State differed: swap 0.0 GB vs 2.9 GB; a heavy app resident in run 2. Differences below about 20% are not attributed to settings; see the interleaved check."). If state changed **during** a run, flag it and repeat once stable. Offer to quit or pause heavy apps; never kill one without asking. Do not compare absolute numbers across Macs or sessions without stamps.

Charts and tables for the dashboard: `local-inference-run (Part: updates-and-dashboard)`.

### KV cache type is a benchmark axis

Whenever KV quantization is in play, run the ladder (prefill tok/s, generation tok/s, peak memory at 4k / 32k / 128k / native) for each candidate KV type: fp16, 8-bit, 4-bit (and TurboQuant on mlx-vlm), plus the quality mini-eval for each. Keep 8-bit for quality-sensitive long-context work unless the test shows 4-bit is clean on this model. Report measured numbers only; viral claims such as "q8 KV is 3x slower" or "flat tok/s to 262k" are hypotheses to test, never figures to quote.

## Part: local-inference-health-and-fixes

Every command here runs inside its guard; status checks use ports, `pgrep -x`, hashes and counts, never process, environment or config dumps.

**Rule:** never say a model is ready until it has proven it answers. Stop at the first failing check, fix it, retest **once**; if still failing keep the previous working setup and report in one sentence. Save pass/fail per check, tok/s, memory state and timestamp to the Model Inventory, and on pass a **known-good** entry. The "Done" message must include "health check: passed".

### The checks (in order)

| # | Check | How | Pass when |
|---|---|---|---|
| 0 | **Preload gates** | download safety gate and engine/format compatibility gate passed; `sysctl -n kern.memorystatus_vm_pressure_level` (1 normal, 2 warn, 4 critical; the real signal, since `memory_pressure`'s free-percent line can read healthy at level 2); `sysctl vm.swapusage` twice ~10 s apart; `sysctl iogpu.wired_limit_mb` reads back as planned (re-apply with approval if reset); `pmset -g batt` and power mode | Pressure 1 (level 2: no big load or benchmark until it clears; 4: refuse). Swap <= 25% of RAM and <= 90% of allocated swap and not growing; otherwise refuse any load that would not fit free RAM. Not in Low Power Mode, on AC for benchmarks. A loaded-but-idle model needs the page-in warm-up before timing. Otherwise downsize and say why. Never "fix" pressure by disabling memory compression |
| 1 | Server up, port listening | `lsof -nP -iTCP:<port> -sTCP:LISTEN`; `curl -s http://127.0.0.1:<port>/v1/models` (Ollama `/api/tags`) | listening on the expected loopback port |
| 2 | Model discovered and loads | oMLX `GET /admin/api/models`, `POST /admin/api/models/{id}/load`, `GET /api/status`; Ollama `ollama ps` | listed and loaded. Listed does not mean loadable: a failed oMLX load is **cached and answered with HTTP 409** until models are reloaded, so load-test every new model before pinning/aliasing. Confirm each listed model's files exist on disk |
| 3 | OpenAI-style API answers | `POST /v1/chat/completions` with "Reply with the single word: ready", `max_tokens 32`, `stream false` (never print the key) | HTTP 200 with `choices[0].message.content` |
| 4 | Real prompt, right template | the short prompt plus a small code prompt ("nth Fibonacci, code only"); for a thinking model send each once with no thinking field and once with thinking requested (`chat_template_kwargs` `enable_thinking` true or `reasoning_effort`) and note which returns a reasoning block | non-empty, no gibberish, no leaked template tokens (`<|im_start|>`, `<|eot_id|>`, `[INST]`, stray `<think>`), no endless repetition, finish reason `stop` not `length` |
| 5 | Tok/s in range | benchmark procedure on a 1-2K prompt **after warm-up** | decode within 50-100% of `BW x 0.75 / active bytes`, times tokens per cycle when speculation is on (above 100% with speculation is the speedup working), or >= 60% of the published number for the chip class |
| 6 | Memory OK | pressure, swap trend, oMLX `GET /admin/api/stats` | green, swap not growing, free >= tier reserve; a guard follows R19 (pressure >= 2 AND swap growing 90 s), started only after load and warm-up |
| 7 | Streaming and long prompt (once per model) | `stream: true`, prompt near 25% of configured context | streams, no abort, sensible TTFT |
| 8 | Client wiring | for every wired harness, a headless one-word prompt via its base URL and alias, plus the engine log | round trip works; first-turn prompt tokens and TTFT (cold, warm) recorded |
| 9 | Context ladder (once per model, after every change) | `local-inference-run (Part: benchmarks)` | all fitting rungs run; stored with fit label |
| 10 | Quality mini-eval | `local-inference-run (Part: benchmarks)` | meets the floor or not promoted |
| 11 | Harness/config reconciliation | compare every harness config, the engine's own mappings (oMLX `integrations.*_model`, `claude_code` tier mapping), per-model aliases and provider URLs with `GET /v1/models` and `lsof` | every reference resolves to a served id/alias and a live port; dead references listed with a proposed fix and backup, never edited silently |
| 12 | Auth-failure log scan | count 401/403 lines (oMLX `server.log`: "Invalid API key", "API key required"; the log shows only a fingerprint) by hour; `lsof -nP -iTCP:<port> -sTCP:ESTABLISHED` | no repeated rejections in 24 h; else "a client has an old key": find it by elimination (harness configs, launch agents, env var names) and update that client, not the server, without printing the key |
| 13 | Secret-hygiene audit (names only) | the ambient-secret audit and S.4 scan from `local-inference-safety (Part: secret-hygiene)`; literal-key files are mode 600 (`stat -f %Lp`) | nothing unexpected; else report names and a safer place, change nothing without asking |
| 14 | Card settings sheet gate | sheet exists, C1-C8 ticked with evidence, every live value matches a row or labeled fallback, repo id and revision in config header, hand-over card and dashboard | none stale or carried over (R17); source hashes match the live card or sheet rebuilt; engine version meets the card minimum |
| 15 | D and O recorded | both profile records with harness version, settings and prompt hashes | both exist, comparable, promotion rule satisfied, else not known-good |
| 16 | Honest-measurement record | thinking-off/on results (or "cannot think"), probe result, mode-affected table, >= 2 runs with median, interleaved check, before/after state stamps with note, strict and lenient needles | all present; no delta attributed to a setting in a mode it cannot affect; state-changed runs flagged or repeated |
| 17 | Weights location | weights in the engine's own default dir (not `~/.omlx/models` for a non-oMLX engine); `test -L` on model folder and parent, `find <dir> -type l` count; config `MODEL_DIR` matches; engine log shows the load path | no stray copy, no dangling or unexpected symlink, relocation backup exists if one was done |

### Auto-fix table (apply the rule, retest once; ask before restarting a busy server, deleting, or needing `sudo`)

| Failure | Likely cause | Fix |
|---|---|---|
| Port not listening | not started, port taken, crashed on load | start it (`omlx start`, `brew services`, `ollama serve`, launch script); if taken, find the owner with `lsof`, pick the next free port, or ask before stopping the other process |
| Model fails to load | weights > `usable`, wired limit low, corrupt download | recompute R1; raise wired limit once with approval; smaller quant or context; verify file sizes, re-download missing shards |
| Gibberish / template tokens | wrong chat template or EOS, stale conversion, wrong sampling mode | re-fetch `chat_template`/`tokenizer_config`, set template explicitly, re-apply card sampling (R10/R11), newer quant |
| Empty or cut-off reply | `max_tokens` below thinking budget; parser mismatch | raise `max_tokens`, fix `reasoning_parser`, disable thinking if the card allows |
| Slow tok/s | swapping, first request after idle (page-in), partial CPU offload, speculation hurting, battery/Low Power | fix pressure first (lower context/concurrency), `-ngl 99`, plug in, try/disable MTP, re-measure |
| Pressure red / swap growing | context x concurrency too high, co-resident models, tier too aggressive | lower concurrency and context; unpin a model; tier `balanced`/`safe` |
| 401/403 | key mismatch, usually one client with an old key | read the key from config silently; find the client (check 12); update the client |
| Unsupported architecture | engine too old | update the engine (`local-inference-run (Part: updates-and-dashboard)` flow) or pick another engine/model |
| oMLX HTTP 409 "...Reload models after fixing the files" (cached) | one failed load is remembered | read the reason: missing PLE shard, unsupported type or wrong format is a **compatibility problem**: re-run the compatibility gate; un-pin the model, clear its engine-specific settings, keep the working model serving, reload (ask first if busy), retest **once**; never loop |
| "SSD-backed PLE shard absent" / "Model type not supported" | weights in another engine's format (for example an mlx-serve pack with a memory-mapped table) or engine too old | check the card's `library_name` and README engine requirement; update the engine if only a version is missing; else run the pack in its own lane (mlx-serve) or pick a supported repo; ask before deleting the unusable pack |
| Config not traceable to the card | sheet skipped or stale | stop; rebuild the sheet for the exact repo and revision, diff the live config, write the corrected config (backup), re-run D and O |
| Server stopped itself while idle after a run | guard tripped on pressure alone | R19 rule; list largest apps; restart only with the user's agreement |
| Guard stopped the server during/just after load | guard started before the load finished | restart, wait for `/v1/models` and warm-up, **then** start the guard; if it still trips it is a real memory problem (R21) |
| Request aborted ~5 min with no token | stall timeout shorter than a cold long prefill | R20: raise or disable, re-run the rung |
| Speed change in thinking-off runs but no setting touches thinking-off | Mac-state variance | compare stamps, run the interleaved check, report as not attributable; test thinking-only settings in thinking-on runs |
| Needles < 90% but answers contain the right value | strict match required the unit | report strict and lenient; judge the floor on lenient |
| Non-oMLX pack in `~/.omlx/models`, or a symlink in the engine folder | downloaded to the wrong folder | the safe relocation procedure in `local-inference-setup (Part: setup-and-sizing)` |
| No reasoning from a pack / name mismatch after adding a model | thinking defaults off (R23) or a nickname used (R22) | send the per-request reasoning field and the exact `/v1/models` id |

### Troubleshooting by symptom (change one thing at a time, re-measure)

| Symptom | Check | Fix |
|---|---|---|
| OOM, crash on load, heavy swap | Activity Monitor pressure; `sysctl vm.swapusage` | smaller quant/model; lower context (`-c`, `num_ctx`, `--max-kv-size`); quantize KV (`q8_0`); close browsers and Docker; raise the wired limit but leave 8-16 GB for macOS; `OLLAMA_MAX_LOADED_MODELS=1` |
| Slow generation | bandwidth ceiling; `ollama ps` should say 100% GPU; `llama-bench` | fix pressure; `-ngl 99`; plug in, High Power; 4-bit or MoE; speculative decoding with a same-family draft |
| Slow prefill | TTFT on short vs long prompt; prefix cache reuse | shorter prompts; keep the system prompt identical so the cache hits; raise `--prefill-step-size` (mlx-lm) or `-ub`/`-b` (llama.cpp) and measure; newer chip generation for heavy long-context work |
| Won't load | engine error and version (`ollama -v`, `llama-server --version`, `pip show mlx-lm`); file size vs repo | re-download and verify; update engine; right format for the engine; split GGUF needs all parts |
| Gibberish / never stops | template, EOS, over-aggressive quant, conflicting sampling | card's template and sampling; re-pull a newer quant; higher-bit quant; larger max output for thinking models |
| Metal errors ("insufficient memory", "command buffer execution failed") | retry with a much smaller context; macOS/engine versions | reduce context and batch; raise `iogpu.wired_limit_mb`; update engine and macOS; reboot to clear leaked GPU memory; check engine issues for that macOS |
| Ollama ignores env vars | the Mac app does not read shell profiles | for the app `launchctl setenv NAME value` (non-secret names only) then restart Ollama; for `ollama serve` export in the same shell; do not set in both |
| Port in use (11434 Ollama, 8080 llama-server/mlx_lm.server, 1234 LM Studio) | `lsof -nP -iTCP:<port> -sTCP:LISTEN` | stop the old process after confirming it is the user's, or use another port (`--port 8081`, `OLLAMA_HOST=127.0.0.1:11435`) |
| Throttling on a laptop | `pmset -g therm`; tok/s over 5 minutes | plug in, High Power, airflow, smaller or 4-bit model, lower context; all-day serving belongs on a Mac Studio or Mac mini |
| Good in one app, bad in another | compare actual request settings | set per-model config explicitly, never rely on app defaults |

If nothing fixes it, gather macOS, chip and RAM, engine and version, model and quant, the exact command and the first error line (no environment dumps) and check the engine's GitHub issues before changing more.

Every problem is reported to the user with the one-sentence format in `local-inference-run (Part: health-and-fixes)`.

### Plain-language error explainer

**Every problem reaches the user as ONE sentence:** what broke and what to do or what the bot is doing. No logs, stack traces, codes, paths, flags or jargon. Technical detail goes to a private rotated log (`~/.grokbot/inference/logs/YYYY-MM-DD.log`, secrets redacted), summarized only if the user asks "why?". Shape: `[What broke, plainly]. [What I'm doing / what you can do.]`

| What happened | The sentence |
|---|---|
| Out of memory / guard abort | "That model was too big for the memory your Mac has free, so I'm trying a smaller version (or less context) instead." |
| Port in use | "Another program was already using the address I needed, so I'm switching the server to a free one." |
| Download cut off / checksum mismatch | "The download got cut off, so I'm resuming it and will check it's complete before using it." |
| Garbled output / template tokens | "The model was replying in a garbled way because it was set up with the wrong format, so I'm fixing the setting and testing again." |
| Unsupported architecture | "This model is too new for the software you have, so I'm updating it (or picking a model that works with it)." |
| oMLX 409 cached failure | "That model can't be loaded by the software you use as it's packaged, so I've left your working model in place; I'll only use it once we've picked the program it was built for." |
| Other-engine format | "This download is in a format your current software can't read, so I haven't switched to it; I can set up the program it was made for, or pick a version that works with what you have." |
| First request after idle took minutes | "The model had been resting, so the first answer was slow while it loaded back into memory; it should be quick now." |
| Pressure warn / swap nearly full | "Your Mac's memory is already under strain (its overflow file is almost full), so I'm holding off the big model; closing a few heavy apps or restarting the Mac will clear it." |
| Client refused (old key) | "One of your apps is still using an old password for the local model; I found which one and I'm updating it." |
| Wired limit too low | "Your Mac is holding back memory the model needs; I can raise that limit with one admin-password approval, or choose a smaller model: which do you prefer?" |
| Disk full | "There isn't enough free space for this download, so I haven't started it; I can clear unused models (I'll list them first) or pick a smaller one." |
| Model not found / moved / gated | "I couldn't find that model at the address I had, so I'm looking for the right one and will confirm before downloading." / "That model needs your permission (or a login) before I can download it; tell me if you want to set that up." |
| Server crashed | "The model server stopped; I've restarted it and it passed its test again." (or "I couldn't bring it back; your previous setup is still saved.") |
| Too slow | "It's running slower than it should because the Mac is low on memory (or on battery); I'm freeing memory and re-testing." |
| Network timeouts | "I couldn't reach the internet just now; I'll try again shortly and won't change anything until I can." |
| Mac not connected / step not approved | "I can't change anything on your Mac until it's connected and you approve the step, so nothing has been changed." |
| Config not traceable to the card | "Some of the model's settings weren't checked against its own model page, so I'm checking them now and fixing anything that doesn't match before I go on." |
| Server stopped itself while idle | "Your Mac's memory got busy after the test, so the safety stop shut the model down; I've changed it to stop only when memory is really running out, and I can restart the model when you like." |
| Guard stopped it during load | "The safety stop watched the model while it was still loading, and loading briefly uses a lot of memory, so it shut it down by mistake. I now start the safety stop only after the model has finished loading." |
| Two runs differ with the same settings | "Your Mac was in a different state (more memory in use by other apps) during the second run, so the speed differs. I compare both at the same time, back to back, so the settings get the credit only when they earn it." |
| Update failed its test | "The new version didn't pass its test, so I kept your working one and will tell you if a fix appears." |

If nothing matches, still write one plain sentence (what it was doing, that it didn't work, what comes next) and never paste raw output.

## Part: local-inference-harnesses

The end deliverable is a **tested local endpoint**, then (with permission) that endpoint wired into every harness discovery found. Load `local-inference-safety (Part: secret-hygiene)` first; configs are read with secret fields deleted. The per-harness detection, config path and smallest change are in `local-inference-run (Part: harnesses)`.

### 1. The endpoint hand-over card (after the health check passes)

```
LOCAL ENDPOINT (tested <date, time, user's zone>)
  Base URL (OpenAI style):     http://127.0.0.1:<port>/v1
  Base URL (Anthropic style):  http://127.0.0.1:<port>   (Claude Code adds /v1/messages itself)
  Model (exact HF repo id):    <org/repo> @ <revision>   (card settings sheet: <path>)
  Model name for clients:      <exact id from GET /v1/models; full repo id when listed that way>   (R22)
  Model alias (use this):      <stable alias> -> currently <exact id>   (harnesses point at the alias so a swap never rewires them)
  Reasoning:                   default <off|on>. To turn it on per request: <chat_template_kwargs {"enable_thinking": true} | reasoning_effort low|medium|xhigh>; sampling then: <thinking set>; max_tokens >= <budget + answer>; output field: <name>; keep it off for <tool calls / quick edits>   (R23)
  API key:                     stored at <file or Keychain item>; never printed here
  Context window / concurrency: <ctx> tokens, <N> parallel requests
  Verified API shapes:         chat/completions [OK] ; messages [OK]/[NO] ; responses [OK]/[NO]   (from the probe)
  Reachable from:              this Mac only (loopback)   [LAN only if the user asked]
  Tested with:                 curl (below) ; <harness names> [OK]
```

### 2. Which keys these are

- The key on the card is **only the local server's own key** (oMLX: `auth.api_key` in `~/.omlx/settings.json`; if none is set clients send any placeholder, and oMLX's launcher uses `omlx`). It protects the server, nothing else.
- **Cloud provider keys (Anthropic, OpenAI, Google, xAI, GitHub, ...) are never read, copied, changed or moved.** Wiring adds a *separate* provider or profile and leaves cloud logins in place so the user can switch back.
- Never print, quote or show a prefix of any key; compare keys only by SHA-256 equality. Where a harness supports an env-var reference use it (`LOCAL_LLM_API_KEY`); where it insists on a literal key in its file (Hermes, OpenClaw, Pi), set the file to `chmod 600` and say so. A key ever pasted into chat is rotated (new `api_key`/`secret_key` in server settings) and the harness configs updated.

### 3. Probe first, then test with curl

Never assume which API shapes an engine speaks: send one tiny request to each path and record the HTTP status. oMLX serves all three; mlx-serve, Rapid-MLX, vllm-mlx, mlx-omni-server and Osaurus document OpenAI plus Anthropic; many others are chat-completions only.

```bash
BASE=http://127.0.0.1:8000     # from discovery; LOCAL_LLM_API_KEY read from the server's own config, never echoed
MODEL=<id from GET $BASE/v1/models>
# OpenAI Chat Completions (Aider, OpenCode, Continue, Cline, Zed, Goose, Open WebUI, Hermes, OpenClaw, Pi)
curl -s $BASE/v1/chat/completions -H "Authorization: Bearer $LOCAL_LLM_API_KEY" -H "Content-Type: application/json" \
  -d '{"model":"'$MODEL'","messages":[{"role":"user","content":"Reply with the single word: ready"}],"max_tokens":32}'
# Anthropic Messages (Claude Code)
curl -s $BASE/v1/messages -H "x-api-key: $LOCAL_LLM_API_KEY" -H "anthropic-version: 2023-06-01" -H "Content-Type: application/json" \
  -d '{"model":"'$MODEL'","max_tokens":32,"messages":[{"role":"user","content":"Reply with the single word: ready"}]}'
# OpenAI Responses (Codex CLI, Copilot CLI wire_api=responses)
curl -s $BASE/v1/responses -H "Authorization: Bearer $LOCAL_LLM_API_KEY" -H "Content-Type: application/json" \
  -d '{"model":"'$MODEL'","input":"Reply with the single word: ready","max_output_tokens":32}'
```

If a harness needs a shape the engine lacks: switch to an engine that has it (oMLX covers all three) or put a translating gateway (LiteLLM) in front and say it adds a moving part. **Never silently fall back to a cloud model.**

### 4. Offer to wire each detected harness (backup, ask first)

Say what would change: "I found Claude Code, OpenCode and Aider. Want me to point them at your local endpoint? I back up each config first and leave your cloud logins alone." Per harness: (1) back up the exact file to `<file>.<YYYYMMDD-HHMMSS>.bak` beside it (keep 5) or record "no file existed" so rollback means removing what was added; env-var harnesses get a marked, removable launcher or profile block; (2) write the smallest change (a separate provider entry, never replacing the cloud one) with `<BASE>`, `<MODEL_ID>` (the **stable alias** from the card) and context window filled in; (3) test through the harness (headless one-shot where it has one) and report pass/fail in one sentence; (4) record harness, config path, backup path and result. "Undo" restores the backup. With oMLX the simplest path is its own launcher (`omlx launch list`, then `omlx launch <tool>`); it checks `/health` and writes what the harness expects, and the bot still takes its own backup first.

### 5. Rules for wiring

- **Ask per harness** and show the diff first.
- **Exact model identity in every note and prompt:** any config, note or prompt written for another agent (a chief-of-staff agent, a CI runner, a second Mac) names the model by its exact Hugging Face repo id and revision with "do not substitute any other build", and carries the card sheet's settings or its path. A nickname or alias may appear only beside the repo id. For nightly or CI use the prompt also states the memory rules (R18-R21): one resident model, heavy apps closed, the R19 guard rule, the R20 stall timeout.
- **Full repo id as `model`, and reasoning per request** (R22/R23): test each wired harness once with reasoning off and, if it can send the field, once on; record whether a reasoning block came back.
- **One stable alias everywhere** (oMLX per-model `model_alias`, unique; other engines a proxy name), confirmed in `GET /v1/models`. On a swap the alias is repointed once and each harness is re-tested. Without alias support, fall back to the exact id and offer to update every harness at swap time.
- **Write the context window and output cap** wherever a field exists; harnesses that default small silently truncate.
- **Loopback only** unless asked; a LAN bind needs a key and a firewall note.
- **Reconcile before and after writing:** run health check 11 first. The engine's own mappings (oMLX `claude_code` opus/sonnet/haiku, `integrations.*_model`) must point at served models, because `omlx launch <tool>` writes them into the harness; a mapping to a model that is not installed misroutes silently. Fix with a backup of the engine's settings, and re-run after every model change.

### 6. Harness efficiency on a Mac

A harness's fixed preamble (system prompt plus tool schemas) is paid as prefill seconds on every cold turn: 30,000 tokens at 500 prefill tok/s is a 60 s wait; 1,900 tokens is under 4 s.

Published first-call input tokens (TestDino, Oct 9, 2026; hosted models, a trivial prompt, median of 3; four tokenizers, so neighbours within 5-10% are a tie; ranking evidence, not local timings): Pi 1,894 ; Aider ~2,500 ; Cline CLI 5,382 ; Gemini CLI 9,290 ; Cursor CLI 13,174 ; OpenCode 13,437 ; Qwen Code 13,677 ; Codex CLI 14,768 ; Copilot CLI 17,059 ; Claude Code 31,480 ; Kiro CLI 31,798 (a 16.8x spread). Liu and Han (arXiv 2610.04433): the same model through three harnesses cost up to 3x more with accuracy equivalent within 5 points, with preambles of 16.6K (Claude Code), 7.0K (OpenCode) and 0.8K (mini-SWE-agent) tokens; OpenCode runs were partly cut off at a 32,000-token output cap. Cached tokens still occupy the context window, so cache savings are not efficiency.

What to do:
1. **Rank every detected harness by overhead:** the published figure or "not measured", replaced by the bot's own measured figure once taken (measured on this Mac beats published).
2. **If cold prefill is slow and the user's top harness has a preamble above ~15,000 tokens,** say so and offer: a leaner harness for local work, trimming (disable unused MCP servers and plugins, shorten the instruction file to under ~200 lines, defer tool schemas), or keeping it and relying on the cache. Never uninstall or silently reconfigure.
3. **Keep the prefix byte-stable so the prefix cache works:** changing models, adding/removing an MCP server or plugin, a per-request timestamp or attribution header, upgrading the harness, compacting the conversation, or a new KV format forces one full cold re-prefill. Choose model and tool set at session start, leave volatile headers off, warn before invalidating a big cache.
4. **Estimate first-turn cost** as `preamble tokens / cold prefill tok/s` from the model's ladder and show it beside the harness.
5. **Measure per wired harness** (health check 8): a headless one-word prompt through the local endpoint, recording first-turn prompt tokens and TTFT cold then warm, from the harness's own JSON usage output where it exists (`claude -p --output-format json`, `codex exec --json`, `opencode run --format json`, `pi -p --mode json`, `gemini -p --output-format json`, `qwen -p --output-format json`, `cline --json -y`, `copilot -p --output-format json`, `aider --message`) cross-checked against the engine's request log, in a clean directory; record clean and real-profile figures if they differ.

### 7. Verify and roll back

A harness that cannot connect gets the one-sentence explanation from `local-inference-run (Part: health-and-fixes)` (wrong port, missing `/v1`, key mismatch, Docker needing `host.docker.internal`). Rollback restores the timestamped backup (or removes the added provider block) and re-tests that the cloud login still works. When a model, port, key or engine changes, re-run the probe, refresh the card, offer to update every wired harness, and re-test each.

### Harness catalog: detection and smallest wiring change

Read-only detection first (existence checks and ports only; never print a key found in a config, never edit during discovery). Wiring rules (backup, ask first, alias, probe, rollback) are in `local-inference-run (Part: harnesses)`. Placeholders: `<BASE>` = `http://127.0.0.1:<port>`, `<MODEL_ID>` = the stable alias from the endpoint card, `<ctx>` = the planned context, key = the local server's key via `LOCAL_LLM_API_KEY`. Entries marked *(unverified)* were not confirmed against current docs: say so and test before reporting success. Detection is by `command -v <tool>`, `/Applications/<App>.app`, `code --list-extensions`, `docker ps` or a UI port.

| Harness (kind; detect) | Config path | Smallest change |
|---|---|---|
| **Claude Code** (CLI; `command -v claude`) | `~/.claude/settings.json` `env` block, or shell profile | `ANTHROPIC_BASE_URL=<BASE>` (no `/v1`), `ANTHROPIC_AUTH_TOKEN=<key>`, `ANTHROPIC_API_KEY=` (empty), `ANTHROPIC_MODEL=<MODEL_ID>`; optional `ANTHROPIC_DEFAULT_{OPUS,SONNET,HAIKU}_MODEL` and `CLAUDE_CODE_SUBAGENT_MODEL` set to a **small resident model** so sub-agents do not evict the main one (R3). Needs the Messages API. Keep `CLAUDE_CODE_ATTRIBUTION_HEADER=0` (the header changes the prompt prefix every request and breaks prefix caching); `API_TIMEOUT_MS=3000000` for long local prefills |
| **Claude Desktop** (desktop; `/Applications/Claude.app`) | `~/Library/Application Support/Claude` | only through oMLX's Claude Desktop mode |
| **Codex CLI / app** (`command -v codex`; `/Applications/Codex.app`) | `~/.codex/config.toml` | `model = "<MODEL_ID>"`, `model_provider = "local"`, `[model_providers.local]` with `name = "Local"`, `base_url = "<BASE>/v1"`, `env_key = "LOCAL_LLM_API_KEY"`, `wire_api = "responses"` (needs the Responses API) |
| **OpenCode** (`command -v opencode`) | `~/.config/opencode/opencode.json` **or** `opencode.jsonc` (edit whichever exists, keep plugins and comments, never create a second) | `provider.local = { npm: "@ai-sdk/openai-compatible", name: "Local", options: { baseURL: "<BASE>/v1", apiKey: "{env:LOCAL_LLM_API_KEY}" }, models: { "<MODEL_ID>": { name: "<MODEL_ID>", limit: { context: <ctx>, output: <max_tokens> } } } }`; set `limit` explicitly |
| **Hermes Agent** (runtime; `command -v hermes`) | `~/.hermes/config.yaml` | read the file's own shape first. Newer: a `custom_providers:` list item (`name`, `base_url`, `key_env` naming an env var, `models`) plus `model_aliases:`; prefer `key_env` so no key is written; repoint or remove `model_aliases` entries naming models no longer served. Older: `providers.local: { base_url: <BASE>/v1, api_key: <key>, api_mode: chat_completions, default_model: <MODEL_ID> }` and `model: { provider: local, default: <MODEL_ID>, context_length: <ctx> }` (key in file: `chmod 600`) |
| **OpenClaw** (runtime; `command -v openclaw`) | `~/.openclaw/openclaw.json` | `models.providers.local = { baseUrl: <BASE>/v1, apiKey: <key>, api: "openai-completions", models: [{ id: <MODEL_ID>, contextWindow: <ctx> }] }` (`chmod 600`) |
| **Pi** (`command -v pi`) | `~/.pi/agent/models.json` (`PI_CODING_AGENT_DIR`); `auth.json` alone means not configured | `providers.local = { baseUrl: <BASE>/v1, api: "openai-completions", apiKey: <key>, authHeader: true, models: [{ id: <MODEL_ID>, contextWindow: <ctx> }] }` (`chmod 600`) |
| **Mistral Vibe** (`command -v vibe`; config `~/.vibe/config.toml` *unverified*) | environment only | `VIBE_PROVIDERS` (JSON list: `name`, `api_base`, `api_key_env_var`, `api_style: "openai"`, `backend: "generic"`), `VIBE_MODELS`, `VIBE_ACTIVE_MODEL` |
| **Copilot CLI** (`command -v copilot`) | environment | `COPILOT_PROVIDER_BASE_URL=<BASE>/v1`, `COPILOT_PROVIDER_TYPE=openai`, `COPILOT_PROVIDER_WIRE_API=responses`, `COPILOT_PROVIDER_BEARER_TOKEN=<key>`, `COPILOT_MODEL=<MODEL_ID>` |
| **DeepSeek Harness `dsh`** (`command -v dsh`) | per tool *(unverified)* | `omlx launch dsh` |
| **Aider** (`command -v aider`) | `~/.aider.conf.yml`, `.env` | `OPENAI_API_BASE=<BASE>/v1`, `OPENAI_API_KEY=<key>`, `aider --model openai/<MODEL_ID>` |
| **Cline / Roo Code / Kilo Code** (VS Code extensions `saoudrizwan.claude-dev`, `rooveterinaryinc.roo-cline` (upstream archived 2026-07-03), `kilocode.kilo-code`) | VS Code storage (do not edit) | UI: provider **OpenAI Compatible**, Base URL `<BASE>/v1`, key, Model ID, **set the context window by hand**. Walk the user through it. Cline also has built-in Ollama and LM Studio providers |
| **Continue** (`Continue.continue`) | `~/.continue/config.yaml` | `models:` entry with `provider: openai`, `apiBase: <BASE>/v1`, `apiKey`, `model: <MODEL_ID>` |
| **Zed** (`/Applications/Zed.app`) | `~/.config/zed/settings.json` | `language_models.openai_compatible.local = { api_url: "<BASE>/v1", available_models: [{ name: "<MODEL_ID>", max_tokens: <ctx> }] }`; key entered in Zed's UI (Keychain) |
| **Goose** (CLI + desktop) | `~/.config/goose/config.yaml` | `OPENAI_HOST=<BASE>`, `OPENAI_BASE_PATH=v1/chat/completions`, `OPENAI_API_KEY=<key>`, or `goose configure` |
| **Crush** (`command -v crush`) | `crush.json` / `~/.config/crush/crush.json` *(unverified path)* | `providers.local = { type: "openai-compat", base_url: "<BASE>/v1", api_key: "$LOCAL_LLM_API_KEY", models: [{ id: "<MODEL_ID>", context_window: <ctx> }] }` |
| **Open WebUI** (web UI; container or `command -v open-webui`; ports 3000/8080) | its data volume | `OPENAI_API_BASE_URL=<BASE>/v1`, `OPENAI_API_KEY=<key>` apply only on **first launch**; on an existing install use Admin Settings, Connections (or `ENABLE_PERSISTENT_CONFIG=False`). In Docker use `host.docker.internal` instead of `127.0.0.1` |
| **Gemini CLI** (`command -v gemini`) | `~/.gemini/settings.json` | speaks the Gemini API only: use a translating gateway such as LiteLLM or skip it, and say so *(unverified)* |
| **Qwen Code** (`command -v qwen`) | `~/.qwen` | OpenAI-compatible env vars *(unverified)* |
| **OpenHands, Open Interpreter** | own settings | LiteLLM-style `openai/<id>` model plus base URL (`--api_base` for Open Interpreter) *(unverified)* |
| **LibreChat** (Docker; UI :3080), **AnythingLLM** (`/Applications/AnythingLLM.app`; :3001), **SillyTavern** (node; :8000) | own settings | custom/"Generic OpenAI" endpoint with base URL, key, model *(unverified here)* |
| **Osaurus**, **Raycast**, **Grok Build** | see the engine list / app settings | *(unverified)*; Osaurus is itself a server |
| **Cursor** (`/Applications/Cursor.app`) | `~/Library/Application Support/Cursor` | **cannot reach a local endpoint**: Cursor's own servers make the request, so `localhost` and LAN addresses fail; only a public HTTPS tunnel works, which exposes the inference port and sends code through Cursor's backend. Do not set it up by default; explain and proceed only if the user explicitly asks, with an authenticated tunnel. Tab completion never uses a custom model |

**Long tail** (detect from each README; local-endpoint support unverified): Codewhale, oh-my-pi, jcode, DeepSeek-Reasonix, vibe-kanban, Symphony, Prime Agent, eigent, cc-haha, Proliferate, Empryo, Amp, Droid, Windsurf, Kiro, Warp, nanobot, Khoj. For these, look up the project's own docs for "OpenAI-compatible" or "custom provider", say it is unverified, and test.

Config names come from each project's docs or, for oMLX-launchable tools (`claude`, `claude_desktop`, `codex`, `codex_app`, `copilot`, `opencode`, `openclaw`, `hermes`, `pi`, `vibe`, `dsh`), from the oMLX integration source read in October 2026. The weekly digest checks harness trackers and proposes new rows; add a row only after seeing the project's repo or README.

## Part: local-inference-updates-and-dashboard

Propose changes; never apply updates silently. Only report what the user has installed or runs.

### Update alerts (feed the weekly digest)

| Check | How | Alert when |
|---|---|---|
| MLX / mlx-lm | GitHub releases for `ml-explore/mlx` and `mlx-lm`, or `pip index versions mlx-lm` vs `pip show mlx-lm` (PyPI can be ahead of the "latest" tag: check both) | support for a model the user has or wants, a speed feature (quant mode, speculative decoding, batching), or a fix for something the user hit |
| llama.cpp | releases (`b1xxxx`), `llama-server --version` | a new architecture, Metal or flash-attention improvements, a relevant fix (builds ship almost daily: alert only on relevant changes) |
| Ollama | releases and blog; `ollama -v` | new MLX-supported models, backend/default changes, Modelfile or env var changes, security fixes |
| LM Studio | changelog, in-app prompt | runtime updates, new model support, API changes |
| New quants of installed models | each Model Inventory repo and the usual quantizers (mlx-community, unsloth, bartowski, lmstudio-community) | template/tokenizer fix, better quant of the same size, official update; show the size difference |
| macOS | `sw_vers`, Apple release notes, engine issue trackers | a release that changes Metal or GPU memory behavior or breaks the user's engine; advise waiting a week or two on a working machine. Multi-Mac RDMA over Thunderbolt needs macOS 26.2+. macOS updates are never automatic |
| Security advisories | GitHub Security Advisories for the user's engines | any advisory for an engine the user runs, **especially if the server listens beyond localhost**: urgent |

Alert format: `[urgent / recommended / FYI] [engine or model] [old -> new]`, then what changed (one line), why it matters for this Mac (one line), action (exact command or "wait"). Note the current version first so it can be rolled back (`pip install mlx-lm==<old>`, a previous Ollama installer).

### Scope and modes

Scope: (a) a better quant or newer revision of an installed model (fixed template, MTP-preserving conversion, better quant from a same or more trusted uploader) and (b) a patched runtime (MLX/mlx-lm, oMLX, vllm-metal, SGLang, llama.cpp, Ollama, LM Studio, DwarfStar, EXO).

| Mode (per model and engine) | Behavior |
|---|---|
| **Ask me first** (default) | prepare everything safe (download alongside, health check), then ask before switching |
| **Automatic** | do the full flow within the guardrails, report afterwards in one sentence |
| **Pinned** | never update; the digest may still mention newer versions; the exact revision/version is stored in the inventory |

Honor phrases like "pin Qwen 27B to this version", "auto-update llama.cpp only", "ask before any engine update"; write the mode to the Model Inventory.

### Update flow (zero downtime, old version kept)

1. **Guardrails (all must hold, else wait or ask):** no active use (no request in ~10 min, no agent session; engine activity stats such as oMLX `GET /admin/api/activity`; prefer the user's quiet window, default overnight), AC power for big downloads, disk rails pass with new and old copies both present, item not pinned.
2. **Check the source:** official org or known quantizer, license unchanged, safe format, release notes read for breaking config or cache-format changes (changing KV format invalidates cached prefixes).
3. **Download alongside and pass the download safety gate** (`local-inference-safety (Part: model-card-and-download)`): new weights in `<model>@<new-sha>`; new engine versions in a separate prefix or via the package manager without removing the old one; where impossible snapshot version number and config first. Record revision or version.
4. **Health-check the new one** on a side port or as a second model entry (`local-inference-run (Part: health-and-fixes)`), including ladder and quality eval and, for a new engine or power setup, the thermal test (`local-inference-run (Part: benchmarks)`).
5. **Decide as champion/challenger, then swap safely** (below). Re-derive configs with `local-inference-setup (Part: setup-and-sizing)` (a new quant changes `W`, KV, thus context and concurrency), back up the old configs, restart only when idle. Both versions' stored numbers make "not worse" a comparison, not a feeling.
6. **Keep the old version** (weights, configs, engine version note) **14 days** or until the user purges it, subject to disk rails; never silently delete the only known-good setup.
7. **Report** in one sentence ("Updated the Qwen 27B model to a fixed quant; it passed the test and runs 6% faster; the old one is kept for 14 days.") and log it in the known-good and champion/challenger logs.
8. **Auto-rollback** if the new setup fails the health check within 24 hours or the user says it got worse: restore weights, config and engine, re-run the health check, report.

### Champion / challenger

**Stage 1 gates (all must pass, else the challenger is dropped and nothing changes):** (1) fits the memory budget (R1/R3, preload gates, and every ladder rung the champion ran also fits); (2) download safety gate passed; (3) quality floor met; (4) card sheet cleared for the challenger and both D and O profiles benchmarked, compared with the champion's stored D and O.

**Stage 2, priority-weighted:** the user's #1 priority decides: the challenger must beat the champion on its metric by the **user-set margin (default 5%)**; #2 and #3 break ties and act as guards (not worse than 10% on either).

| Priority | Metric |
|---|---|
| Speed in interactive use | decode tok/s at the usual context (default 8K) and cached TTFT |
| Coding quality | coding eval pass rate (median of 3), speed as tie-break |
| Long documents | effective context and cold TTFT at 64K |
| Low memory / multitasking | peak memory at the user's context |
| General chat quality | mini-eval plus independently reproduced published scores (hype filter in `local-inference-setup (Part: digest)`) |

**No composite score** (for example accuracy x tok/s / TTFT): it hides which gate or priority failed and lets a fast, wrong model win. Gates, then priorities. Uncensored/abliterated challengers follow the same rules plus a fresh opt-in before any promotion.

### Safe swap (clients point at a stable alias, never at a raw id)

Every harness is wired to a **stable `model_alias`** (oMLX aliases are per-model and unique). A challenger must pass the compatibility gate and a load test before any alias is repointed; a model that is merely listed is never a challenger.

1. **Roomy Mac (both fit under `usable`):** start the challenger on a second port or as a second model with a temporary alias (`<alias>-next`), smoke-test (one-word prompt, a tool-call round trip, one prompt through each wired harness); while idle give the champion `<alias>-prev` and the challenger the stable alias; confirm with `GET /v1/models`; stop the second instance.
2. **Memory-tight Mac:** announce a brief outage (the load time), stop the champion, start the challenger under the stable alias, same smoke test; only when idle.
3. **Rollback:** champion weights, configs and alias record stay for the retention window; rollback swaps aliases back (or restarts the champion), re-runs the smoke test and logs it. A failed smoke test rolls back automatically.
4. Never swap during active use; never leave two models holding one alias.

### The weekly gated run

One gated run, not a pipeline: ingest (digest and hype filter) -> download and verify -> test (ladder, quality, health check) -> rank -> swap -> prune. It stops at the first failed gate and says which. The user's mode decides whether the swap waits for a yes. **Never** auto-update while the model is in use, a pinned item, across a major engine version or config-schema change without asking, or anything that would break the disk floor.

### Security checks for exposed servers

If any server listens beyond loopback: confirm why, require a strong key and a firewall or VPN, narrow CORS, treat any key pasted into chat or a log as burned (rotate; see `local-inference-safety (Part: secret-hygiene)`), and flag any advisory for that engine as urgent.

### Local inference dashboard (a Page in the user's Library)

Build it **only when asked** (the first session ends with an endpoint card, not a dashboard). Read the canvas/Page skill before the first Page write. Create the Page with the Page tools, refresh the **same** Page afterwards, show "last updated" at the top. The Page is a **view plus request buttons**: it runs nothing; every button sends the bot a request and the bot performs the action, asking for approval on the Mac for each command. Where a button cannot render, use a labeled link or "reply 'set this up'". The Page never stores secrets (keys redacted). If the Mac is offline, show the last known data with "I can't reach your Mac right now".

Refresh after each setup, update, benchmark, purge and weekly digest. Data sources: Model Inventory, health-check results, update records, engine stats (for oMLX `GET /admin/api/stats` and `/admin/api/models`), `df`/`du`.

### Panel 1: Installed models

| Column | Source |
|---|---|
| Model (name, uploader, quant, revision SHA) | Inventory |
| Size on disk; engine and version; last used | `du`, inventory, engine usage stats |
| Decode / prefill tok/s (cold and cached) at 1K / 8K / 32K / 64K / 128K / max, TTFT and peak memory per rung | context ladder, always recorded for every installed model, each with power source and pressure/swap state |
| Card sheet | exact repo id and revision, sheet date, counts of EXPLICIT / INFERRED / FALLBACK rows, C1-C8 state, link |
| Default vs optimized | headline prose decode, prefill and cold TTFT at the usual context, D and O side by side with delta; which is promoted |
| Fit labels | Large text processing ; Predictable coding duties ; Short and fast tasks ; Heavy-harness ready (`local-inference-run (Part: benchmarks)`) |
| Quality | coding pass rate, needle retrieval and effective context; refusal rate for opted-in abliterated models only |
| Thermal | start vs end tok/s, throttle % |
| Safety gate | pass/fail, revision SHA, date |
| Engine compatibility | lane from the card and load-test result ("not loadable in <engine>" when so) |
| Mode | pinned / auto-update / ask-first; known-good star |
| Buttons | **Health check**, **Run ladder**, **Pin to this version**, **Remove** (asks first) |

**Per-model detail view (opens from a row):** (1) a table, one row per rung: prefill cold, prefill cached, decode, TTFT cold, TTFT cached, peak memory; unfit rungs say "does not fit under the current plan"; n=1 rungs flagged. (2) A speed-vs-context chart: x = context size; lines for decode, prefill, TTFT cold and cached, peak memory on a second axis, with the usable-memory line drawn. (3) Fit labels with their evidence, quality beside the speed table, the thermal result. Cached numbers only for engines with prefix or SSD caching.

**D vs O view:** per rung a D column, an O column and a delta column (prefill; decode prose and list as separate rows with MTP accept rate and tokens per cycle; TTFT cold and cached; peak memory and swap); quality for D and O; thermal for both. Chart: two lines per metric (solid optimized, dashed default). Settings per run one click away (flat config, redacted launch flags, hashes, harness version). Deltas inside the tie band say "tie". Every group is shown for thinking-off and thinking-on when the model can think; cells show the median of >= 2 runs (runs on hover/detail); the page carries the state stamps (swap, pressure, apps over 2 GB by name, before/after) and interpretation note, the mode-affected table, the interleaved check result, and needles as strict / lenient.

### Panel 2: Best results and known-good configurations

Each entry stores everything needed to rebuild it exactly:

```
Name:            [e.g. "Qwen 27B: coding, 128K"]
Model:           [exact HF repo id, never a nickname] @ revision [commit SHA] (+ draft/MTP files and revisions)
Card sheet:      [path, date, source hashes, EXPLICIT/INFERRED/FALLBACK counts, mode (research / coding / tool use)]
Quant / format:  [e.g. 4-bit MLX]
Engine + version:[e.g. oMLX 0.7.x] ; macOS [version] ; chip/RAM [class]
Config files:    [saved copies: engine-wide + per-model, with the sizing inputs]
Default vs opt.: [D and O side by side with deltas, settings used, harness version, which is promoted and why; "tried, not promoted" entries stay]
Benchmark:       [full ladder (decode/prefill cold+cached, TTFT, peak memory per rung), fit labels, health-check result, date]
Quality:         [coding pass rate, needles per rung / effective context, refusal rate (opted-in only)]
Thermal:         [10-minute start vs end tok/s, throttle %, power mode, AC/battery]
Safety gate:     [pass, revision SHA, per-file SHA256, date]
Wired limit:     [value applied, macOS key used] ; Alias: [stable model_alias the harnesses use]
Notes / label:   [e.g. "UNCENSORED / ABLITERATED"; "starred"]
```

Buttons: **Roll back / re-download this exact working setup** and **Star** (starred entries are protected from purge). When the user says "go back to that model, it was working well", find the entry, restate it ("<model> 4-bit from <date>, <N> tok/s; restore it?") and on approval: (1) disk check; (2) re-download the **pinned revision** (`hf download <repo> --revision <sha>`) through the download safety gate; (3) reinstall the recorded engine version if the current one differs (or confirm compatibility); (4) restore the saved configs, backing up the current ones; (5) restart if needed, asking first; (6) run the health check; (7) report in one sentence. If the exact revision or engine version is gone, say so plainly and offer the closest alternative.

**Champion/challenger log:** one row per evaluation: date, champion and challenger (repo@revision, quant, engine), the gate results, the #1 priority metric for both with the margin, #2/#3 guard results, decision (promoted / kept champion / dropped), a **Roll back** button on promoted rows, and links to both sets of stored numbers.

### Panel 3: Disk hygiene

Shows free space, total model size, and **models unused for more than N days** (default 30, user-changeable) with sizes; orphans and caches (engine data directories whose engine is gone, unloadable packs, the engine SSD cache) sorted by size, marked regenerable or not. Buttons: **Purge selected** (shows the list, asks first, deletes weights only and **keeps configs and known-good records** so rollback can re-download) and **Keep**. **Auto-purge** is optional and **off by default**; when on it removes only models unused beyond the threshold and **never** a pinned, starred or known-good model, the running model, or the previous version held for rollback; it keeps all configs, reports each purge in one sentence and obeys the disk rails.

### Panel 4: News ticker

Newest items from the weekly digest and the watch list, most recent first: one-line headline, source and date, whether it fits this Mac (from the hardware profile), a one-line "how to run it" command for the user's engine marked as an estimate until benchmarked, and a **Set this up** button that sends the bot a request to run the first-deliverable pipeline for that model (including the user's priorities and uncensored opt-in). Vendor numbers are labeled as claims.

### Panel 5: Harnesses and endpoint

One card for the local endpoint (base URL, stable model alias, where the local key lives but never the key, which API shapes were verified) and a table of detected harnesses: wired or not, config file touched and its latest backup, first-turn prompt tokens and TTFT (cold, warm), last test result, buttons **Wire it**, **Re-test**, **Restore previous config**. A harness that cannot reach a localhost endpoint shows a note instead of a Wire button. Cloud keys never appear here.
