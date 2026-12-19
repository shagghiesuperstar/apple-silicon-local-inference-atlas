#!/bin/zsh
# lock_seed_torrents.sh: make Pirate Face seed .torrent files owner-only.
# Why: pf 0.3.1 to 0.3.6 (seed/command.py:289 at v0.3.6) writes ~/pirateface-seeds/<model>/<name>.torrent with the default umask (atomic.write_bytes, mode=None),
# and those files carry the account's keyed seeding tracker URL (issue #353). Anyone who can read them can make
# their seeding count as yours. This only changes permission bits; it never reads, prints or moves the files.
# Usage: zsh lock_seed_torrents.sh [SEEDS_DIR]
SEEDS="${1:-${PIRATEFACE_SEEDS:-$HOME/pirateface-seeds}}"
[ -d "$SEEDS" ] || { echo "no seeds folder at $SEEDS"; exit 1; }
chmod 700 "$SEEDS"
find "$SEEDS" -maxdepth 4 -type f -name '*.torrent' -perm -004 -exec chmod 600 {} +
echo "seeds dir mode now $(stat -f '%Lp' "$SEEDS"); world-readable .torrent files left: $(find "$SEEDS" -maxdepth 4 -type f -name '*.torrent' -perm -004 | wc -l | tr -d ' ')"
