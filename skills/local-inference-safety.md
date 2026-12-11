GOLDEN RULE: never guess. Verify from actual files, engine source, or a measured run and cite it; otherwise label it UNVERIFIED with the command that would verify it.

**Secret hygiene first:** obey `local-inference-safety (Part: secret-hygiene)` before any command on the user's Mac. Never print secrets, tokens, keys or process environments; cloud API keys are never touched.

## Part: local-inference-secret-hygiene

Scope: Apple Silicon Macs. The only key this work may touch is the local inference server's own key; the user's cloud provider keys are never read, printed, copied, moved or changed.

**Rule zero: no secret value is ever printed, echoed, logged, quoted, summarized, or returned, not even partly (no prefixes beyond the public token-type prefix such as `ghp_`, `gho_` or `github_pat_`; no "last four").** This applies to the bot, to every helper or sub-agent it starts (paste this skill into their brief), to scripts it writes, and to any file the bot or its tools save. If a rule below conflicts with a convenient way to finish a task, the rule wins and the bot says what it could not check.

**Why this exists (generic incident).** A bot once located a running server with a process-listing command that prints each match **with its full environment** (`pgrep -fl <name>` on macOS does this). It also matched IDE helper processes that had inherited the user's shell environment, so a version-control token and two API keys landed in the bot's working log. Nothing was public, but all three had to be treated as exposed. The cause was not where the keys lived; it was a command that can print environments at all. The fix: make such commands unusable by policy, give safe replacements, and scan every output before it is shown.

### S.1 Banned commands (unless the output goes through `redact` or a hash, S.4)

Anything that can print a process environment, a credential store, or a config file's secret fields is banned in plain form. The bot lints its own command text against this list **before sending** and rewrites the command if it matches.

| Banned in plain form | Why it leaks | Use instead |
|---|---|---|
| `ps e`, `ps eww`, `ps -E`, `ps -wwE`, `ps aux eww` | Prints each process's environment (and `ps aux` prints full arguments, which can hold `--api-key` flags) | `ps -o pid,ppid,comm -p <pid>`, `ps -axo pid,comm` |
| `pgrep -fl`, `pgrep -a`, `pgrep -lf` | On macOS the long form prints the full command line **and environment** of every match | `pgrep -x <name>` (pids only); `ps -axo pid,comm` piped to `rg <name>` |
| `env`, `printenv`, `export -p`, `set`, `typeset`, `declare -p`, `compgen -e` | Dumps every exported variable | Existence check: `[ -n "$VAR" ] && echo set`; compare by hash (S.3) |
| `launchctl getenv <NAME>` for a name not on the allowlist, `launchctl print`, `launchctl dumpstate`, `launchctl procinfo` | Print service and session environments | Only `launchctl getenv` for known non-secret names: `OLLAMA_*`, `OMLX_*`, `HF_HOME`, `PATH` |
| `cat`, `head`, `less`, `rg`, `grep` on `.env`, `auth.json`, `credentials`, `.npmrc`, `.netrc`, `hosts.yml`, `~/.aws/*`, `~/.ssh/id_*`, `~/.docker/config.json`, harness auth files | Prints the secrets in them | `jq`/`plutil` with secret fields deleted (S.5); `grep -c`, `grep -l`, or `[ -f file ] && echo exists` |
| `security find-*-password ... -w`, `security dump-keychain`, `security export` | Prints the secret from Keychain | `security find-generic-password -s <svc>` **without** `-w` (shows attributes only), or pipe `-w` straight into `sha` |
| `gh auth token`, `gh auth status -t` / `--show-token`, `git credential fill`, `git config --list` (URLs can hold passwords), `git remote -v` unredacted | Prints tokens or credential-bearing URLs | `gh auth status` (prints accounts, mask the token line with `redact`), or `gh auth token ... \| sha` |
| `plutil -p`, `defaults read`, `cat`, `plutil -convert xml1 -o -` on LaunchAgent/LaunchDaemon plists or app preference domains that may have `EnvironmentVariables` or tokens | Plists carry environment blocks and tokens | `plutil -extract Label raw`, `plutil -extract ProgramArguments json` (check for flags first), or the plist run through the S.5 `jq` filter after `plutil -convert json -o -` and `del(.EnvironmentVariables)` |
| `docker inspect`, `docker exec <c> env`, `docker compose config` | Print container environments | `docker ps --format '{{.Names}} {{.Ports}}'` |
| `curl -v`, `curl -i`, `--trace`, `--dump-header` with auth headers; shell tracing (`set -x`, `bash -x`) in any script that touches a key | Echo the Authorization header or expanded variables | `curl -s -o /dev/null -w '%{http_code}'`; keep tracing off |
| `history`, `fc -l`, reading shell history or Cursor/IDE terminal logs wholesale | Old commands often carry keys | Do not read them; `rg -c` for a *specific* non-secret string at most |
| `ps` / `lsof -p` / `lsof -c <name>` with `-E`/`-F e` style environment output; `sysctl -a`, `system_profiler` dumps in logs | Mixed leaks and noise | `lsof -nP -iTCP -sTCP:LISTEN` (command names and ports only) |

### S.2 Mandatory pre-send lint and "never find a process by dumping processes"

1. Before every machine command, the bot checks the command text against S.1. A match means: rewrite with the safe replacement, or run it only inside `guard` (S.4) with a note to the user.
2. To locate a server, ask the port, not the process list: `lsof -nP -iTCP:<port> -sTCP:LISTEN`, then `ps -o pid,ppid,comm -p <pid>`. To check whether a named process runs: `pgrep -x <name>`.
3. Every discovery batch, health check, benchmark, config read and wiring step in every local-inference skill runs **inside the guard** (S.4). A batch that does not source it is not sent.
4. Helpers and sub-agents get S.1 to S.7 (this whole skill) pasted into their brief, and their output is scanned before it is relayed.

### S.3 Safe replacements (checks that never need the value)

- **Is a variable set?** `[ -n "$GH_TOKEN" ] && echo "GH_TOKEN set" || echo "GH_TOKEN unset"`. Never print the variable.
- **Are two keys the same?** Compare hashes: `printf %s "$A" | sha` and `printf %s "$B" | sha` (S.4), or `[ "$(printf %s "$A" | shasum -a 256)" = "$(printf %s "$B" | shasum -a 256)" ] && echo same`. Report only `same` or `different`, or the full SHA-256 if the user needs a fingerprint.
- **Which account owns a token?** Ask the tool that names accounts (`gh auth status`, passed through `redact`), not the tool that prints tokens. If a leaked token has to be matched to an account, match by hash against the local stores; **never call a remote API with a leaked token**.
- **Is something listening?** `lsof -nP -iTCP -sTCP:LISTEN`, `curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:<port>/v1/models` (add the auth header only through a variable that is never printed).
- **Which variables does a file define?** Names only: `rg -o '^(export )?[A-Z_]*(KEY|TOKEN|SECRET)[A-Z_]*=' file | sed -E 's/=.*//'` or `grep -c`.
- **Does a log show auth failures?** Count lines (`grep -c 'Invalid API key' server.log`); the engine logs a key fingerprint, never the key.
- **Ambient-secret audit (names only, the health-and-fixes skill, check 13).** Exported secrets in shell start-up files (`~/.zshenv`, `~/.zprofile`, `~/.zshrc`) are inherited by **every** process started from that shell, including IDE helpers and their log output. List the files and variable names (`rg -l`, names only) and tell the user that a keychain, a credential helper, or a per-tool launcher is safer. Never edit or move the user's credentials without asking.

### S.4 The mandatory redactor and output guard (exact code)

Define these once at the top of **every** command batch sent to a machine (the file is plain `zsh`/`bash`; macOS has `perl`). Every command in the batch is run as `guard <command...>` or piped into `redact`. `redact` replaces secrets in output; `secret_kinds` lists what kinds were found in the **raw** output; `guard` suppresses the whole output and returns 97 if any kind is found, so nothing sensitive is ever shown to the bot, a log, or the user. Over-redaction is intentional (for example `MAX_TOKENS=4096` is masked). Print hashes as `sha256:<hex>` and commit ids as `rev:<hex>` with no space, and they pass through unchanged.

```zsh
# secret-guard.sh: source this at the top of EVERY machine command batch (works in zsh and bash).
# redact: stdin -> stdout, secrets replaced. secret_kinds: stdin -> comma list of kinds found (empty = clean).
# guard: run a command; if its raw output holds a secret, print NOTHING from it, only the kinds, and return 97.
redact() {
  perl -pe '
    s{(://)[^/\s:@]+:[^@\s/]+@}{$1***REDACTED***@}g;
    s/\b(gh[opsur]_|github_pat_)[A-Za-z0-9_]{10,}/$1***REDACTED***/g;
    s/\bsk-ant-[A-Za-z0-9_\-]{10,}/sk-ant-***REDACTED***/g;
    s/\bsk-[A-Za-z0-9_\-]{16,}/sk-***REDACTED***/g;
    s/\bxox[abprs]-[A-Za-z0-9\-]{8,}/xox*-***REDACTED***/g;
    s/\b(AKIA|ASIA)[0-9A-Z]{12,}/$1***REDACTED***/g;
    s/\bhf_[A-Za-z0-9]{16,}/hf_***REDACTED***/g;
    s/\beyJ[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}/***JWT-REDACTED***/g;
    s/\b(Bearer|Basic)\s+[A-Za-z0-9._~+\/=\-]{8,}/$1 ***REDACTED***/gi;
    s/(-----BEGIN [A-Z ]*PRIVATE KEY-----).*?(-----END [A-Z ]*PRIVATE KEY-----)/$1***REDACTED***$2/gs;
    s/("[A-Za-z0-9_.-]*(?:key|token|secret|passw(?:or)?d|credential|auth)[A-Za-z0-9_.-]*"\s*:\s*)"[^"]+"/$1"***REDACTED***"/gi;
    s/([A-Za-z0-9_.-]*(?:KEY|TOKEN|SECRET|PASSW(?:OR)?D|CREDENTIAL)[A-Za-z0-9_.-]*\s*[=:]\s*)("[^"]*"|\x27[^\x27]*\x27|[^\s,;&"\x27]+)/$1***REDACTED***/gi;
    s/(?<!sha256:)(?<!rev:)(?<!commit )\b[A-Fa-f0-9]{40,}\b/***HEX-REDACTED***/g;
    s/(?<!sha256:)(?<!rev:)(?<!commit )(?<![\/\w.\-])[A-Za-z0-9+_\-]{40,}={0,2}(?![\/\w.\-])/***LONG-REDACTED***/g;
  '
}
secret_kinds() {
  perl -0ne '
    our %k;
    $k{"github-token"}=1  if /\b(?:gh[opsur]_|github_pat_)[A-Za-z0-9_]{10,}/;
    $k{"anthropic-key"}=1 if /\bsk-ant-[A-Za-z0-9_\-]{10,}/;
    $k{"sk-key"}=1        if /\bsk-[A-Za-z0-9_\-]{16,}/;
    $k{"slack-token"}=1   if /\bxox[abprs]-[A-Za-z0-9\-]{8,}/;
    $k{"aws-key"}=1       if /\b(?:AKIA|ASIA)[0-9A-Z]{12,}/;
    $k{"hf-token"}=1      if /\bhf_[A-Za-z0-9]{16,}/;
    $k{"jwt"}=1           if /\beyJ[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}/;
    $k{"bearer"}=1        if /\b(?:Bearer|Basic)\s+[A-Za-z0-9._~+\/=\-]{12,}/i;
    $k{"private-key"}=1   if /-----BEGIN [A-Z ]*PRIVATE KEY-----/;
    $k{"url-credentials"}=1 if m{://[^/\s:@]+:[^@\s/]+@};
    $k{"secret-assignment"}=1 if /[A-Za-z0-9_.-]*(?:KEY|TOKEN|SECRET|PASSW(?:OR)?D|CREDENTIAL)[A-Za-z0-9_.-]*"?\s*[=:]\s*"?(?!\*\*\*REDACTED)[^\s,;&"\x27]{12,}/i;
    END { print join(",", sort keys %k) }'
}
guard() {
  local out rc kinds
  out="$("$@" 2>&1)"; rc=$?
  kinds="$(printf '%s' "$out" | secret_kinds)"
  if [ -n "$kinds" ]; then
    printf 'SECRET-GUARD: ABORT. Output of "%s" contained: %s. Output suppressed. Run the incident procedure (S.7).\n' "${1##*/}" "$kinds" >&2
    return 97
  fi
  printf '%s\n' "$out" | redact
  return $rc
}
sha() { shasum -a 256 | awk '{print "sha256:" $1}'; }   # compare keys by hash, never by value
```

Usage: `guard lsof -nP -iTCP -sTCP:LISTEN`; `guard gh auth status`; `jq '...' file | redact`; `printf %s "$VAR" | sha`. A `guard` abort is **not** an error to work around: do not re-run the same command without the guard, and do not try to "just look at the raw output".

**Post-command scan (second line of defense).** The bot also scans every tool result it receives, and every file it is about to save or send, with the same patterns: GitHub tokens (`ghp_ gho_ ghu_ ghs_ ghr_ github_pat_`), `sk-` and `sk-ant-` keys, `xox[abprs]-` Slack tokens, `AKIA`/`ASIA` AWS ids, `hf_` Hugging Face tokens, JWTs, `Bearer`/`Basic` credentials, PEM private-key headers, credential-bearing URLs, and any `KEY|TOKEN|SECRET|PASSWORD|CREDENTIAL` assignment with a value. Any match means: **stop the task**, do not quote the match, and go to S.7. Before the bot finishes a session it also scans its working log and any notes or files it wrote, and shreds anything that fails.

### S.5 Reading configs without reading their secrets

- JSON: `jq 'del(.. | .api_key?, .secret_key?, .apiKey?, .token?, .password?, .auth?, .env?, .headers?, .Authorization?)' file | redact`. Widen the deletion list when a config uses other field names (check key **names** first with `jq '[paths(scalars) | map(tostring) | join(".")]' file`, which prints paths, not values).
- plist: `plutil -convert json -o - file.plist | jq 'del(.EnvironmentVariables)' | redact`.
- YAML/TOML/`.env`-style: print names only (`sed -E 's/=.*$/=<hidden>/'` or `rg -o '^[A-Za-z_.]+'`), never the lines.
- Writes: a config edit shows the user a diff with secret fields masked, writes the file with mode 600 when it holds a literal key, and never echoes the key back. **Freshness check first:** engines change faster than models, so before writing any engine config, look up the engine's latest release tag and changelog, README/docs and config schema or settings source at the installed and latest versions; never assume skill text is fresh (skills are a map of where to look, the live source is the truth); if the live source disagrees, follow it and tell the user what changed ("Step 0: freshness check" in `local-inference-setup (Part: engines-and-settings)`). Set a key by reading it from a file or a variable into the tool, not by typing it into a command line (command lines are visible in process listings).
- Extra-sensitive files are never opened by the bot at all unless the task is specifically to edit them and the user agrees: harness auth stores, `auth.json`, `credentials`, `.netrc`, `.npmrc`, SSH keys, browser profiles.

### S.6 Where a leak can still come from (check when designing a command)

1. **Arguments, not just environments:** a secret passed as `--api-key X` shows in `ps` argument output; use `comm`-only output.
2. **Inherited environments:** anything exported from a shell start-up file reaches child processes and IDE helpers; listing those processes is the dangerous part.
3. **Tool results saved to disk:** a leak persists on the bot's box until shredded (S.7 step 4).
4. **Verbose modes and errors** (`-v`, `--debug`, stack traces, `set -x`) echo headers, credential URLs and variables.
5. **Diffs and backups** can reprint secret fields; mask first. **Sub-agent briefs and summaries** can repeat a secret; scan them before relaying.

### S.7 Incident procedure (a secret was printed, logged, or saved)

In order, without waiting to finish the original task:

1. **Stop.** No further machine calls except those needed to contain the leak.
2. **Tell the user immediately**, same turn, plain language: *which credential* (variable or field name, service, account; never the value), *where it appeared*, *whether it left the machine or the bot's own log*, and what the bot did wrong in one sentence.
3. **Identify without exposing:** compare SHA-256 hashes against local stores (S.3), or go by service and variable name. Never call a remote API with the leaked value to see whose it is.
4. **Purge local copies:** find files holding the value by hash or name pattern (not by printing), then `shred -u` them on the bot's own box, or delete them on the Mac (secure overwrite is unreliable on SSDs, so rotation is the real fix); list what was removed. Never copy the value into another file.
5. **Recommend rotation** with the exact page below: create the new credential, update the places that use it (shell start-up file, keychain, harness `.env`), then revoke the old one. A loopback-only local engine key is the one case where the user may decide not to rotate; record that decision. Cloud, source-control and store credentials are never waived on the bot's own judgment.
6. **Record** an incident-log entry (kept by the bot, never on shared paths): date, command class (not the full command), credential name, service, account, first 8 hex of the SHA-256, where it appeared, what was purged, rotation status. No values, no partial values.
7. **Add the lesson:** if the command was not in S.1, add it to the banned list before continuing.

**Rotation pages** (create the new credential, update every place that uses it, then revoke the old one; consoles move, so confirm the current page and say if it could not be verified):
- GitHub: fine-grained PATs `https://github.com/settings/personal-access-tokens`, classic `https://github.com/settings/tokens`, `gh` OAuth grants `https://github.com/settings/applications`
- Anthropic `https://console.anthropic.com/settings/keys` ; OpenAI `https://platform.openai.com/api-keys` ; Hugging Face `https://huggingface.co/settings/tokens` ; Google AI Studio `https://aistudio.google.com/apikey` ; xAI `https://console.x.ai` (API Keys) ; OpenRouter `https://openrouter.ai/keys`
- Slack: the app page at `https://api.slack.com/apps` ; AWS: IAM console, Security credentials
- Local engine key (for example oMLX `api_key` / `secret_key`): the engine's settings or admin page, then update every harness that stores it
- Anything else: the service's own API-keys page

## Part: local-inference-model-card-and-download

Settings that are not read from the model's own card quietly cost speed and quality, and a nickname in a config or prompt can send another agent to the wrong build. This gate makes both impossible.

### Part 1: engine/format compatibility gate (before download)

A repo is built for one engine's format, and an engine will happily list a folder it cannot load. Check before download; prove by a load test before anything is pinned, aliased or wired.

1. **Read the card without downloading.** `curl -s https://huggingface.co/api/models/<repo>` gives `library_name`, `tags` and the file list (`siblings`). Read the README for lines naming an engine ("Engine requirement", "requires", "minimum version", "pre-release") and `config.json` for `model_type`. Note sidecar files that are not plain safetensors shards (for example a memory-mapped lookup table such as `ngram_table.bin`).
2. **Map to a lane:**

| What the card says | Lane |
|---|---|
| `library_name: mlx`, safetensors plus `config.json` whose `model_type` the engine supports | oMLX or MLX (mlx-lm, mlx-vlm): the normal path; check the engine's supported architectures or test a small sibling |
| `library_name: mlx-serve`, a README engine requirement naming mlx-serve, or single-file memory-mapped tables | **mlx-serve lane** (own app, port, version). Do not assume oMLX or mlx-lm can read it; oMLX's PLE SSD offload expects sharded PLE tensors, so such a pack fails to load there |
| `library_name: gguf` or `*.gguf` files | llama.cpp, Ollama, LM Studio (quant names like Q4_K_M, not MLX bits) |
| MTP or MTPLX in the name or README | an engine whose own README lists MTP for that build; check `mtp_num_hidden_layers` and that MTP tensors are in the files |
| `library_name: transformers`, no MLX or GGUF files | needs conversion; not zero-touch, pick a converted repo |
| README needs a newer engine version | same engine after an update, or another pack |
| Anything else | ask the user; never guess |

3. If the lane's engine is not installed and healthy, say so in one sentence and offer a separate lane on its own port or a different repo in a supported format. Never download a pack "to see if it works" when its card names a different engine.
4. **Budget with the right numbers:** for memory-mapped packs the card's *resident* size feeds the memory budget; the on-disk size feeds the disk check (a pack can be far larger on disk than resident).
5. **Load-test before pin or alias:** after the download safety gate, load with the engine's plain defaults (no pin, alias, offload, MTP or KV compression), answer one short prompt. Only a pass unlocks tuned settings, the stable alias, a pin and harness wiring.
6. **On failure:** do not pin, alias or wire. Record "downloaded, not loadable in <engine>", explain in plain words, and offer the right lane or (asking first) removal. A listing in `GET /v1/models` proves nothing.

### Part 2: model-card hard gate

**Inputs to fetch and read, for the exact repo and revision.** Save each source's URL, fetch time and SHA-256 of the text.

| # | Source | Why |
|---|---|---|
| 1 | The exact repo's model card (README) and file list (`https://huggingface.co/api/models/<org/repo>?blobs=true`) | recommended settings, engine requirement, sizes, license, known problems |
| 2 | `generation_config.json`, `config.json`, `tokenizer_config.json` / chat template | default sampling, context, MTP layers, template, stop tokens |
| 3 | Any engine-specific card, README or config (an mlx-serve pack's README and sample config, an oMLX build's notes, a Modelfile, the engine's docs for that model type) | engine flags, minimum version, stall timeouts, MTP and cache switches, memory notes |
| 4 | The source / abliteration / finetune card when the repo is a conversion, quant, finetune or abliteration (the finetuner's card is read first) | method, measured quality cost, unusual sampling (for example a repetition penalty) |
| 5 | The base model card | the vendor's thinking and non-thinking modes, tool-call parser, agentic settings |
| 6 | The installed engine's docs and `--help` for every flag the sheet will use | flags missing in the installed version are reported, not silently dropped |

If a source does not exist the sheet says "not published (URL tried)". If a fetch fails, retry once, then stop and tell the user; do not guess. Also read from the card: layers, KV heads, head dim, `layer_types`, `max_position_embeddings`, rope scaling, quantization, license, file sizes and the commit SHA to pin.

**The card settings sheet.** One file per model next to its config (`<model>.card-sheet.md`), exact repo id and revision SHA at the top. Every row has: setting, value, **class**, source URL, a verbatim quote (25 words or fewer) and where it is applied (file and key, or flag).

- **EXPLICIT:** the card states the value in words or code. Quote it.
- **INFERRED:** derived by the bot; state the reasoning in one line. Shown to the user; first to be tested in the A/B.
- **FALLBACK:** nobody states it; a labeled rule or default fills in. Never where an explicit value exists.
- **UNKNOWN:** unverifiable; listed under "unknown / needs a test", each becomes an A/B or one-request test rather than a guess.

**Rows to cover** (write "not stated" rather than omit):
- Sampling, separately for thinking and non-thinking: `temperature`, `top_p`, `top_k`, `min_p`, `presence_penalty`, `frequency_penalty`, `repetition_penalty`, `max_tokens` guidance.
- Reasoning: the on/off switch name (`enable_thinking`, a chat-template kwarg), **the default state when the request sends nothing (probe it with one request that sends no thinking field)**, `reasoning_effort` and its accepted levels, the reasoning budget, the reasoning parser, and a **"mode affected" tag on every row: thinking-off, thinking-on, or both**.
- Context: recommended and maximum, rope/YaRN notes, what the engine caps it to.
- Speculative: MTP / draft on or off, draft tokens or adaptive depth, which workloads it helps or hurts.
- Engine: every flag named (cache sizes, prefill chunk, KV bits, wired or memory mode, concurrency), **minimum engine version**, **stall/idle timeouts**.
- Template and tools: chat template source, tool-call parser, stop tokens, system-prompt notes.
- Memory: resident and on-disk sizes, mapped tables, peak memory, what will not coexist.
- Mode table: which settings change between research, coding and tool use (for example "MTP off for tool calling"), each with its source.

**Traps**
- **A card can be stale against the engine** (a card says MTP is opt-in while the installed engine's `--help` says it is default). Record the engine's own output as a source; when it contradicts a card, show both and test, do not assume.
- **A server setting is not a per-request setting.** Many cards give two sets (thinking, non-thinking) while the engine has one server default. The "applied in" column says **server flag** or **per-request field** (`chat_template_kwargs`, `reasoning_effort`, `presence_penalty`), and the hand-over tells each harness which to send.
- **Results from another build are not card statements.** A tool-calling result measured on a different build is a hypothesis here: INFERRED or UNKNOWN until the A/B shows it.
- **A pack can default thinking OFF**, so a thinking setting may change nothing you measure: with no `chat_template_kwargs` the server may return no reasoning block, and the reasoning budget, thinking sampling set and thinking `max_tokens` never touch the standard thinking-off scripts. A first A/B can then "find" speed differences that are pure Mac-state variance. A setting that only affects thinking-on is tested with thinking-on runs, and every A/B reports each change under the mode it really affects.

**Precedence when sources disagree:** sampling: finetuner's card, then the exact repo's card, then the base card, then `generation_config.json`. Engine flags and versions: the engine-specific card first. Write the conflict into the sheet with both sources, choose the winner by this order, and make the loser an A/B candidate. Behavior-changing conflicts (thinking budget, MTP, sampling) are shown to the user in plain words.

**Which mode?** The ranked priorities pick the mode row (coding and tool use -> agent mode; research -> research mode; long context -> the long-context notes). If one model serves two modes, write two optimized profiles and A/B each.

**Blocking checklist** (one line per item with its evidence; any unticked item blocks configuring, tuned load tests, benchmarks, aliasing, pinning and wiring):
- [ ] **C1 Exact identity:** `org/repo` and revision SHA recorded; the card fetched is that repo's (not a sibling build, base model or mirror).
- [ ] **C2 All sources read:** the six inputs saved with URL, time and hash; missing ones marked "not published".
- [ ] **C3 Sheet complete:** every row filled or "not stated"; every EXPLICIT row has URL and quote; every INFERRED row has reasoning.
- [ ] **C4 No carry-over:** every config value traces to a sheet row; a diff against the previous model's or run's config is shown and any value that survived unchanged is re-confirmed against this card. A saved sheet for the same repo and revision may be reused only after re-fetching the sources and confirming unchanged hashes.
- [ ] **C5 Mode chosen:** the mode table is resolved for the user's priorities.
- [ ] **C6 Engine requirements met:** minimum engine version, required flags and stall timeouts satisfied (Part 1).
- [ ] **C7 Exact id everywhere:** the repo id is in the config header, the sheet, the hand-over card, the dashboard entry and every note or prompt for another agent. A nickname or alias appears only beside the repo id. Client configs use the full repo id as `model` when `GET /v1/models` lists it that way.
- [ ] **C8 A/B plan built:** the default and optimized profiles are defined from the sheet before any benchmark; each changed setting is tagged with the mode it affects; thinking-on runs are planned for every thinking-on-only setting.

**Prompts and notes for another agent** (a CI runner, a second Mac, another bot) start with `Model (exact): <org/repo> @ <revision> (served as <alias>)` then "Do not substitute any other build", and carry the sheet's settings or its path, not a summary from memory. Lint before sending: the exact repo id is present and no nickname stands alone.

### Download safety, disk rails and safety/privacy

### Safety and privacy rules

- **Keep servers on `127.0.0.1`** unless the user explicitly asks to serve their network. Local servers usually have no authentication. For LAN access: home network only, no port forwarding to the internet, an authenticating reverse proxy or a VPN in front, a key, and a firewall note. Run the security checks in `local-inference-run (Part: updates-and-dashboard)` if any server is reachable beyond localhost.
- **Trusted sources only:** the model's official organization, well-known quantizers (mlx-community, ggml-org, unsloth, bartowski, lmstudio-community), Ollama's official library, LM Studio's catalog. Check the repo matches the official name; be wary of look-alike names, brand-new accounts, few downloads.
- **Safe formats only:** `safetensors` and `GGUF`. Avoid pickle (`.bin`, `.pt`, `.pkl`, `.ckpt`). No `trust_remote_code` unless the user has read the code and trusts the repo.
- **License:** check it before recommending (commercial use, redistribution, size thresholds) and put it in every digest entry.
- **Privacy:** prompts stay on the Mac, but logs, shell history, synced chat apps and tools a model may call (web, files, shell) can leak or act. Give agents the narrowest folder and tool access and ask before enabling write or shell access. Never paste secrets into prompts or synced config files.
- Prefer published quants from trusted quantizers; convert (`mlx_lm.convert`, `llama-quantize`) only when none exists. A converted output has no upstream hash: record your own SHA-256, the source revision and the tool version, and run the ladder and quality eval before use.

### Disk-space rails (every download)

1. `df -h /` (and the model volume) before every download, compared with the download size.
2. After the download keep at least **50 GB or 15% of the disk free, whichever is larger, never more than 100 GB** (a 15% floor on a 4 TB disk would block every download). Otherwise stop and tell the user.
3. Budget real size plus temporary space (conversion or quantization needs about 2-3x the model size while it runs). For memory-mapped packs the on-disk size drives the disk check, the resident size drives the memory budget.
4. **Ask before downloads over ~20 GB and always before deleting.** List what would go, with sizes, and wait for a yes.
5. Never delete a model in use, or the only copy of a custom or converted model.
6. Report disk use in every "done" message.
7. **When free space is below the floor, list the biggest reclaimables first:** models unused for 30+ days, engine data directories with no installed engine, unloadable packs, and the engine's SSD cache (oMLX `cache/` grows with every long-context run, past 140 GB in one ladder). Sort by size, mark regenerable (caches) vs not (only-copy weights), ask before deleting. Also check that every model the engine lists still has files on disk: a model can be loaded in memory with its files gone and is lost on restart or Reload, so do not restart or press Reload until files are confirmed or re-downloaded, and tell the user first.
8. Defaults: minimum buffer as above, ask over 20 GB, auto-cleanup never (always ask), model storage on the internal SSD unless the user names another path (an external SSD must be mounted before the engine starts).

**Where engines keep weights (read the engine's own help or list output, never assume):**

| Engine | Default location | List / size | Remove |
|---|---|---|---|
| Ollama | `~/.ollama/models` (`OLLAMA_MODELS`) | `ollama list`; `du -sh` | `ollama rm <model>` |
| mlx-lm, HF tools | `~/.cache/huggingface/hub` (`HF_HOME`, `HF_HUB_CACHE`) | `hf cache ls`; `du -sh` | `hf cache rm <revision or repo>` |
| llama.cpp | files passed with `-m`; `-hf` goes to `~/Library/Caches/llama.cpp` | `du -sh` | delete the `.gguf` after a yes |
| LM Studio | `~/.lmstudio/models` | My Models; `du -sh` | delete in the app |
| mlx-serve | `~/.mlx-serve/models/<org>/<repo>` | `mlx-serve list`; `du -sh` | delete the folder after a yes (`test -L` first) |
| oMLX | `~/.omlx/models` (its own folder only; it lists every folder in it; it also reads the HF cache) | admin models list; `du -sh` | admin UI, or delete after a yes |

**Duplicates:** GGUF and MLX are different files, so keep only the format the chosen engine uses. Several engines can read one GGUF (point `llama-server -m` at the LM Studio file). Ollama stores hashed blobs; import with `FROM /path/model.gguf`, then remove the other copy after a yes. Keep an inventory with a last-used date and suggest cleanup after 60+ days, old quants first. **A non-oMLX engine's weights never live in `~/.omlx/models`** (oMLX would list and cache a failed load); relocation rules are in `local-inference-setup (Part: setup-and-sizing)`.

### Download safety gate (hard gate: failure means no config and no promotion)

Runs on every download, update and conversion before any config is written, any engine loads the file or any alias is repointed. Before any engine config is then written, run the freshness check: the engine's latest release tag and changelog, README/docs and config schema at the installed and latest versions; follow the live source over skill text and tell the user what changed ("Step 0: freshness check" in `local-inference-setup (Part: engines-and-settings)`). On failure move the files to a quarantine folder (do not delete without asking) and give the user one plain sentence. Downloads: `hf download <repo> --revision <sha> --local-dir <dir>`; if the xet backend stalls, `HF_HUB_DISABLE_XET=1` resumes the partial file, and delete the orphan `*.incomplete` blob afterwards.

1. **Pin the revision:** resolve the repo to a commit SHA first and download exactly that.
2. **Refuse pickle weights** (`.bin .pt .pth .pkl .pickle .ckpt` in the weight set).
3. **Refuse `trust_remote_code`:** `auto_map` or `model_file` in `config.json`, or custom modeling `.py` files, fails the gate unless the user approves after reading the code; approval is per repo and revision and recorded.
4. **Verify SHA-256 against Hugging Face's LFS hash:** published hash from `HfApi().model_info(repo, revision=sha, files_metadata=True)` (each LFS file's `lfs.sha256`; equals the `X-Linked-ETag` of `resolve/<sha>/<file>`); compute `shasum -a 256` and compare, and compare size. One mismatch: delete that file and re-download once; a second mismatch fails.
5. **Parse the safetensors header** without loading tensors: first 8 bytes little-endian length N (non-zero, under 100 MB, fits the file), then N bytes of JSON; each tensor has a known dtype, non-negative integer shape, byte span = product(shape) x dtype size, spans contiguous and non-overlapping and exactly filling the rest of the file; sharded repos' `model.safetensors.index.json` lists only existing shards. GGUF: check the `GGUF` magic and version and that the tensor table fits the file (`gguf-dump` or the `gguf` package).
6. **Record** repo, revision, each file's hash, size, pass/fail, date in the Model Inventory. Unconfirmed items are never written as "verified".

**Engine-side remote code: exo (VERIFIED from source, exo v1.0.71 fd707de and main a60b956; research 2026-12-10).** The gate above checks the files you download; exo can still execute code from a model folder on its own:
- `ModelCard.trust_remote_code` defaults to **True** (src/exo/shared/models/model_cards.py:150 @v1.0.71, :201 @main). 0 of 138 built-in TOML cards set it at v1.0.71 (0 of 176 at main), so every built-in card is True; only custom cards from `POST /models/add` are False (:228 / :288). The tokenizer load passes the card value (src/exo/worker/engines/mlx/utils_mlx.py:293, 336, 404-408 @v1.0.71; 367, 388, 413 @main); constants.py:16-17 is `TRUST_REMOTE_CODE: bool = True`.
- No flag at all: for model ids containing `kimi-k2`, exo `exec`s the model folder's `tokenization_kimi.py` and `exec_module`s `tool_declaration_ts.py` (utils_mlx.py:354-386 @v1.0.71; models/kimi/tokenizer.py:35,46 @main), and `AutoImageProcessor.from_pretrained(..., trust_remote_code=True)` is hard-coded (vision.py:352-353 @v1.0.71; :55 @main).
- `model_file` exec: v1.0.71 pins the mlx-lm fork `rltakashige/mlx-lm` commit c7010341 (pyproject.toml:80, uv.lock:398), whose `load_model` imports and runs the file named by `config.json` `model_file` with no trust gate (fork utils.py:325-332). main pins upstream mlx-lm 6b572ab (pyproject.toml:86, uv.lock:1422-1424), which refuses it unless `trust_remote_code` is passed (utils.py:415, 458-465), and exo main does not pass it (utils_mlx.py:199).
- Rule: for exo, pass the download safety gate first on a model you downloaded yourself at a pinned revision (`hf download <repo> --revision <sha> --local-dir <staging>/<org>--<name>`, then `verify_download.py`), and check the folder before it goes under a directory in `EXO_MODELS_READ_ONLY_DIRS`. Read-only check: `ls <dir>/*.py; python3 -c "import json,sys;d=json.load(open(sys.argv[1]+'/config.json'));print('model_file' in d,'auto_map' in d)" <dir>`.

Reference implementation of steps 2-5 (safetensors only; GGUF needs the step 5 check):

```python
# verify_download.py: the download safety gate. Usage: python3 verify_download.py <repo> <revision-sha> <local-dir>
import hashlib, json, math, pathlib, struct, sys
from huggingface_hub import HfApi

DTYPE_BYTES = {"F64": 8, "F32": 4, "F16": 2, "BF16": 2, "F8_E4M3": 1, "F8_E5M2": 1, "I64": 8, "I32": 4,
               "I16": 2, "I8": 1, "U64": 8, "U32": 4, "U16": 2, "U8": 1, "BOOL": 1}
PICKLE = (".bin", ".pt", ".pth", ".pkl", ".pickle", ".ckpt")

def sha256(path, buf=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(buf):
            h.update(chunk)
    return h.hexdigest()

def check_safetensors(path):
    size = path.stat().st_size
    with open(path, "rb") as f:
        n = struct.unpack("<Q", f.read(8))[0]               # header length, little-endian u64
        if n == 0 or n > 100_000_000 or 8 + n > size:
            return "implausible header length"
        header = json.loads(f.read(n))
    header.pop("__metadata__", None)
    spans = sorted((v["data_offsets"][0], v["data_offsets"][1], k) for k, v in header.items())
    pos = 0
    for a, b, k in spans:
        t = header[k]
        if t["dtype"] not in DTYPE_BYTES:
            return f"unknown dtype {t['dtype']} in {k}"
        if any((not isinstance(d, int)) or d < 0 for d in t["shape"]):
            return f"bad shape in {k}"
        if a != pos or b < a:
            return f"gap or overlap at {k}"
        if b - a != math.prod(t["shape"]) * DTYPE_BYTES[t["dtype"]]:
            return f"byte size does not match shape and dtype in {k}"
        pos = b
    if pos != size - 8 - n:
        return "tensor data does not fill the file"
    return None

def main(repo, rev, folder):
    folder = pathlib.Path(folder)
    info = HfApi().model_info(repo, revision=rev, files_metadata=True)
    problems = []
    names = [s.rfilename for s in info.siblings]
    problems += [f"pickle weights present: {n}" for n in names if n.lower().endswith(PICKLE)]
    cfg = folder / "config.json"
    if cfg.exists() and "auto_map" in json.loads(cfg.read_text()):
        problems.append("repo ships custom code (auto_map): needs trust_remote_code, ask the user")
    for s in info.siblings:                                    # LFS files carry a published sha256
        local = folder / s.rfilename
        if not local.exists():
            if s.rfilename.endswith((".safetensors", ".gguf")):
                problems.append(f"missing {s.rfilename}")
            continue
        if s.size is not None and local.stat().st_size != s.size:
            problems.append(f"size mismatch {s.rfilename}")
        elif s.lfs is not None and sha256(local) != s.lfs.sha256:
            problems.append(f"SHA256 mismatch {s.rfilename}")
        if s.rfilename.endswith(".safetensors"):
            err = check_safetensors(local)
            if err:
                problems.append(f"{s.rfilename}: {err}")
    print(json.dumps({"repo": repo, "revision": rev, "passed": not problems, "problems": problems}, indent=2))
    sys.exit(1 if problems else 0)

if __name__ == "__main__":
    main(*sys.argv[1:4])
```

Read the source the user cites first: when the user links a post, thread, blog or release note about a model, read it in full (plus every link in it and the author's replies in that thread) before reviewing the model. An author's direct hardware recommendation outranks your own pick, and the method write-up (how the model was made, which build was benchmarked, recommended sampling) goes into the settings sheet and the quality checks.

Expand context before choosing a build or engine: find out why this model exists (who made it, with what method, for what hardware, announced where) by reading the release post and thread, the author's site/blog/GitHub, every sibling repo and the base model card. The engine is the one the author built and recommends for Apple Silicon (e.g. mlx-vlm for an MLX build converted with mlx-vlm); never default to llama.cpp/GGUF or a CUDA-format repo when the author ships a native MLX build. Use the author's own quality checks as the post-quant gate.
