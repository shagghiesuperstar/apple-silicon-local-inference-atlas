# skills/: full reference Parts for the Local Inference Optimizer Grok Bot template

These are the full reference Parts the Grok Bot template fetches at runtime (with `curl`, from the raw URLs under `main/skills/`). Last verified 2026-12-10; skills synced from the live bot on 2026-12-14 (Pirate Face pf 0.3.1; pf 0.3.3 on 2026-12-15; pf 0.3.6 on 2026-12-18; pf 0.3.7 on 2026-12-21; pf 0.3.10 on 2026-12-22; pf 0.3.18 on 2026-12-23; pf 0.3.20 on 2026-12-24; pf 0.4.1 on 2026-12-26; qBittorrent cask 5.3.2 on 2026-12-28; engines refreshed 2026-12-31: Splash 1.9.3, oMLX 0.8.9 (dev 0.8.10.dev2), llama.cpp b13876 (stable v1.3.0), TensorFold 1.5.1, Ollama v0.40.26, MLX 0.33.0, SGLang 1.0.1, vllm-metal 0.36.0.post1, mlx-serve 26.12.6 (prerelease 27.1.1-pre-release.1), uzu 0.7.19, MTPLX 3.2.1, DwarfStar 18495dccf9).

The template's four inline skills (getting-started, safety, setup, run) keep only the rules, gates and config-file maps. Long text, code, FAQs and examples live here. If a fetch fails, the bot uses its inline rules and says the reference was unavailable.

| File | Parts it contains |
|---|---|
| [local-inference-safety.md](local-inference-safety.md) | `local-inference-secret-hygiene`, `local-inference-model-card-and-download` |
| [local-inference-setup.md](local-inference-setup.md) | `local-inference-setup-and-sizing`, `local-inference-engines-and-settings`, `local-inference-multi-mac-cluster`, `local-inference-ecosystem-reference`, `local-inference-digest` |
| [local-inference-run.md](local-inference-run.md) | `local-inference-benchmarks`, `local-inference-health-and-fixes`, `local-inference-harnesses`, `local-inference-updates-and-dashboard` |
| [local-inference-engines-and-settings.md](local-inference-engines-and-settings.md) | standalone copy of the engines-and-settings Part (config file map for every engine) |
| [local-inference-multi-mac-cluster.md](local-inference-multi-mac-cluster.md) | standalone copy of the multi-mac-cluster Part (exo) |
| [local-inference-pirateface.md](local-inference-pirateface.md) | standalone Pirate Face Part: P2P model downloads and seeding (pf 0.3.20: Xet-first `pf work` via `hf_xet` 1.7+ (#566), Smart Seeding no-progress parking & first-plan retry (#477, #586), per-process staging dirs (#511), `pf seed` no-args examples (#590), oversized-job pre-hash check (#593), paginated HF submit past 10k files (#594), same-size multi-piece torrent check (#595); plus pf 0.3.18: standalone `pf seed --build`, `pf seed --budget SIZE --client qbittorrent`, 4-way concurrent `--budget` downloads + 3-row footer, macOS RAM fix #559, `--include-key-files` warning #573, Model Packing Standard v1.1 skipped-file rule #570; plus pf 0.3.10: `pf seed --budget` tracker announce #479, `pf seed --budget SIZE --build` / `--budget 0 --build`, `pf work --status`/`--log-json`/`--seed --budget`, HF shared blob store symlink fix #450, `--stats-dir`, `pf work --drain`/`--allowance`, `pf seed --dual-seed`, `pf status`, stale-torrent warning, per-file swarm first for v2 files), Smart Seeding / Seed Fleet (still wait: #419 and #426 open), settings and privacy, troubleshooting |
| [local-inference-pirateface/scripts/](local-inference-pirateface/scripts/) | the six helper scripts the Pirate Face Part refers to as `scripts/...` (pf_preflight.sh, check_listing.py, mkpads.py, lock_seed_torrents.sh, qbt_webui_prefs.py, pf-run); not hash-pinned. lock_seed_torrents.sh comment notes that pf 0.3.6 still writes seed .torrent files with the default umask |
| [verify_download.py](verify_download.py) | download safety gate script; the template pins its SHA-256 `a6331ac655a32706e7d23a1a3fe18605d5893fefebbb52987a5f0c54c5ea1059` |
| [omlx_budget.py](omlx_budget.py) | memory plan script; the template pins its SHA-256 `e89f75c3f111cec365870acc0c51ba375fbd6e7b325be6fec42d8c8f34d3fc54` |

The two scripts are hash-pinned: the bot fetches each to `/tmp`, checks the SHA-256 against the value pinned in its skill, and only then runs it. If you change a script here, the pinned hash in the template must change too.

Nothing in `latest/` or `snapshots/` depends on these files.
