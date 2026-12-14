#!/usr/bin/env python3
"""check_listing.py: is a Pirate Face listing the same bytes as my copy? Read-only, no key, no secrets.

Compares three things before any pf seed / pf submit:
  1. the Pirate Face listing (GET https://pirateface.co/api/torrents?repo=ORG/MODEL, public),
  2. Hugging Face's LFS sha256 at YOUR pinned revision (GET https://huggingface.co/api/models/ORG/MODEL/revision/REV?blobs=true, public repos only),
  3. optionally your local files (--folder, hashed only with --hash-local; slow for big models).
Verdicts:
  SAME          listing revision == your revision and every listed weight sha256 matches HF at your revision -> pf seed is safe
  STALE         listing is another revision or a listed file differs from HF at your revision -> do NOT pf seed into your copy; use pf submit
  SUBSET/EXTRA  listing has files you don't have (pf seed would make the client download them) or you have files it lacks
  UNKNOWN       site or HF unreachable / gated: decide nothing, report it
Never sends any token: a gated or private repo is reported as UNKNOWN (Pirate Face refuses to seed those anyway since pf 0.3.1).
Usage: python3 check_listing.py --repo ORG/MODEL --revision <40-hex> [--folder DIR] [--hash-local] [--quant QUANT]
"""
import argparse
import hashlib
import json
import os
import sys
import urllib.parse
import urllib.request

UA = {"User-Agent": "lio-check-listing/1.0"}


def get_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(8 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--revision", required=True)
    ap.add_argument("--folder")
    ap.add_argument("--hash-local", action="store_true")
    ap.add_argument("--quant")
    ap.add_argument("--api", default=os.environ.get("PF_API", "https://pirateface.co"))
    a = ap.parse_args()
    out = {"repo": a.repo, "your_revision": a.revision}
    q = {"repo": a.repo}
    if a.quant:
        q["quant"] = a.quant
    try:
        listing = get_json(a.api.rstrip("/") + "/api/torrents?" + urllib.parse.urlencode(q))
    except Exception as e:
        out.update(verdict="UNKNOWN", why="Pirate Face API unreachable: %s" % type(e).__name__)
        print(json.dumps(out)); sys.exit(2)
    out["listing_revision"] = listing.get("revision")
    out["listing_status"] = listing.get("status")
    out["listing_seeders"] = listing.get("seeders")
    out["listing_quants"] = [x.get("quant") for x in listing.get("quants", [])]
    lfiles = {f["path"]: f.get("sha256") for f in listing.get("files", [])}
    out["listing_files"] = len(lfiles)
    try:
        hf = get_json("https://huggingface.co/api/models/%s/revision/%s?blobs=true" % (a.repo, a.revision))
        hfiles = {s["rfilename"]: ((s.get("lfs") or {}).get("sha256")) for s in hf.get("siblings", [])}
        out["hf_gated"] = hf.get("gated")
    except Exception as e:
        hfiles = None
        out["hf"] = "unreachable, gated or private (%s)" % type(e).__name__
    problems = []
    if out["listing_revision"] and out["listing_revision"] != a.revision:
        problems.append("listing is revision %s, not yours" % out["listing_revision"][:12])
    if hfiles is not None:
        diff = [p for p, s in lfiles.items() if s and hfiles.get(p) and hfiles[p] != s]
        missing_on_hf = [p for p in lfiles if p not in hfiles]
        if diff:
            problems.append("%d listed LFS files differ from HF at your revision" % len(diff))
            out["differs_from_hf"] = diff[:20]
        if missing_on_hf:
            out["listed_not_in_hf_revision"] = missing_on_hf[:20]
    if a.folder:
        have = set()
        for dp, dn, fn in os.walk(a.folder):
            dn[:] = [d for d in dn if not d.startswith(".")]
            for f in fn:
                have.add(os.path.relpath(os.path.join(dp, f), a.folder))
        out["listed_missing_locally"] = sorted(set(lfiles) - have)[:30]
        out["local_not_listed"] = sorted(p for p in have - set(lfiles) if not p.startswith("."))[:30]
        if a.hash_local:
            bad = []
            for p, s in lfiles.items():
                fp = os.path.join(a.folder, p)
                if s and os.path.isfile(fp) and sha256_file(fp) != s:
                    bad.append(p)
            out["local_mismatch"] = bad[:20]
            if bad:
                problems.append("%d local files differ from the listing" % len(bad))
    if problems:
        verdict = "STALE"
    elif a.folder and (out.get("listed_missing_locally") or out.get("local_not_listed")):
        verdict = "SUBSET/EXTRA"
    elif hfiles is None:
        verdict = "UNKNOWN"
    else:
        verdict = "SAME"
    out["verdict"] = verdict
    out["problems"] = problems
    print(json.dumps(out, indent=1))
    sys.exit(0 if verdict == "SAME" else 1)


if __name__ == "__main__":
    main()
