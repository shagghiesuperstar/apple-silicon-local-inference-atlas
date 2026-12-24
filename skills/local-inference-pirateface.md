---
name: local-inference-pirateface
description: >-
  Use when a local model download on an Apple Silicon Mac is large, stalled,
  gated or removed from Hugging Face, or the user asks about Pirate Face
  (pirateface.co), P2P/torrent model downloads, seeding models they already
  have, Smart Seeding / Seed Fleet, the Pirate Face settings page, privacy on
  Pirate Face, or making a Mac a reliable seeder. Covers intake questions,
  recommendations, the fully automated setup the bot runs, the settings and
  privacy reference, and troubleshooting.
---
## Part: local-inference-pirateface

GOLDEN RULE: never guess. Every fact below was read on Dec 14, 2026 (America/Chicago), and the CLI facts were checked again on Dec 15, 2026 for pf 0.3.3 and on Dec 18, 2026 for pf 0.3.4 to 0.3.6, from Pirate Face's live site, its JS and i18n bundles, its public API, its agent files, PyPI, the pirateface_cli GitHub repo at tags v0.3.1, v0.3.3, v0.3.4, v0.3.5 and v0.3.6, the qBittorrent and Transmission sources/docs at their pinned releases, or measured on a test Mac (Dec 11-13, 2026) or on Grok Bot's Linux box. Each fact names its source. Anything not confirmed is labeled UNVERIFIED with the command that would verify it. Re-check the live sources before use (Step 0): the CLI shipped 13 releases between Dec 11 and Dec 18 (0.2.45 to 0.3.6), and the settings page changed after Dec 11.

**The user is not a terminal person.** The bot runs every command itself on the Mac (Shell with the Mac's machineId, inside the secret guard). The only things handed to the user are true human steps (sign in, claim a handle, generate a key, privacy toggles, macOS permission prompts, a router or VPN port setting), each as a direct link plus numbered click steps. Secrets (the pfct_ key, a client password) are collected only through the bot's masked secret-request card and written straight to a mode-600 file; never pasted in chat, never typed into a terminal by the user, never echoed. Load local-inference-secret-hygiene first and run every Mac batch inside its guard (scripts/pf_preflight.sh embeds a copy with Pirate Face patterns: pfct_ keys and keyed tracker URLs).

---

### 1. What it is

Pirate Face (https://pirateface.co) lists open-weight models as checksum-verified BitTorrent magnets. "Pirate Face does not host weights. Every model is a checksum-verified magnet link that peers keep alive even if this site disappears." (site banner, i18n disclaimerBanner.body). For models still on Hugging Face it adds Hugging Face as a web seed, so a torrent downloads even with 0 peers (FAQ web-seed.a1). Removed models that live on through peers are marked Rescued (FAQ model-downloads.a2).

- **CLI:** PyPI `pirateface`, MIT, Python >=3.12,<3.14. Latest **v0.3.10** (PyPI upload Dec 22, 2026, 12:01 PM CST; git tag v0.3.10 = rev:a5d998b4b16c25c90897c2efc45586b424d505f6; wheel sha256:59da8056547f08b3fcaa8f4c4ef0b631e7fdd9ede49479b5b472936f70fba8d8; sdist sha256:949c2a7592069b8d178143be4db51659134ad6fcd9a6fe103c080af9775b351c; requires-python still >=3.12,<3.14). Before that: v0.3.9 (Dec 22, 10:39 AM CST, rev:ac5adad9e01ba3ff6bc79c22129279252f56c6f9; wheel sha256:14e9d8a024a3bb50fcef17af89678a3b3a95d99ee846f348340fd64ca52302b8), v0.3.8 (Dec 22, 8:39 AM CST, rev:96f5a842f3ea2cf93510798d794e68ff537586ba; wheel sha256:a09eca6a6b3c8b2bb9e96441eb65b5e741c9a4a1721a5cfb8fd718cb551906ec), v0.3.7 (Dec 21, 9:23 AM CST, rev:dbe2bb8a6d6e51b8195cf02f137621cfd4234a5a), v0.3.6 (Dec 18, 9:32 AM CST, rev:d4980a4763055fb79f530416c53fe79fa1e5b620), v0.3.5 (Dec 16, 4:05 AM CST, rev:2421560afc2626a70127f5fa242b1613ed4d1d68), v0.3.4 (Dec 16, 3:25 AM CST, rev:7402c6581e60c6855673432a28ab3095a252415e), v0.3.3 (Dec 15, 5:10 PM CST, rev:35fae6f085dda6e60e55bf2b32e6b7f3c2f63113), v0.3.2 (Dec 14, 6:45 PM CST, rev:9c5c4e1c6b9903b629f39f5c4164793055dd0df3) and v0.3.1 (Dec 14, 12:17 PM CST, rev:7b5c814cdb1cadad829eb2f97d4c2ac52bb46dc0). Dependencies: huggingface-hub>=2.0, libtorrent>=2.0, tqdm, and resumablesha256==1.0 on darwin arm64/x86_64 (PyPI requires_dist).
- **Free, no account needed** to browse, download or seed an existing torrent (FAQ why-register.a1). An account + handle + Community torrent key (pfct_) is needed for: `pf seed` (it loads the key first, seed/command.py `seed()`), `pf submit`, `pf work`, `pf restore`, and earning points (skill.md "Account and key"). Smart Seeding runs without a key; with a saved key its heartbeat carries it (fleet/heartbeat.py `send()`).
- **Scale (GET /api/stats/totals, scrape Dec 14, 2026, 12:25 PM CST):** 197,910 listed models, 28,386 tracker torrents, 41,193 tracker seeds, 16,305 more via DHT ("dhtMore", a new field). Dec 10 was 167,486 / 24,819 / 31,924.
- **ZK Inference ("Private chat", /inference)** is paid *cloud* inference: USDC on Base only, credit tied to an API key kept only in that browser ("Lose the key and you lose its credit", "Can't be withdrawn"), requests go through "a sealed Intel TDX enclave, which hides personal details before OpenRouter sees them" (i18n privateChat.*). It does **not** anonymize torrenting. Out of scope for local inference.

### 2. What changed recently (dated)

| When (CST) | Change | Why it matters here |
|---|---|---|
| Dec 11, 2:24 AM | pf 0.2.45: `--hashing-threads` for seed/submit | faster packaging of sharded models |
| Dec 12, 8:53 AM | pf 0.2.46: **Smart Seeding** (`pf smart-seed --budget`, first named "fleet") | new way to contribute: pledge disk, pf picks scarce files |
| Dec 12, 6:50 PM | pf 0.2.48: `pf seed --budget SIZE` = Smart Seeding | same command, two spellings |
| Dec 13, 9:04 AM | pf 0.3.0: **linked files are rechecked before seeding, and that recheck needs qBittorrent** (#356); spill client backend (#344); key file forced 600/dir 700 on every write (#370); `pf restore` prompts before uploading (#371) | Transmission-only Macs can no longer `pf seed org/model FOLDER` a listed model from existing files |
| Dec 14, 12:17 PM | pf 0.3.1: **refuses gated/private repos** and asks for the submission terms before seeding (#381); LSD off, **PF_NO_INCOMING** (#389); **PF_NO_UPLOAD / PF_MAX_UPLOAD_RATE / PF_NO_DHT** env vars, also in hook mode (#382); `pf restore` stays inside the named folder (#386); Smart Seeding keeps higher-priority holdings (#397) | quieter defaults, safer seeding, upload caps for long-running Python processes |
| Dec 14, 6:45 PM | pf 0.3.2: repo@revision packs are named **`<org>--<repo>@<commit_12>`** (Canonical Packing Standard v1.1, #417; _internal/folders.py `packing_name`); a local folder pack keeps its folder name | a new pack of the same repo@revision gets a different infohash than an older v1.0 listing; check_listing.py compares file hashes, not the name, so it is unaffected |
| Dec 15, 5:10 PM | pf 0.3.3: **`--accept-terms TERMS_ID`** on `pf download` and `pf seed` for terms-gated listings (#411, cli.py:233-237 and 299-303); **`pf seed` never removes a torrent qBittorrent already had**, it stops with "qBittorrent already has this torrent … pf will not add or remove it" (#414 fixes #403, seed/clients/qbittorrent.py:38-41, 223-234); Smart Seeding: a hash check is no longer a stall and the manifest is saved after each fetch (#415 fixes #401), empty sparse files are no longer recorded as partials (#406), failed fetches drop their torrent (#407); concurrent atomic writes isolated (#395). Release notes v0.3.3 | the license-terms flow is now a pf flag, not a hand-built URL; seeding into a qBittorrent that already has the torrent is safe |
| Dec 16, 3:25 AM | pf 0.3.4: new `pf seed --dual-seed [repo_id \| --mine] [--dry-run]`: hardlinks a Packing 1.0 torrent's payload files into `<save_path>/<org>--<repo>@<commit_12>/` and adds its Model Packing Standard v1.1 twin alongside, added paused, rechecked, and started only at 100%; the 1.0 torrent is never removed (qBittorrent/spill; #422, seed/dual_seed.py) | a Mac already seeding v1.0 listings can seed the v1.1 twins too, with no data copied and the old swarm kept |
| Dec 16, 4:05 AM | pf 0.3.5: `--dual-seed` upgrades smallest first, batches by RAM headroom, and takes `--limit N` and `--max-ram-gb GIB`; rechecks run one at a time (#430). Smart Seeding: per-infohash save folders (#400) and held torrents re-added at startup (#405) (#427) | the two Smart Seeding data bugs from Dec 15 are fixed; dual-seeding a big library can be done in small batches |
| Dec 18, 9:32 AM | pf 0.3.6: new `pf status [--json]` (hook settings, site reachability, cache use, offline index state, Smart Seeding state, and `key configured` / `key not set`, never the key; status.py); **stale-torrent warning** on `pf download` and `pf seed`: a `stale` line when the torrent differs from the listed revision, warning only, never stops anything (#452, client/freshness.py); `pf download` tries the **per-file swarm** first for v2 files of 1 MiB or more (`/api/files/<root>`), and falls back to the model torrent if the site has none, the file is not shared by another upload, the swarm stalls, or any per-file error (#428, client/torrent/per_file.py); packing leaves out `.ppk .p12 .pfx .kdbx` credential files (#443, _internal/skip.py:10); **NAT-PMP disabled** as well as UPnP (#468, client/torrent/session.py:39-42; README: "UPnP and NAT-PMP port mapping are both disabled"); Smart Seeding asks for its plan with POST, counts files its manifest does not list and asks at startup whether to delete or keep them (`--unrecorded ask\|delete\|keep`; #438, #439), and fetches the planned .torrent by infohash so HF web seeds stay attached (#471 fixed, #473); torrent client login warns when credentials would cross the network unencrypted (#459); a bad timeout env value falls back to the default (#464); Docker image and compose for `pf work` / `pf smart-seed` (#436). Release notes v0.3.6 | a `stale` warning means a listing/torrent mismatch: run check_listing.py before seeding; download-only clients still open no port |
| Dec 21, 9:23 AM | pf 0.3.7: `pf seed` accepts Hugging Face shared blob store symlinks (`<cache>/blobs/<2-hex>/<hash>`, huggingface_hub >= 2.7), fixing "links outside the model folder" (#450, closes #449; seed/package.py `_allowed_link`); new `--stats-dir PATH` on `pf seed --budget SIZE` and `pf smart-seed`: writes live Smart Seeding JSON to `PATH/smart-seed-PID.json` every two seconds, owner-only, outside the seed dir (snapshots contain infohashes, keep private; #496); `pf work --drain [--name NAME]` stops a local worker after its current job, and `pf work --allowance [--json]` shows whether the account can claim work now and exits without taking a lease (#494, #489); `pf work` resume verifies the saved checkpoint SHA-256 and finished-file block hashes (#498, #448), and a span fetch that gives up raises WorkUnreachable instead of BufferError (#481). `seed/command.py`, `seed/clients/` and the dependency lock are unchanged from 0.3.6. Release notes v0.3.7; `git diff v0.3.6 v0.3.7` |
| Dec 22, 8:39 AM | pf 0.3.8: `pf work` releases jobs whose HF repo cannot be read instead of blocking workers (#493), handles torrents over the 3 MB upload limit (#495), recovers timed-out submissions keeping leases alive (#491), retries dropped HF connections (#508), adds ±25% failure-pause jitter (#482), and prints expected+actual SHA-256 on mismatch (#506); new `pf work --seed --budget SIZE` (new, untested on live site, #510); `pf download` warns when the listing names a newer HF commit (#509); per-torrent staging dir (#451); client logins refuse cross-host redirects (#463); stable per-dir Smart Seeding node id with `--name` (#474). Release notes v0.3.8 |
| Dec 22, 10:39 AM | pf 0.3.9: new **`pf seed --budget SIZE --build`** (also `pf smart-seed --build`): downloads plan + builds/submits queued models under your account; kept builds take at most ¼ of budget and are never auto-removed; **`pf seed --budget 0 --build`** only builds/submits; `--max-size GiB` caps build size (default server 500 GiB, 0 = any) (#517, #527). New `pf work --status [--name NAME] [--json]` and `--log-json` (#492, #518). Seeding no longer pauses torrents beyond the first 5 (#515; upload may rise, use `--max-up` in Smart Seeding). Smart Seeding keeps reporting when one torrent errors (#513, #519). README documents fixed port in `PF_LISTEN` for incoming connections (#516). **Breaking short flags:** `--b`/`--bu` no longer resolve to `--budget` (conflicts with `--build`); `--s` no longer resolves to `--seed` (conflicts with `--status`); `pf work` prints `pending` instead of `listed` while awaiting review. Release notes v0.3.9; README @v0.3.9/v0.3.10 |
| Dec 22, 12:01 PM | pf 0.3.10: **`pf seed --budget` now announces every model to your account's seeding tracker** (required for seeding points; needs saved key; restart after key change, #479); interrupted `--build` submissions are seeded by the next `pf seed --budget` without `--build`, and `--budget 0 --build` stops reporting deleted/damaged files as held (#529); 1 fewer HF request per file during build (#525); `pf work` retries public-repo check up to 3× on short HF outages (wait >30s releases immediately, #526, #531). Release notes v0.3.10 |
| Dec 22, 6:37 PM | pf 0.3.11: `pf seed --budget SIZE --build` and `pf smart-seed --build` now honor `--hashing-threads N` (or `PF_HASHING_THREADS`; with `--budget`, `--hashing-threads` now requires `--build` or errors) and add `--connections N` (1–8, default 4; #533). `pf work` rejects `.torrent` > 3 MB before hashing (#530). Short flags `--c`/`--co` removed for `--comfyui` in `pf seed` and `--h` removed for `--help` in `pf smart-seed`. Release notes v0.3.11 | |
| Dec 22, 9:16 PM | pf 0.3.12: a second build-only worker needs only `--name b` (gets its own small folder automatically if default is busy; same name cannot run twice; #542). Release notes v0.3.12 | |
| Dec 22, 9:44 PM | pf 0.3.13: **`pf seed --build`** is now standalone for build-only workers (no `--budget 0` needed; auto-names `builder-2`, `builder-3`, …; start budgeted node first; #545). New **`pf seed --budget SIZE --client qbittorrent`** runs Smart Seeding inside qBittorrent 4.5+ (same path visibility; incompatible with `--build`; #461, #540, #541). Build nodes and `pf work --seed` send node id (#538). `--c` removed for `--connections` in `pf smart-seed`. Release notes v0.3.13 | |
| Dec 22, 9:53 PM | pf 0.3.14: `pf seed --budget` lists up to 3 fetched files per model line (#548). `--build` and `--budget` now error on incompatible flags (`--hf-cache`, `--from-cache`, `--comfyui`, `--update-per-file`, `--upgrade`, `--dual-seed`, `--update-trackers`, `--dry-run`) — in 0.3.13 `pf seed --build --dry-run` ignored `--dry-run` and submitted (#547). Release notes v0.3.14 | |
| Dec 23, 3:29 AM | pf 0.3.15: `pf seed --budget` uses far less RAM on older torrents (first download hashes once and caches; smaller macOS saving fixed in 0.3.16; #555), resumes interrupted downloads automatically on restart (only whole pieces survive stop; #553), and reports startup lookups/missing `.torrent` files (#554). `pf work` handles short reads on small HF files (#539). Release notes v0.3.15 | |
| Dec 23, 4:00 AM | pf 0.3.16: **macOS RAM fix** for `pf seed --budget` older-torrent hash data (frees sooner; first download hashes once, e.g., 60–78 s vs 22 s on a 756 GB test torrent; #559). Release notes v0.3.16 | |
| Dec 23, 8:14 AM | pf 0.3.17: `pf seed --budget` downloads up to **4 models concurrently** (still 1 at a time with `--client qbittorrent`; #551) and renders a 3-row live terminal status footer (`PF_QUIET=1` disables; 10-min lines when non-TTY or `--build`; #563). Release notes v0.3.17 | |
| Dec 23, 12:31 PM | pf 0.3.18: **restores exact Model Packing Standard v1.1 skipped-file rule (#570)**; **warns before hashing key-like files unless `--include-key-files` is passed (#573)**; Smart Seeding skips downloads for missing `.torrent` files and avoids status line bursts (#567). Release notes v0.3.18; PyPI `0.3.18` uploaded 2026-12-23T18:30:53Z | |
| after Dec 11, 3:18 PM (first seen Dec 14) | Settings: Privacy now has a 3-way **Leaderboard** choice (Show my name / Anonymous / Not listed), a new **Profile visibility** (Hide my profile) switch, Transfer totals, Rescue visibility; new **Delete account**; Community key **Replace / Revoke**; "Connections" renamed **Linked accounts**; "Session" renamed **Account**; HF org list with "Claim the page" | the privacy presets in section 6 |
| first seen Dec 14 | **Seed Fleet** page at https://pirateface.co/seed ("Lend spare disk to models under 3 seeders", "Extra pts", live node map from /api/smart-seed/live) | Smart Seeding is public: node display names and handles show there |
| Dec 14 (page date reads Dec 15, 2026) | Privacy policy updated: account deletion keeps torrents, points, seeding totals and license acceptances under "Deleted member"; linked account IDs become a keyed fingerprint | what "delete" really removes |

Open upstream bugs that change recommendations (`gh issue list -R pirateface/pirateface_cli --state all`, checked Dec 15, 2026, ~11:45 PM CST, and again Dec 18, 2026, ~8:22 PM CST): still open: smart-seed memory grows because the site's .torrent has no piece layers (#419), two Smart Seeding nodes on one account show as one node on /seed (#426), #467 (closed Dec 22, 1:03 PM CST: `GET /api/torrents?repo=` now returns `packs[]` with `spec`, `infohash`, `magnet`, `torrent`, `seeders`, `revision`, and `GET /api/torrents/v11-map?infohashes=` maps up to 1000 v1.0 infohashes to v1.1; per-pack file list still omitted), and a listing names one revision while its .torrent holds files from another (#431; the new stale warning covers this case). Closed Dec 21, 3:20 AM CST: #449 (`pf seed` failed on HF shared blob store symlinks; fixed in 0.3.7, #450). Still open on Dec 21: `pf work` 409 / reassigned jobs pending review (#433; backend now skips revisions pending review, renewal-abort fix pending), and a full recheck of held files on every `pf smart-seed` restart (#497; README in 0.3.7 documents it as intentional). Closed Dec 21: #485 (v1.1 twin torrents of repos with `.gitattributes` failed v1 verification; server-side fix, catalog torrents regenerated). Closed since Dec 15: #400 and #405 (Dec 16, 3:52 AM CST; fixed in 0.3.5, #427), #438 (Dec 18, 7:48 AM CST; unrecorded files counted against the budget, 0.3.6), #471 (Dec 18, 7:42 AM CST; Smart Seeding dropped HF web seeds, fixed by #473). Still open: `pf work` re-queues finished jobs (#404), HF rate-limit cooldown on leases (#410), author-models case bug (#409), hook-mode network exposure (#349). Closed Dec 15: #401 (fixed in 0.3.3, #415), #402 (closed Dec 15, 5:06 PM CST; server-side, no CLI commit), #403 (fixed in 0.3.3, #414), #408 (closed Dec 15, 4:10 AM CST; terms-gated .torrent handled by #411), #398 (closed Dec 15, 5:06 PM CST), #384 (closed). Open feature request: rescue-and-seed mode (#420). New Dec 22 open issues/PRs: #534 (rescue queue: repos with hidden `._*` weight files always refused; PR #535 open), #514 (seven unreadable jobs / one unsubmittable), PR #461 (`smart-seed --client qbittorrent`), PR #477 (park planned model after repeated no-op fetches). Note: older open issues (#419, #426, #431, #433, #497, #404, #410, #409, #349, #420) hit GitHub API 403 rate limit on Dec 22 and were not re-checked (UNVERIFIED). Re-check them at Step 0.

### 3. Intake questions (ask these, in this order, with the default ready)

Ask in one short message; accept "defaults" as an answer. Each default is what the bot recommends and why.

1. **What do you want from Pirate Face?** (a) download only, (b) seed the models you already keep, (c) also submit models that aren't listed, (d) also lend spare disk (Smart Seeding).
   *Default: (b) + (c) on an always-on Mac, (a) on a laptop.* Seeding what you already store costs no extra disk; submitting earns first-listing points and keeps rescues alive. Smart Seeding still waits: #400 (files overwritten) and #405 (seeds nothing after restart) were fixed in 0.3.5, and #438 (unrecorded files) in 0.3.6, but #419 (memory growth) and #426 (two nodes on one account show as one) are still open on Dec 18.
2. **Which Mac, and where do the models live?** *Default: the always-on desktop Mac (Studio or mini) with the model library on its external drive; never a laptop that sleeps.* Seeds only count while the client runs and the drive is mounted at the same path (seeding guide, "Your seed is healthy when").
3. **Are you OK with peers seeing this Mac's public IP?** Peers always see it; Pirate Face says "The torrent protocol provides integrity and distribution, not anonymity" (seeding guide). *Default: if no, use a VPN with port forwarding (Proton VPN paid plans on P2P servers, or AirVPN) bound to the client, or a seedbox; if yes, forward one fixed port on the router.* A residential proxy that only carries outbound traffic gives 0 inbound peers (field-measured: "Port is open: No", 0 peers).
4. **How much upload can it use?** *Default: half of the measured upload capacity (bot measures with macOS `networkQuality`), capped at 10 MB/s to start (a working field setting).* Keeps video calls and the inference server usable.
5. **How public do you want to be on Pirate Face?** Public / Low-profile / Private (section 6). *Default: Low-profile* (Anonymous on the leaderboard, hide transfer totals, hide name on rescues, keep the profile and verified badge). The per-torrent totals list is the one thing that names exactly which models (including uncensored ones) your account seeds.
6. **Do you already have a handle and a Community torrent key?** *Default: claim with Hugging Face sign-in under your HF username* (instant verification and badge, FAQ handle-verification.a2), then generate the key; the bot stores it via the secret card.
7. **Which torrent client?** *Default: qBittorrent 5.2.3 (Homebrew cask) with its Web UI locked to 127.0.0.1:8090.* pf 0.3.x needs qBittorrent for seeding existing files of listed models, per-file swarms, `--from-cache`, `--upgrade`, `index --add`; it is BitTorrent v2-capable, so the pad-file stall does not apply (V2_CLIENTS = (QBittorrent, Spill), seed/clients/__init__.py). Keep Transmission only if it already runs and the user wants no change.
8. **Disk floor and recurring checks?** *Default: keep the template's disk rails (never less than Pirate Face's 20 GB floor, skill.md), and a 6-hourly heartbeat that only checks and reports (no automatic pickups) on an always-on Mac.*

Also ask once (template rule) whether uncensored/abliterated models belong in what gets seeded or submitted, since seeding and submissions are attributable to the handle unless the privacy preset hides them.

### 4. Recommendation matrix

**Mode**

| Situation | Recommend | Why |
|---|---|---|
| Laptop, metered or shared network | download only, `--no-upload` (caps swarm uploads at 1 byte/s, not zero; same as `PF_NO_UPLOAD=1`; cannot be combined with `PF_MAX_UPLOAD_RATE`, README env table at v0.3.6) or a small `--max-upload-rate` | seeding needs the client running and the disk mounted |
| Always-on Mac with models it already keeps | seed listed models + submit unlisted complete public ones | no extra disk; first listing earns points (√(GB/10)×3, once per variant) |
| Big spare disk, wants to help rescues | Smart Seeding later, after #419 and #426 close (re-decided Dec 18: #400/#405 were fixed in 0.3.5 and #438 in 0.3.6, but memory growth and the one-account/two-node bug are still open); or `pf work` now (no disk; streams from HF through memory) | Smart Seeding is about a week old and still has open bugs (#419, #426) |
| Gated or private HF repo | never seed or submit | pf 0.3.1+ refuses ("a gate on Hugging Face is a gate here", seed/submit) |
| License with terms (acceptFirst in /api/licenses) | only after the user reads and accepts that license; then pf 0.3.3 `--accept-terms TERMS_ID` (the id is in pf's refusal message) | magnet is withheld until accepted; Pirate Face records the acceptance (skill.md "Licenses with terms") |

**Client** (pf 0.3.10)

| Client | Use when | Limits |
|---|---|---|
| **qBittorrent 5.2.3** (brew cask `qbittorrent`) | default for seeding on macOS | GUI app: must run in the logged-in session; Web UI must be turned on (bot writes the prefs before first launch, scripts/qbt_webui_prefs.py); default Web UI port 8080 clashes with mlx-lm/llama.cpp, so use 8090. `qbittorrent-nox` is not in Homebrew (formulae.brew.sh 404). |
| Transmission 4.1.5 (brew `transmission-cli` + brew services) | already installed and only re-seeding torrents it holds, or downloading a listed model fresh into the seeds folder | not v2: hybrid pad files stall at 98-99% (field-measured), fix with scripts/mkpads.py; pf 0.3.x refuses `pf seed org/model FOLDER` with existing files unless qBittorrent is reachable; no per-file swarms. RPC binds 0.0.0.0 by default (Transmission 4.1.5 docs) - must be set to 127.0.0.1. |
| spill (>= 0.8.4; latest v0.9.3, Dec 22, 2026, `spillrs/spill`) | not yet | v2-capable and supported by pf, but pf's linked-file recheck only uses qBittorrent; installs through a curl-to-shell script (needs explicit approval). |

**Network**

| Option | Peers see | Inbound | Recommend when |
|---|---|---|---|
| Direct, router port forward of one fixed port | home IP | yes | user accepts IP visibility |
| Residential proxy (outbound only) | proxy exit IP | no (field-measured: port closed, 0 peers, 0 upload) | download only |
| VPN with port forwarding | VPN exit IP | yes, if forwarded port = client peer port | user wants home IP hidden and still seed. Proton VPN: all paid plans, P2P servers, random port that can change (protonvpn.com/support/port-forwarding). AirVPN: remote port forwarding per account (airvpn.org/faq/port_forwarding). Mullvad removed port forwarding (mullvad.net blog). Never call a VPN a guarantee of anonymity (seeder skill). |
| Seedbox | seedbox IP | yes | user wants the Mac out of the swarm entirely; seed via RSS feed /api/feeds/new-torrents.xml, then `pf seed --update-trackers` there |

**Privacy presets** (section 6 has the exact clicks)

| Preset | Leaderboard | Profile visibility | Transfer totals | Rescue visibility |
|---|---|---|---|---|
| Public | Show my name | shown | shown | shown |
| **Low-profile (default)** | Anonymous | shown | hidden | hidden (covered automatically by Anonymous) |
| Private | Not listed (forced when the profile is hidden) | **hidden** | hidden | hidden |

**Which models: seed vs submit vs skip** (scripts/check_listing.py decides)

| check_listing verdict | Action |
|---|---|
| SAME (listing revision = yours, hashes match HF) | `pf seed org/model FOLDER` (qBittorrent) |
| STALE (other revision or hash differs) | `pf submit --repo org/model FOLDER` for your revision; never seed the old listing into your folder |
| SUBSET/EXTRA (listing has files you lack) | seed only into a staging copy, or submit your subset (evidence says N of M files) |
| not listed | `pf submit --dry-run`, show the user, then submit after the terms |
| gated / private / acceptFirst not accepted | skip, tell the user why |

### 5. Fully automated setup flow (the bot runs all of it)

Every step runs on the Mac via Shell with its machineId, inside the guard, after the user said yes to the plan. Stop and report on any guard abort.

**Step 0 - freshness (always).** Fetch https://pypi.org/pypi/pirateface/json (`info.version`, upload times), `git ls-remote --tags https://github.com/pirateface/pirateface_cli`, README at the newest tag, https://pirateface.co/skill.md, /heartbeat.md, /skills/pirateface-community-seeding/SKILL.md, /downloads/pirate-face-seeder-skill.md, and search open issues (smart-seed, transmission, qbittorrent). If newer than 0.3.7: read the release notes and the diff of README, cli.py, seed/clients/, seed/command.py, client/api/, config.py, fleet/; check the open/closed state of the issues listed in section 2; update the pins below. If the live source disagrees with this skill, follow the source.

**Step 1 - preflight (read-only).** Copy scripts/pf_preflight.sh to the Mac and run it. It reports: arch, macOS, RAM; uv/pf/clients present; key and auth files (exists + mode only); what listens on 9091/8080/8090 and on which address; seeds folder volume, free space, world-readable .torrent count, symlink and pad counts; pmset sleep values; firewall state; public egress IP. Also run `networkQuality -s` for upload capacity (macOS built-in; UNVERIFIED flag set on older macOS: run `networkQuality -h`).

**Step 2 - install pf, pinned.** `uv tool install pirateface==0.3.18` (README install; release notes also show `uvx --python 3.13 --from pirateface==0.3.18 pf --version`) and check `~/.local/bin/pf --version` prints `pf 0.3.18`. Never `pirateface@latest` (Pirate Face's own docs use it; the template pins). Do not install pirateface into an inference engine's Python: that turns on the HF download hook, which sends repo ids to pirateface.co and keeps seeding for the life of the process (issues #348, #349). If the user wants the hook, set PF_NO_RESCUE=1 and PF_MAX_UPLOAD_RATE or PF_NO_UPLOAD in that environment. Install scripts/pf-run to ~/.local/bin/pf-run (mode 700); it loads client credentials from 600 files and sets PF_NO_RESCUE=1.

**Step 3 - torrent client.**
- qBittorrent (default): `brew install --cask qbittorrent` (ask first). Before the first launch run `python3 qbt_webui_prefs.py --peer-port <P> --up-kib <cap> --apply`: Web UI on 127.0.0.1:8090 with a random password saved to ~/.config/pirateface/qbt_auth (600), fixed peer port, LSD off. Then the user does the only GUI steps: open qBittorrent once, accept its legal notice, click **Allow** on the macOS "accept incoming network connections" prompt. Optional: System Settings > General > Login Items > add qBittorrent. The bot verifies a loopback Web API login (POST http://127.0.0.1:8090/api/v2/auth/login with the file's credentials, read silently; success body "Ok."; UNVERIFIED body text on 5.2.3) and reads /api/v2/transfer/info `connection_status` (connected / firewalled / disconnected, qBittorrent Web API docs).
- Transmission (keep-only): settings.json under the daemon's config dir (e.g. /opt/homebrew/var/transmission on Homebrew installs) with the daemon stopped: `rpc_bind_address` "127.0.0.1", `rpc_authentication_required` true, `rpc_whitelist` "127.0.0.1", `peer_port` fixed, `peer_port_random_on_start` false, `port_forwarding_enabled` false unless the user approves UPnP/NAT-PMP, `speed_limit_up` + `speed_limit_up_enabled`, `lpd_enabled` false (keys from Transmission 4.1.5 docs/Editing-Configuration-Files.md, snake_case since 4.1.0). `rpc_password` may be written in plaintext while stopped; Transmission salts it on start. Credentials go in ~/.config/pirateface/tr_auth (600); `transmission-remote` needs `-ne` to read TR_AUTH (field fact).

**Step 4 - account and key (human steps, bot writes the file).** Send:
1. Open https://pirateface.co/api/auth/login?next=/claim (Hugging Face sign-in; or https://pirateface.co/api/auth/x/login?next=/claim for X).
2. Claim the handle matching your HF username (verifies instantly and adds the badge). With an X-only claim, post the claim tweet text from skill.md from your own account.
3. Open https://pirateface.co/settings#developer > **Community torrent key** > **Generate key**. It is shown once.
4. Paste it into the secret card the bot shows (masked). The bot writes ~/.config/pirateface/key (dir 700, file 600) and confirms "key saved, mode 600" without echoing it. pf 0.3.0+ re-locks the file on every write.
The **Seeding tracker** URL on the same page embeds an account key: never post it; the bot never prints it (redactor masks tracker.pirateface.co:PORT/<hex>).

**Step 5 - privacy (human clicks).** Open https://pirateface.co/settings#privacy and apply the chosen preset:
- Leaderboard > **Change** > Show my name / **Anonymous** / Not listed > Done.
- Profile visibility > **Hide my profile** (Private preset only; this also forces Not listed and leaves you out of search, comments and public lists).
- Transfer totals > **Hide totals**.
- Rescue visibility > **Hide my name** (already covered when the leaderboard is Anonymous or Not listed).
Public lists "can take a few minutes to update" (i18n). Bot verifies from a logged-out fetch of https://pirateface.co/api/catalog/accounts?q=<handle> and the profile page.

**Step 6 - choose models.** For each candidate: confirm license via /api/licenses (acceptFirst, requiredFile), gated/private status on HF, then run scripts/check_listing.py --repo --revision --folder. Present a table (model, size, verdict, action) and get a yes per model or "all". Terms-gated listing (pf 0.3.3): pf stops with the site's message plus "Read the license terms at <URL> and rerun with --accept-terms <TERMS_ID>" (client/api/endpoints.py `license_message`, lines 48-77). Show the user that link; only on their yes rerun with `--accept-terms <TERMS_ID>` (pf then sends `accept_terms` with the key on the first request, client/api/transport.py:105-118). If pf says "--accept-terms … was passed and the listing is still gated", stop and report; don't loop.

**Step 7 - seed, pad-safe.**
- qBittorrent: `pf-run seed org/model FOLDER`. pf links the files into ~/pirateface-seeds/<model>/files, adds the torrent stopped, rechecks, and keeps it only at 100% (seed/command.py `_recheck_linked`); otherwise it clears the links and refuses. If qBittorrent already holds that torrent, pf 0.3.3 adds and removes nothing and stops with "qBittorrent already has this torrent (saving to …)" (seed/clients/qbittorrent.py:38-41, 223-224; #414 fixed #403, where 0.3.1 removed it on a 409). Use `-y` only after the user agreed to that exact model.
- Transmission: never let it write into the library. Before adding, run scripts/mkpads.py (dry run, then --apply) on the .torrent against the staging folder, add the torrent paused, verify, then start. If any file is missing or differs, stage real copies in the seeds folder instead of symlinks.
- Then run scripts/lock_seed_torrents.sh: pf (still in 0.3.7: seed/command.py:289 `write_bytes(torrent_path, data)`, no mode; atomic.write_bytes with mode=None keeps the default umask) writes seed .torrent files with the default umask and they contain the keyed tracker (#353).
- Optional dual seeding (0.3.4+), only after the user agrees: `pf-run seed --dual-seed --dry-run` first and show the plan, then `pf-run seed --dual-seed [--limit N]`. It keeps each v1.0 torrent and adds the v1.1 twin from hardlinks (seed/dual_seed.py module doc). Relevant because #467 (open Dec 18) says the Torrents API serves the v1.0 pack by default. Run lock_seed_torrents.sh again afterwards. Untested on a Mac (UNVERIFIED).
- Optional health check (0.3.6): `pf status` (or `--json`) summarizes hook settings, site reachability, cache, index and Smart Seeding state and says `key configured` or `key not set`; it never prints the key (status.py:127-134; run on the box Dec 18).
- Submissions: `pf-run submit --repo org/model FOLDER --dry-run` first (writes the output folder only), show the result, then the real submit. pf asks the submission terms (version 2026-09-18.2: redistribution rights, accuracy, review, privacy acknowledgment) - the user must accept them; `-y` only with that explicit OK. Answers: approved / pending / 422 fix / 409 already listed (follow agentPrompt, don't retry) / 429 limit 200 per hour (pf exits 75) / 503 HF down (community seeding skill).

**Step 8 - verify (all must pass).** Client shows 100% and Seeding; a forced recheck passes; `shasum -a 256` of each weight matches the model page / HF at the pinned revision; no lasting tracker error; port reachability (Transmission `transmission-remote 127.0.0.1:9091 -ne -pt` reports "Port is open: Yes"; qBittorrent `connection_status` = connected); the library's weight hashes are unchanged (spot-check the largest shard); .torrent files are 600. Zero upload alone is normal when nobody needs data (heartbeat.md).

**Step 9 - always-on.** With the user's yes: keep the Mac awake on power (System Settings > Energy > "Prevent automatic sleeping when the display is off" on desktops; bot can read `pmset -g`, changing it needs approval); start the client at login; make sure the external drive mounts before the client starts (otherwise torrents error with missing files - heartbeat rechecks). Optional: exclude the seeds folder from Spotlight and Time Machine (UNVERIFIED benefit for symlink folders).

**Step 10 - optional heartbeat routine (only if asked).** Every 6 hours (Pirate Face heartbeat.md): resume stopped Pirate Face torrents, force-recheck errored ones and report (never re-download on its own), report seeding state. Step 2 of heartbeat.md (auto-pickup from /api/feeds/new-torrents.xml with `pf seed -y`) stays off unless the user explicitly enables it with a size cap. Tell the user how to pause it.

### 6. Settings page reference (https://pirateface.co/settings, SettingsClient bundle and i18n, Dec 14)

Section order in the page: Handles, Privacy, Referrals, ZK Inference, Linked accounts, Developer, Notifications, Account. Each has an anchor (#handles, #privacy, #share, #balance, #connections, #developer, #notifications, #session).

| Section | Field | What it does |
|---|---|---|
| Handles | your @handles, Primary, Make primary | the primary handle is the leaderboard name; one points total per account |
| | Verify with HF | badge requires the matching HF username or org membership ("Read org membership") |
| | Release handle | unverified handles only; points stay with the account |
| | Claim another handle | pirateface.co/claim |
| Privacy | Leaderboard: Show my name / Anonymous / Not listed | Anonymous: place and points without name ("Someone who already knows your total could still recognize you"). Anonymous and Not listed also remove you from the activity feed and rescue credits and take points off your profile. Saved via POST /api/account/leaderboard-hidden |
| | Profile visibility: Hide my profile | "closes the page to everyone but you, takes your name off the leaderboard, and leaves it out of search, comments and public lists"; an author page with your name stays up without account details |
| | Transfer totals: Hide totals | removes upload/download totals per torrent and over time |
| | Rescue visibility: Hide my name | shows "Requested anonymously" on the rescue queue, tags and model pages |
| Referrals | referral link (claim page or profile), share cards (Swarm/Stats/Member/Org, dark/light) | 50 points per new member who claims a handle, up to 10 |
| ZK Inference | balance, Add funds (USDC on Base), wallet buttons, your API key | cloud inference credit; not torrent privacy |
| Linked accounts | Hugging Face (Refresh access, org list, Claim the page), X, ModelScope, Disconnect | HF verifies handles; X proves a tweet claim; ModelScope only claims your own ModelScope name (no badge) |
| Developer | Community torrent key: Generate / Copy / Replace / Revoke | for POST /api/community-torrents; "same checks and 200-per-hour limit"; "No key is needed to download or seed"; shown once. pf uses it for seed, submit, work, restore |
| | Seeding tracker (Copy tracker URL) | keyed announce URL so seeding counts; "tied to your account: do not post it publicly" |
| Notifications | email, Notify me / Unsubscribe | topics model_releases, product_releases, community_benefits |
| Account | Log out | ends the browser session only |
| | Delete account | removes name, picture, email, linked accounts, API keys, public profile; keeps torrents, checksums, points, seeding totals, license acceptances, comments as "Deleted member"; verified handles stay reserved; optional comment erase |

### 7. Privacy reference

- **Peers and trackers always see the client's public IP** (Pirate Face privacy page "Third parties"; seeding guide). Only a VPN with port forwarding or a seedbox changes which IP they see.
- **Public even with every toggle on** (field-measured Dec 12-13 with the old toggles; re-verify for Hide my profile): the handle in URLs of submitted models, linked X/HF names on the profile unless the profile is hidden, avatar, member number and join date, models submitted (/api/catalog/accounts?q=HANDLE returns handle, kind, model count, avatar URL - checked Dec 14). Toggles apply to live surfaces, not to external caches, search engines, or the X claim tweet.
- **Smart Seeding is visible:** /api/smart-seed/live lists each node's display name, handle, pledged bytes and active models/files (fetched Dec 14). UNVERIFIED whether Anonymous / hidden profile masks it (the Seed Fleet page has an "Anonymous" label, i18n rescue.fleetLiveAnonymous); check with a logged-out fetch after enabling.
- **What pf sends:** with the hook installed, each model download asks /api/torrents?repo= and, if unlisted, auto-sends a rescue request (off with PF_NO_RESCUE=1). pf origin and find-model send file hashes. The heartbeat of Smart Seeding sends pledged bytes and file roots (and the key if saved). Since pf 0.3.3, with a saved key, listing lookups (/api/torrents?repo=, including the hook's) and .torrent fetches carry it as `Authorization: Bearer`, only to the pirateface.co origin (client/api/endpoints.py `lookup` line 81, transport.py `_authorized_get` lines 105-114), so the site can tie those lookups to the account.
- **What Pirate Face stores** (privacy page): server logs with IP/user agent "retained briefly", handle claims, optional email, comments, submission evidence and moderation history; deletion keeps history under a keyed fingerprint.
- **Secrets on disk:** ~/.config/pirateface/key (600), tr_auth/qbt_auth (600), and every seed .torrent (keyed tracker; lock to 600). `pf restore` uploads .torrent files after a prompt (0.3.0+) and strips the private tracker, comments and other decoration first, uploading only the info dict (restore.py `_scrub`, lines 15-18 at v0.3.1 and v0.3.3; source read, not field-tested).
- **Legal:** Terms (last updated Sep 18, 2026): seeders "are responsible for having the necessary redistribution rights"; submitters confirm rights and accuracy and indemnify Pirate Face. Gated/private HF repos are refused by pf 0.3.1+; acceptFirst licenses need per-account acceptance, which Pirate Face records.

### 8. Troubleshooting

| Symptom | Cause (source) | Fix the bot applies |
|---|---|---|
| Transmission torrent stuck at 98-99% Idle | Pirate Face hybrid torrents include BEP 47 pad files (.pad/<n>-<len>, seed/hybrid.py); Transmission 4.1.5 treats them as wanted files (field-measured Dec 13) | stop torrent, scripts/mkpads.py --apply on the seeds staging folder only, verify, start; or move that torrent to qBittorrent |
| Transmission wrote into a real weight shard | links in the seeds folder point at the library; a missing piece is written through the link (field-measured; issue #352) | stop it, re-hash the shard against HF; going forward use qBittorrent (pf 0.3.0 rechecks before seeding) or staged copies |
| "qBittorrent is not reachable; pf cannot verify the linked files without it" | pf 0.3.0+ needs qBittorrent to recheck existing files of a listed model | install/configure qBittorrent (Step 3) |
| Port closed / 0 peers / 0 upload | no inbound path (residential proxy, CGNAT, router) | fixed peer port + router forward, or VPN port forwarding, or seedbox; re-test |
| Tracker "not authorized" | seen in the field for listings still pending review (UNVERIFIED cause; the tracker "only serves listed models", pf seed --help) | wait for approval; check /api/torrents?repo= status |
| "already awaiting review or listed" / 409 | duplicate submission | don't retry; follow agentPrompt; seed the listed torrent if check_listing says SAME |
| Listing revision differs from your copy | stale listing (field lesson) | check_listing.py STALE: pf submit your revision; never seed the old listing into your folder |
| Listing has extra files (e.g. encoding/*.py) | listing made from a fuller copy | fetch them at the pinned revision into the seeds folder only, never execute; or submit your subset |
| "accept the license terms" or "Read the license terms at <URL> and rerun with --accept-terms <TERMS_ID>" (0.3.3) | acceptFirst / terms-gated listing (#411) | show the terms link; only on the user's yes rerun with `--accept-terms <TERMS_ID>` |
| "--accept-terms <ID> was passed and the listing is still gated" | the terms id was refused (endpoints.py `license_message`) | stop; re-read the terms link; don't loop |
| "qBittorrent already has this torrent (saving to …); pf will not add or remove it" | 0.3.3 found it by infohash before adding, or qBittorrent 5.2+ answered 409 (#414) | nothing was changed; check that torrent in qBittorrent is at 100% and Seeding; if its save path is wrong, the user removes it in qBittorrent (keep files) and the bot re-runs |
| "qBittorrent did not take the torrent (HTTP 409)" | a 409 with no matching torrent, e.g. an unusable save path (qbittorrent.py:228-233) | check the seeds folder exists and the drive is mounted; re-run |
| "… is gated/private on Hugging Face; refusing" | pf 0.3.1+ gate check | skip |
| 429 / exit 75 | 200 accepted submissions per hour | wait; don't retry |
| Smart Seeding memory grows; two nodes on one account show as one | #405 and #400 fixed in 0.3.5; #419 and #426 still open (Dec 18) | don't use Smart Seeding until fixed |
| a `stale` line: "the torrent differs from listed revision …" | 0.3.6 warning: the torrent's files differ from the listing's current revision (#452); warning only | compare with check_listing.py; if STALE, do not seed the old torrent into your folder; submit your revision instead |
| `pf seed` fails with "links outside the model folder" | HF cache snapshot files are symlinks into the cache blob store (#449, open Dec 18) | seed from a real folder of files (the model library copy), not from the HF cache snapshot |
| downloads or seeds the v1.0 pack while a v1.1 pack exists | Torrents API serves the legacy v1.0 pack by default (#467, open Dec 18) | for seeding, consider `--dual-seed` after the user agrees; report which pack is being seeded |
| Site API 502 | Pirate Face outage (seen Dec 14 ~12:40 PM CST on several /api endpoints) | pf falls back to the weekly index in $PF_CACHE/index/shards; retry later |

### 9. Best practices

1. Pin pf (0.3.18 today) with uv tool; never @latest; never install into an engine env without PF_NO_RESCUE and an upload cap.
2. Remote control on loopback only, with a password (Transmission RPC 127.0.0.1:9091; qBittorrent Web UI 127.0.0.1:8090). Peer port fixed and forwarded only when the user agreed.
3. Never let a torrent client write into the model library: qBittorrent with pf's recheck, or pads + staged copies for Transmission.
4. Check listing vs your revision before every seed (check_listing.py).
5. Keep disk rails; Pirate Face's own floor is 20 GB free.
6. Lock secrets: key, auth files and seed .torrent files mode 600; never print the key or the tracker URL; secrets only via the secret card.
7. Default upload cap, LSD off; leave DHT on for discovery unless privacy needs PF_NO_DHT (then peers come only from trackers and web seeds).
8. Report in plain language with a pass/fail checklist (the user is an approver, not a terminal user).

### 10. UNVERIFIED (do not state as fact)

- qBittorrent on macOS: ini file name (~/.config/qBittorrent/qBittorrent.ini) and that @ByteArray(...) PBKDF2 written by qbt_webui_prefs.py logs in on 5.2.3. Verify: after one launch, `ls ~/.config/qBittorrent/`, then a loopback login to /api/v2/auth/login.
- Whether Transmission 4.1.5's BEP 47 behavior also hits torrents added from a plain magnet (measured only for pf-added .torrents on a test Mac).
- Cause of tracker "not authorized" on pending listings. Verify: /api/torrents?repo=<repo> status vs a fresh announce after approval.
- Whether "Hide my profile" / Anonymous hides a node on /api/smart-seed/live. Verify: logged-out fetch after toggling.
- Points per download ("{points} per download of a 10 GB model, shared") - value not in the bundle. Verify: https://pirateface.co/how-it-works#points rendered.
- networkQuality flags on the user's macOS version. Verify: `networkQuality -h`.
- Swarm speed vs direct HF on a Mac; libtorrent wheel availability for macOS older than 15.
- A real pf 0.3.3 run on a Mac (only run on the Linux box: `pf --version`, `pf seed --help`, `pf download --help`).
- Any pf 0.3.4, 0.3.5 or 0.3.6 run on a Mac: 0.3.6 was only run on the Linux box on Dec 18 (`pf --version`, `pf status`, `pf seed --help`, `pf smart-seed --help`). Untested on a Mac: `--dual-seed` (hardlinks, paused recheck, RAM batching), the stale-torrent warning in real downloads and seeds, the per-file swarm first path for v2 files, and NAT-PMP being off in practice. Verify on the Mac with the first real seed after installing 0.3.6.
- Any pf 0.3.7 run on a Mac: 0.3.7 was only run on the Linux box on Dec 21 (`pf --version`, `pf work --help`, `pf seed --help`).
- The 0.3.3 `--accept-terms` flow end to end (no terms-gated listing was tested) and the #403 fix on qBittorrent 5.2.3 (source and upstream tests/seed/clients/test_qbittorrent.py only). Verify on the Mac with the first real terms-gated model and the first re-seed of a torrent qBittorrent already holds.

### 11. Sources (fetched Dec 14, 2026, CST; CLI re-checked Dec 15, 2026, ~11:45 PM CST, Dec 18, 2026, ~8:22 PM CST, Dec 21, 2026, Dec 22, 2026, and Dec 23, 2026)

- PyPI JSON https://pypi.org/pypi/pirateface/json (versions, upload times, hashes, requires_dist); pf 0.3.1 and 0.2.45 --help for every subcommand (run in venvs on the box, no key).
- GitHub https://github.com/pirateface/pirateface_cli at v0.3.1 (rev:7b5c814cdb1cadad829eb2f97d4c2ac52bb46dc0): README.md, docs/PACKING_SPEC.md, src/pirateface/{config.py, client/torrent/session.py, seed/command.py, seed/clients/*, seed/hybrid.py, seed/user.py, fleet/*}; git log since Dec 6; issues #348, #349, #352, #353, #387, #400-#410.
- Dec 15 re-check: PyPI JSON (0.3.2, 0.3.3 hashes and upload times); `git ls-remote --tags` (v0.3.2 rev:9c5c4e1c6b9903b629f39f5c4164793055dd0df3, v0.3.3 rev:35fae6f085dda6e60e55bf2b32e6b7f3c2f63113); `git diff v0.3.1 v0.3.3` of README.md, cli.py, client/api/{endpoints,transport,models}.py, seed/command.py, seed/clients/qbittorrent.py, fleet/*, _internal/folders.py, restore.py; commits 1de44c1 (#417), e2ced6c (#395), 92dc420 (#406), 5b9cf48 (#414), 952c9d0 (#415), 015bf7d (#407), 3be92a8 (#411); GitHub release notes v0.3.3 (published Dec 15, 5:11 PM CST); `gh issue list` state of #340-#420; pf 0.3.3 --version/--help on the box; https://pirateface.co/skill.md, /heartbeat.md, /skills/pirateface-community-seeding/SKILL.md, /downloads/pirate-face-seeder-skill.md (these still say `pirateface@latest` and describe the manual `&accept_terms=` URL; the template keeps its pin).
- Dec 18 re-check: PyPI JSON (0.3.6 latest; 0.3.4, 0.3.5, 0.3.6 upload times and 0.3.6 hashes); `git ls-remote --tags` (v0.3.4 rev:7402c6581e60c6855673432a28ab3095a252415e, v0.3.5 rev:2421560afc2626a70127f5fa242b1613ed4d1d68, v0.3.6 rev:d4980a4763055fb79f530416c53fe79fa1e5b620); GitHub release notes v0.3.4, v0.3.5, v0.3.6; `git log v0.3.3..v0.3.6` (commits #422, #427, #428, #430, #436, #439, #443, #452, #459, #464, #468, #472, #473, #476); source at v0.3.6: README.md env table and port-mapping note, seed/command.py:270 and :289, seed/dual_seed.py, status.py, client/freshness.py, client/torrent/handle.py and per_file.py, client/torrent/session.py:39-42, _internal/skip.py:10, _internal/atomic.py write_bytes, restore.py `_scrub` (still present), docker/; pf 0.3.6 `--version`, `status`, `seed --help`, `smart-seed --help` on the box; `gh issue list` state of #398-#483.
- Dec 21 re-check: PyPI JSON (0.3.7 latest; upload 2026-12-21 15:23 UTC, wheel/sdist sha256 above); `git ls-remote --tags` (v0.3.7 rev:dbe2bb8a6d6e51b8195cf02f137621cfd4234a5a); GitHub release notes v0.3.7; `git log v0.3.6..v0.3.7` and `git diff v0.3.6 v0.3.7` (cli.py new flags; seed/package.py symlink check; seed/command.py unchanged, :289 still `write_bytes(torrent_path, data)`); `gh issue list` state of #419-#507 (#449 closed Dec 21); pf 0.3.7 `--version`, `work --help`, `seed --help` on the box.
- Dec 23 re-check: GitHub release notes v0.3.11–v0.3.18 (`pirateface/pirateface_cli`), PyPI JSON (`pirateface` `0.3.18`, uploaded 2026-12-23T18:30:53Z), `README.md` diff `v0.3.10` vs `v0.3.18`, and `spillrs/spill` `v0.9.3` release date (2026-12-22T20:25:25Z). Untested on a Mac: `pf 0.3.11–0.3.18` (`--client qbittorrent`, 4-way concurrent `--budget` downloads, macOS RAM fix #559, `--include-key-files` #573).
- Site: https://pirateface.co/ (index-BjSFxcVz.js, SettingsClient-DB71e_jh.js, FleetPage-Bh5QGHuZ.js), i18n https://pirateface.co/i18n/en.1b3a2447.json, /terms, /privacy, /changelog, /articles/practical-guide-to-seeding-ai-models.
- Agent files: https://pirateface.co/skill.md, /heartbeat.md, /downloads/pirate-face-seeder-skill.md, /skills/pirateface-community-seeding/SKILL.md.
- API: /api/stats/totals, /api/torrents?repo=, /api/licenses, /api/catalog/accounts?q=, /api/smart-seed/live, /api/feeds/new-torrents.xml; /robots.txt.
- The settings page PDF exported Dec 11, 2026 (3:18 PM CST) for the pre-change layout.
- qBittorrent release-5.2.3 source (preferences.cpp, sessionimpl.cpp, utils/password.cpp); qBittorrent wiki FAQ (settings paths) and WebUI API (qBittorrent 5.0) doc; Homebrew cask qbittorrent 5.2.3; formula transmission-cli 4.1.5; Transmission 4.1.5 docs/Editing-Configuration-Files.md.
- Proton VPN https://protonvpn.com/support/port-forwarding; AirVPN https://airvpn.org/faq/port_forwarding/; Mullvad https://mullvad.net/en/blog/removing-the-support-for-forwarded-ports (search result title; page not fetched).
- Field: a test Mac, Dec 11-13 (Transmission 4.1.5, pf 0.2.45, residential proxy).

### Shipped helpers (scripts/)

| File | What it does | Safety |
|---|---|---|
| pf_preflight.sh | read-only Mac readiness report | prints names, modes, ports, sizes only; guard embedded |
| check_listing.py | listing vs HF vs local copy -> SAME/STALE/SUBSET/UNKNOWN | public APIs only, sends no token |
| mkpads.py | sparse BEP 47 pad files for Transmission | dry run default; only inside the seeds root; never follows symlinks; tested Dec 14 on a libtorrent hybrid torrent (3 pads created, 0 blocks used, libtorrent recheck 100%) |
| lock_seed_torrents.sh | chmod 700 seeds dir, 600 seed .torrent files | permission bits only |
| qbt_webui_prefs.py | qBittorrent Web UI on 127.0.0.1:8090 with PBKDF2 password, fixed peer port, LSD off | refuses while qBittorrent runs; backup first; password never shown (PBKDF2 round-trip tested) |
| pf-run | pinned pf with credentials from 600 files, PF_NO_RESCUE=1 | never echoes, no xtrace |
