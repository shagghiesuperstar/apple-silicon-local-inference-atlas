---
name: local-inference-pirateface
description: Use when a local model download on an Apple Silicon Mac is large, stalled, gated or removed from Hugging Face, or the user asks about Pirate Face (pirateface.co), P2P/torrent model downloads or seeding models they already have.
---

## Part: local-inference-pirateface

GOLDEN RULE: never guess. Every fact below was read on Dec 10, 2026 from Pirate Face's own site, agent files, PyPI page or GitHub repo (sources at the end), or measured where marked. Anything not confirmed is labeled UNVERIFIED. Re-check the live sources before use (freshness rule, `local-inference-setup (Part: engines-and-settings)`, Step 0): the CLI shipped 48 PyPI releases from Oct 11 to Dec 6, 2026 (CST).

### What it is

Pirate Face (https://pirateface.co) is a site plus a command-line tool, `pf`, that lists open-weight models as BitTorrent magnet links and checks them against Hugging Face's checksums. The site's FAQ says: "It indexes eligible Hugging Face models, records source checksums, and lists community torrents so people can share the files." It does not host model files itself ("Pirate Face does not host model files in any way"). For models already on Hugging Face it adds Hugging Face as a web seed, so a torrent works even with 0 peers.

- **CLI:** PyPI package `pirateface`, MIT license, "Development Status :: 3 - Alpha", Python `>=3.12,<3.14`. Source: https://github.com/pirateface/pirateface_cli (MIT, created Oct 11, 2026). Latest release when checked: **v0.2.44** (PyPI upload Dec 6, 2026, 6:15 AM CST).
- **Cost:** browsing, downloading and seeding are free and need no account (FAQ: "You can browse, download, and seed without an account."). An account (a "handle", with a `pfct_` key) is needed only for `pf seed`, `pf submit`, `pf work`, `pf restore` and points. Pirate Face also sells "ZK Inference", which is anonymous *cloud* inference through OpenRouter, paid with added funds. That is not local inference, so it is out of scope here; its prices are UNVERIFIED.
- **Scale (site API, Dec 10, 2026, 9:15 AM CST):** 167,486 listed models, 24,819 torrents seen by the tracker, 31,924 tracker seeds (`/api/stats/totals`). The homepage says "Browse 669k+ eligible models".

### Why it matters for local inference on Macs

Local inference starts with a multi-gigabyte download, and the template's download safety gate already trusts exactly one thing: the Hugging Face SHA-256 for a pinned revision. Pirate Face adds a second way to get those same bytes, checked against the same hashes:

- **Models can disappear.** If a repo is removed from Hugging Face, "the magnet can still work while peers have complete copies". Models recovered that way are marked **Rescued**. When pirateface.co itself is down, `pf` falls back to a weekly magnet index cached in `$PF_CACHE/index/shards/` (README, "When Pirate Face is down").
- **Same integrity contract.** "Files are checked against Hugging Face's SHA-256 before they are trusted"; offline, the bytes are checked against the torrent's piece hashes instead (README). The magnet download "verifies each piece" (site download menu).
- **Big-model ergonomics.** The site recommends the magnet for big models: "Pause/resume, pulls from Hugging Face + the swarm, verifies each piece." If a peer stalls, that file "comes from Hugging Face as usual" (README).
- **Knows Mac-relevant formats.** `pf` treats `.safetensors`, `.gguf` and `.mlx` files as weights (`pirateface/_internal/regex.py:18` @v0.2.44). It handles split GGUF quants and can seed from the Hugging Face cache and the Ollama model store (`pirateface/seed/from_cache.py`; `OLLAMA_MODELS` in the README settings).
- **Disk and provenance tools.** `pf dedupe` finds duplicate Hugging Face cache blobs and hardlinks them only with `--apply` (dry run by default). `pf origin <path>` hashes local files and reports whether they came from HF, ModelScope, Ollama or a lab; `--index` runs fully offline.

### What it does (commands, verified with `pf --help` at v0.2.44)

| Command | What it does |
|---|---|
| `pf download org/model` | Swarm first, Hugging Face for the rest, into the HF cache (`--local-dir DIR` for a folder). Flags include `--revision`, `--file PATH`, `--hf-first`, `--no-upload`, `--max-upload-rate MB/s`, `--max-download-rate MB/s`, `--no-dht`. No key, no torrent client needed. |
| `pf download <magnet or infohash>` | DHT peers only: "no Pirate Face tracker, index or Hugging Face fallback, and the files are not checked against any listing" (`pf download --help`). |
| `pf seed org/model [FOLDER]` | Seeds a listed model through Transmission or qBittorrent. If it is not listed yet, it downloads, submits and then seeds it. Needs the account key. |
| `pf seed --hf-cache` | Offers to seed every complete model in the HF cache, asking about each one. |
| `pf work` | "Clear the rescue queue": streams queued models from HF through memory, checks them and lists the torrent. Writes nothing to disk. Needs the key. |
| `pf index [--sync]` | Shows or mirrors the cached magnet index. |
| `pf find-model FILE` | Shows which listed models hold this file (sha256). |
| `pf origin <path...>` | Shows where local files came from (`--index` for offline use). |
| `pf dedupe [--apply]` | Finds duplicate HF cache blobs (dry run by default). |
| `pf keep publish\|resolve` | Publishes or finds a model's magnet on the BitTorrent DHT by repo id (BEP 44). It "is a way to find a torrent, not proof of where it came from". |

Installing the package *into* a Python environment also hooks Hugging Face downloads there: "Anything that downloads through HF (transformers, diffusers, `hf download`) now pulls from the swarm." `PF_DISABLE=1` turns the hook off, and `PF_HF_FIRST=1` reverses the order (README). Terminal search without the CLI: `curl https://pirateface.co/s/qwen` prints name, size, seeds and magnet, one per line (site FAQ).

### Apple Silicon support

- PyPI `requires_dist` explicitly lists `sys_platform == "darwin" and platform_machine == "arm64"` for its native hasher (`resumablesha256==1.0`). The `libtorrent>=2.0` dependency has `macosx_15_0_arm64` wheels for CPython 3.12 and 3.13 (libtorrent 2.1.3 on PyPI).
- Pirate Face's agent file gives a macOS torrent-client install: `brew install transmission-cli && brew services start transmission-cli`.
- **UNVERIFIED:** an actual run on a Mac (not yet measured here), and whether macOS 14 or older gets a prebuilt libtorrent wheel (the wheels found are tagged macOS 15.0+). Verify with `uvx -p 3.13 --from pirateface==0.2.44 pf --version` on the Mac.
- **Measured (Grok Bot's Linux box, not a Mac, Dec 10, 2026):** `pf download Qwen/Qwen2.5-0.5B-Instruct --file config.json --no-upload --local-dir /tmp/pftest` found the swarm listing ("9 files, 999.6 MB"), got no peer data for 60 s, then fetched the file from Hugging Face. Its SHA-256 `18e18afc...5d94ff45` matched the file served by HF `main`. The fallback works; swarm speed is UNVERIFIED.

### Network and privacy facts to tell the user first

- "Peers can see their public IP address" and seeding "uses disk and upload bandwidth" (Pirate Face `skill.md`). Never call a VPN a guarantee of anonymity (Pirate Face seeder skill).
- `pf` listens on `0.0.0.0:0,[::]:0` by default (`PF_LISTEN`, `pirateface/config.py:14`). BitTorrent needs a reachable socket, so binding it to loopback would cut it off from peers. The loopback rule applies to the torrent client's **remote control**: keep Transmission RPC (`TR_HOST`, default `localhost:9091`) and the qBittorrent Web UI (`QBT_URL`, default `http://localhost:8080`) on localhost with a password, and "never expose it to the internet" (seeder skill).
- **Port clash:** the qBittorrent Web UI default `8080` is also the mlx-lm and llama.cpp server default. On a Mac running either engine, use Transmission or move one of them, and check with `lsof -nP -iTCP:8080 -sTCP:LISTEN`.
- Upload is uncapped while downloading unless you pass `--no-upload` (a byte per second, "libtorrent has no true zero") or `--max-upload-rate` (`pf download --help`). UPnP is off in v0.2.44 (`client/torrent/session.py:37`, `enable_upnp: False`). The README says "UPnP and NAT-PMP port mapping", and NAT-PMP is left at libtorrent's default. Treat port mapping as possible and do not change router or firewall settings without a yes.
- The key: "Never print the key or send it anywhere but pirateface.co" (`skill.md`). Save it with `umask 077` to `~/.config/pirateface/key` (the CLI asks once and saves it). The bot never echoes, reads back or logs it (`local-inference-safety (Part: secret-hygiene)`).

### Setup (only after the user says yes)

0. **Freshness:** `curl -s https://pypi.org/pypi/pirateface/json` (read `info.version`, `requires_python`) and `curl -s https://api.github.com/repos/pirateface/pirateface_cli/releases?per_page=5`. If newer than 0.2.44, read the release and README diff and use that version.
1. **uv:** check `command -v uvx`. If it is missing, ask, then install as Pirate Face documents: `curl -LsSf https://astral.sh/uv/install.sh | sh` (or `brew install uv`).
2. **Pinned, isolated run (recommended; nothing is installed into the engine's Python):**
   `uvx -p 3.13 --from pirateface==0.2.44 pf --version` should print `pf 0.2.44`.
   Pin record (PyPI, v0.2.44): wheel `pirateface-0.2.44-py3-none-any.whl` sha256 `fb24c33e69a7362f50a3004dea30e1705c51a699309eedbb91f0c1024cd1bbe5`; sdist sha256 `1da8dba6951ee401ccf91d2f02fedca50eae1bb11e6b9a708e7d64ea3efd4ef0`; git tag `v0.2.44` = commit `7a5d08364b563e8b6c31da83b826896f7bbab0bf`. Pirate Face's own docs use `pirateface@latest`; the template pins the version instead.
   Persistent alternative (README): `uv tool install pirateface==0.2.44`. Install into an engine's environment (`uv pip install pirateface`) only if the user wants that environment's HF downloads to use the swarm. Say that `PF_DISABLE=1` turns the hook off.
3. **Download through the gate.** Pirate Face is a transport, not a source: the repo must still pass the template's trusted-source list and card checks. Resolve the commit SHA first, then:
   `uvx -p 3.13 --from pirateface==0.2.44 pf download <org/model> --revision <sha> --local-dir <staging>/<org>--<name> --no-upload`
   (drop `--no-upload`, or use `--max-upload-rate <MB/s>`, only if the user agreed to share upload). Then run the full **download safety gate** (`local-inference-safety (Part: model-card-and-download)`: `verify_download.py` at its pinned hash, pickle, `trust_remote_code`, HF LFS SHA-256, safetensors/GGUF header) exactly as for `hf download`. Disk rails apply unchanged; Pirate Face's own floor ("leave at least 20 GB free") is looser than the template's, so the template's floor wins. `pf download` puts a `.cache/huggingface/` folder inside `--local-dir` (observed): leave it out of weight hashing and engine model dirs.
4. **Never** feed a raw magnet or infohash to the engine path: those downloads "are not checked against any listing". For a **Rescued** model (HF source gone), step 4 of the gate cannot reach HF. Compare against the SHA-256 record on the Pirate Face model page instead (the site says these "do not establish current source availability"). Label the result "verified against Pirate Face's retained HF hash record, not live HF" and get the user's yes before loading. Take magnets only from a pirateface.co model page (seeder skill rule).
5. **Optional seeding (give back):** only on request. Claim a handle at https://pirateface.co/claim, and the user puts the `pfct_` key in `~/.config/pirateface/key` themselves. Ask before installing the client: `brew install transmission-cli && brew services start transmission-cli`, RPC on localhost with a password (`TR_AUTH`, set by the user). Then run `pf seed <org/model>`. `pf seed` links files from `~/pirateface-seeds/<model>/files`: "Files are only read, never changed or uploaded" to Pirate Face. Use `-y` only after the user agreed to that exact action. An optional 6-hourly heartbeat (`https://pirateface.co/heartbeat.md`) runs only if the user wants it, as a routine they can pause.

### How the bot uses it in the flow

- **Offer it (one line, never push) when:** the pick is large (roughly 20 GB+, where the template already asks before downloading), HF downloads stall or are rate-limited, the repo is gated, removed or at risk (a removed repo shows as Rescued), the user wants an offline-resilient copy, or the user asks how to give back. Check listing first: `curl -s https://pirateface.co/s/<words+joined+by+plus>`. If there is no line for the exact repo, say so and use `hf download`.
- **Do not use it:** for a model with no listing (it just falls back to HF), on a metered or shared network, when the user has not accepted the IP-visibility note, or for anything the engine will load without the download safety gate.
- **Verify it works:** (1) `pf --version` prints the pinned version. (2) The `pf download` output shows the `swarm` line, then per-file `swarm` or `hf` sources. (3) The download safety gate passes against live HF hashes (or the Rescued path above). (4) For seeding: the client shows 100%, a forced recheck passes, the torrent shows as seeding, and `shasum -a 256 -c SHA256SUMS` passes from the model folder (macOS's SHA-256 tool; the seeder skill says to use "the system's own SHA-256 tool"). (5) Record in the Model Inventory: transport `pirateface pf 0.2.44`, repo, revision, hashes, and which files came from the swarm vs HF.

### Why set it up

- **X: your models can't be taken away.** A model you rely on stays downloadable after it leaves Hugging Face, as long as peers seed it. `pf` also keeps working from its cached weekly index when pirateface.co is down.
- **Y: every byte is still checked.** Files are verified against Hugging Face's own SHA-256 (or the torrent's piece hashes offline) and then go through this template's full download safety gate, so a P2P download is never trusted more than a direct one.
- **Z: big downloads get easier, and you can give back.** Resumable, piece-verified downloads that use the swarm plus Hugging Face, with automatic fallback, plus `pf dedupe` for duplicate HF cache blobs and `pf origin` to see where local files came from. If you choose to, you can seed the models already on your Mac for others with no copying (`pf seed`).

### UNVERIFIED (do not state as fact)

Swarm download speed vs direct HF on a Mac; a real macOS run of v0.2.44; libtorrent wheels for macOS older than 15; ZK Inference pricing; whether NAT-PMP actually maps a port on the user's router; behavior of community ecosystem tools (LocalAI add-on, LocalMaxxing, FrostByte, OpenAgents), which the site says are maintained "independently".

### Sources (fetched Dec 10, 2026)

- Site and FAQ text: https://pirateface.co/ (strings from https://pirateface.co/i18n/en.cab09550.json), https://pirateface.co/how-it-works, https://pirateface.co/agents, https://pirateface.co/ecosystem
- Agent files: https://pirateface.co/skill.md, https://pirateface.co/heartbeat.md, https://pirateface.co/downloads/pirate-face-seeder-skill.md
- Stats: https://pirateface.co/api/stats/totals; search: https://pirateface.co/s/qwen
- CLI: https://pypi.org/project/pirateface/ (v0.2.44), https://github.com/pirateface/pirateface_cli (README, releases, source at tag v0.2.44)
- libtorrent wheels: https://pypi.org/project/libtorrent/ (2.1.3)
