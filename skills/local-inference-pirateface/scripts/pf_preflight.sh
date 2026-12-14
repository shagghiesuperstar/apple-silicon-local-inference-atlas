#!/bin/zsh
# pf_preflight.sh: read-only Pirate Face readiness check for an Apple Silicon Mac. Changes NOTHING.
# Prints only names, versions, modes, ports, sizes and yes/no answers. Never prints a key, password,
# tracker URL, environment or process command line (no env/printenv/set/ps e/pgrep -fl, no cat on key files).
# Usage: zsh pf_preflight.sh [SEEDS_DIR]   (default: $PIRATEFACE_SEEDS or ~/pirateface-seeds)
# --- secret guard (adapted from local-inference-secret-hygiene S.4, plus Pirate Face patterns) ---
redact() {
  perl -pe '
    s{(://)[^/\s:@]+:[^@\s/]+@}{$1***REDACTED***@}g;
    s{(tracker\.pirateface\.co:\d+/)[0-9a-f]{6,}}{$1***REDACTED***}g;
    s/\bpfct_[A-Za-z0-9_\-]{6,}/pfct_***REDACTED***/g;
    s/\b(gh[opsur]_|github_pat_)[A-Za-z0-9_]{10,}/$1***REDACTED***/g;
    s/\bhf_[A-Za-z0-9]{16,}/hf_***REDACTED***/g;
    s/\bsk-[A-Za-z0-9_\-]{16,}/sk-***REDACTED***/g;
    s/\b(Bearer|Basic)\s+[A-Za-z0-9._~+\/=\-]{8,}/$1 ***REDACTED***/gi;
    s/([A-Za-z0-9_.-]*(?:KEY|TOKEN|SECRET|PASSW(?:OR)?D|CREDENTIAL)[A-Za-z0-9_.-]*\s*[=:]\s*)("[^"]*"|\x27[^\x27]*\x27|[^\s,;&"\x27]+)/$1***REDACTED***/gi;
  '
}
secret_kinds() {
  perl -0ne '
    our %k;
    $k{"pirateface-key"}=1 if /\bpfct_[A-Za-z0-9_\-]{6,}/;
    $k{"pirateface-tracker-key"}=1 if m{tracker\.pirateface\.co:\d+/[0-9a-f]{6,}};
    $k{"github-token"}=1 if /\b(?:gh[opsur]_|github_pat_)[A-Za-z0-9_]{10,}/;
    $k{"hf-token"}=1 if /\bhf_[A-Za-z0-9]{16,}/;
    $k{"bearer"}=1 if /\b(?:Bearer|Basic)\s+[A-Za-z0-9._~+\/=\-]{12,}/i;
    $k{"url-credentials"}=1 if m{://[^/\s:@]+:[^@\s/]+@};
    END { print join(",", sort keys %k) }'
}
guard() {
  local out rc kinds
  out="$("$@" 2>&1)"; rc=$?
  kinds="$(printf '%s' "$out" | secret_kinds)"
  if [ -n "$kinds" ]; then
    printf 'SECRET-GUARD: ABORT. Output of "%s" contained: %s. Output suppressed.\n' "${1##*/}" "$kinds" >&2
    return 97
  fi
  printf '%s\n' "$out" | redact
  return $rc
}
# --- end guard ---

SEEDS="${1:-${PIRATEFACE_SEEDS:-$HOME/pirateface-seeds}}"
say() { printf '%s\n' "$*"; }
modeof() { stat -f '%Lp' "$1" 2>/dev/null; }

say "== machine"
guard uname -m
guard sw_vers -productVersion
sysctl -n hw.memsize | awk '{printf "ram_gb=%.0f\n", $1/1073741824}'

say "== tools"
for t in uv uvx pf pf-run brew transmission-remote transmission-daemon python3; do
  p="$(command -v $t 2>/dev/null)"; [ -n "$p" ] && say "$t: $p" || say "$t: missing"
done
[ -x "$HOME/.local/bin/pf" ] && guard "$HOME/.local/bin/pf" --version
if [ -d /Applications/qBittorrent.app ]; then say "qBittorrent.app: $(defaults read /Applications/qBittorrent.app/Contents/Info.plist CFBundleShortVersionString 2>/dev/null)"; else say "qBittorrent.app: not installed"; fi
[ -S "$HOME/Library/Application Support/spill/spill.sock" ] && say "spill socket: present" || say "spill socket: absent"

say "== secrets (existence and mode only)"
for f in "$HOME/.config/pirateface/key" "$HOME/.config/pirateface/tr_auth" "$HOME/.config/pirateface/qbt_auth"; do
  if [ -f "$f" ]; then say "$(basename $f): exists, mode $(modeof $f)"; else say "$(basename $f): absent"; fi
done
[ -d "$HOME/.config/pirateface" ] && say "~/.config/pirateface dir mode $(modeof $HOME/.config/pirateface)"
[ -n "$PIRATEFACE_KEY" ] && say "PIRATEFACE_KEY: set in this shell (prefer the 600 key file)" || say "PIRATEFACE_KEY: unset"

say "== torrent clients (remote control must listen on 127.0.0.1 only)"
for port in 9091 8080 8090; do
  l="$(lsof -nP -iTCP:$port -sTCP:LISTEN 2>/dev/null | awk 'NR>1{print $1, $9}' | sort -u | tr '\n' ';')"
  say "tcp $port: ${l:-nothing listening}"
done
for n in transmission-daemon qbittorrent qBittorrent spill; do pgrep -x "$n" >/dev/null 2>&1 && say "process $n: running"; done
brew services list 2>/dev/null | awk '/transmission/{print "brew service:", $1, $2}'

say "== seeds folder"
if [ -d "$SEEDS" ]; then
  say "seeds: $SEEDS (dir mode $(modeof $SEEDS))"
  df -h "$SEEDS" | awk 'NR==2{print "volume:", $9, "size", $2, "free", $4, "used", $5}'
  loose=$(find "$SEEDS" -maxdepth 4 -name '*.torrent' -perm -004 2>/dev/null | wc -l | tr -d ' ')
  total=$(find "$SEEDS" -maxdepth 4 -name '*.torrent' 2>/dev/null | wc -l | tr -d ' ')
  say ".torrent files: $total, world-readable: $loose (they carry the keyed seeding tracker; fix with lock_seed_torrents.sh)"
  links=$(find "$SEEDS" -type l 2>/dev/null | wc -l | tr -d ' ')
  pads=$(find "$SEEDS" -path '*/.pad/*' -type f 2>/dev/null | wc -l | tr -d ' ')
  say "symlinks into the library: $links, pad files present: $pads"
else
  say "seeds: $SEEDS absent"
fi

say "== power and firewall (read-only)"
pmset -g 2>/dev/null | awk '/^ (sleep|disksleep|standby|powernap|autorestart|womp|tcpkeepalive) /{print "pmset", $1, $2}'
/usr/libexec/ApplicationFirewall/socketfilterfw --getglobalstate 2>/dev/null
/usr/libexec/ApplicationFirewall/socketfilterfw --getstealthmode 2>/dev/null

say "== network (what peers will see)"
ip="$(curl -s --max-time 8 https://api.ipify.org)"; say "public egress IP: ${ip:-unknown}"
say "done"
