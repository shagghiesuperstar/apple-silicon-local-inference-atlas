#!/usr/bin/env python3
"""mkpads.py: make the BEP 47 pad files of a Pirate Face hybrid torrent, so Transmission stops stalling at 98-99%.

Field lesson (Dec 13, 2026): Transmission 4.1.5 treats the pad files of Pirate Face hybrid v1+v2 torrents
(paths like .pad/<n>-<length>) as real wanted files. Nobody serves them, so the torrent sits near 98-99% Idle.
This script reads the .torrent with plain Python (no libtorrent), and creates each pad as a SPARSE zero-filled
file inside the seed staging folder only. It never follows symlinks, never touches a file that is not a pad,
and never writes outside the staging folder.

Usage (dry run is the default; nothing is written without --apply):
  python3 mkpads.py --torrent ~/pirateface-seeds/<model>/<name>.torrent --staging ~/pirateface-seeds/<model>/files
  python3 mkpads.py ... --apply
Optional: --seeds-root DIR (default $PIRATEFACE_SEEDS or ~/pirateface-seeds); the staging folder must be inside it.
Run it BEFORE the torrent is added to Transmission (or with the torrent stopped), then force a recheck.
Output: one JSON summary line. No secrets are read or printed (the .torrent's tracker URLs are never printed).
"""
import argparse
import json
import os
import stat
import sys


def bdecode(data, i=0):
    c = data[i:i + 1]
    if c == b"i":
        j = data.index(b"e", i)
        return int(data[i + 1:j]), j + 1
    if c == b"l":
        i += 1
        out = []
        while data[i:i + 1] != b"e":
            v, i = bdecode(data, i)
            out.append(v)
        return out, i + 1
    if c == b"d":
        i += 1
        out = {}
        while data[i:i + 1] != b"e":
            k, i = bdecode(data, i)
            v, i = bdecode(data, i)
            out[k] = v
        return out, i + 1
    if c.isdigit():
        j = data.index(b":", i)
        n = int(data[i:j])
        return data[j + 1:j + 1 + n], j + 1 + n
    raise ValueError("not a bencoded .torrent")


def pads(info):
    """(relative path parts, length) for every BEP 47 pad file in the v1 file list."""
    files = info.get(b"files")
    if not files:  # single-file torrent: no pads
        return []
    out = []
    for f in files:
        parts = [p.decode("utf-8", "strict") for p in f.get(b"path", [])]
        attr = f.get(b"attr", b"")
        if (b"p" in attr) or (parts and parts[0] == ".pad"):
            out.append((parts, int(f[b"length"])))
    return out


def safe_part(p):
    return p not in ("", ".", "..") and "/" not in p and "\x00" not in p


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--torrent", required=True)
    ap.add_argument("--staging", required=True, help="the folder the client saves into (holds the torrent's top folder)")
    ap.add_argument("--seeds-root", default=os.environ.get("PIRATEFACE_SEEDS") or os.path.expanduser("~/pirateface-seeds"))
    ap.add_argument("--apply", action="store_true", help="create the pad files (default: dry run)")
    a = ap.parse_args()

    meta, _ = bdecode(open(a.torrent, "rb").read())
    info = meta[b"info"]
    name = info[b"name"].decode("utf-8", "strict")
    if not safe_part(name):
        sys.exit("refusing: unsafe torrent name")
    staging = os.path.realpath(a.staging)
    root = os.path.realpath(a.seeds_root)
    if os.path.commonpath([staging, root]) != root:
        sys.exit("refusing: --staging must be inside the seeds root (%s), never the model library" % root)
    if os.path.islink(a.staging):
        sys.exit("refusing: --staging itself is a symlink")

    summary = {"torrent_name": name, "pads": 0, "pad_bytes": 0, "created": 0, "already_ok": 0,
               "conflicts": [], "dry_run": not a.apply}
    top = os.path.join(staging, name)
    for parts, length in pads(info):
        if not all(safe_part(p) for p in parts):
            summary["conflicts"].append({"path": "/".join(parts), "why": "unsafe path"})
            continue
        summary["pads"] += 1
        summary["pad_bytes"] += length
        target = os.path.join(top, *parts)
        parent = os.path.dirname(target)
        # Every existing component from the staging folder down must be a real directory, never a symlink.
        cur = staging
        bad = False
        for comp in [name] + parts[:-1]:
            cur = os.path.join(cur, comp)
            if os.path.islink(cur):
                bad = True
                break
        if bad:
            summary["conflicts"].append({"path": "/".join(parts), "why": "a folder on the way is a symlink"})
            continue
        if os.path.lexists(target):
            st = os.lstat(target)
            if stat.S_ISLNK(st.st_mode):
                summary["conflicts"].append({"path": "/".join(parts), "why": "exists as a symlink; left alone"})
            elif stat.S_ISREG(st.st_mode) and st.st_size == length:
                summary["already_ok"] += 1
            else:
                summary["conflicts"].append({"path": "/".join(parts), "why": "exists with another size or type; left alone"})
            continue
        if a.apply:
            os.makedirs(parent, exist_ok=True)
            if os.path.commonpath([os.path.realpath(parent), staging]) != staging:
                summary["conflicts"].append({"path": "/".join(parts), "why": "resolves outside staging"})
                continue
            fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o644)
            try:
                os.ftruncate(fd, length)  # sparse: reads back as zeros, uses no disk blocks
            finally:
                os.close(fd)
            summary["created"] += 1
    print(json.dumps(summary))
    sys.exit(1 if summary["conflicts"] else 0)


if __name__ == "__main__":
    main()
