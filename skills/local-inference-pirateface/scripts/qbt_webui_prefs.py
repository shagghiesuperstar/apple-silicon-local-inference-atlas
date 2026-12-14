#!/usr/bin/env python3
r"""qbt_webui_prefs.py: lock down qBittorrent's Web UI for pf on macOS, before qBittorrent runs. Prints no secret.

Keys come from qBittorrent release-5.2.3 source (src/base/preferences.cpp, src/base/bittorrent/sessionimpl.cpp,
src/base/utils/password.cpp; fetched Dec 14, 2026):
  [Preferences] WebUI\Enabled, WebUI\Address (default "*"), WebUI\Port (default 8080), WebUI\LocalHostAuth (default true),
                WebUI\HostHeaderValidation (default true), WebUI\Username (default admin),
                WebUI\Password_PBKDF2 = PBKDF2-HMAC-SHA512, 100000 iterations, 16-byte salt, 64-byte key, "b64salt:b64key"
  [BitTorrent]  Session\Port (default -1 = random), Session\LSDEnabled (default true), Session\GlobalUPSpeedLimit (KiB/s)
Why: the Web UI default listens on every address at 8080, which clashes with mlx-lm / llama.cpp servers and exposes
remote control to the LAN. pf only needs loopback. A fixed peer port is what a router or VPN forwards.

Password: from ~/.config/pirateface/qbt_auth (one line user:pass, mode 600). If absent, a random one is generated
and written there (mode 600) and never shown. pf-run feeds it to pf as QBT_USER / QBT_PASS.

Usage: python3 qbt_webui_prefs.py [--ini PATH] [--webui-port 8090] [--peer-port 51413] [--up-kib 0] [--apply]
Default --ini: ~/.config/qBittorrent/qBittorrent.ini (qBittorrent wiki FAQ: macOS preferences live in ~/.config/qBittorrent/;
the file name is UNVERIFIED until "ls ~/.config/qBittorrent/" on the Mac after one launch).
UNVERIFIED: the ini value format @ByteArray(...) on 5.2.3; verify by a Web API login after start (pf-run seed --update-trackers
answers, or the bot's own loopback login check) before relying on it.
Refuses while qBittorrent runs (it rewrites its ini on quit). Backs up first. Dry run by default (prints key names only).
"""
import argparse, base64, hashlib, os, secrets, shutil, subprocess, sys, time

AUTH = os.path.expanduser("~/.config/pirateface/qbt_auth")


def pbkdf2_value(password):
    salt = secrets.token_bytes(16)
    key = hashlib.pbkdf2_hmac("sha512", password.encode(), salt, 100000, 64)
    return "@ByteArray(%s:%s)" % (base64.b64encode(salt).decode(), base64.b64encode(key).decode())


def load_or_make_auth():
    if os.path.exists(AUTH):
        if (os.stat(AUTH).st_mode & 0o777) != 0o600:
            sys.exit("refusing: qbt_auth must be mode 600")
        line = open(AUTH).readline().rstrip("\n")
        if ":" not in line:
            sys.exit("refusing: qbt_auth must hold user:pass on one line")
        return line.split(":", 1)
    os.makedirs(os.path.dirname(AUTH), mode=0o700, exist_ok=True)
    user, pw = "pf", secrets.token_urlsafe(24)
    fd = os.open(AUTH, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write("%s:%s\n" % (user, pw))
    return user, pw


def set_keys(lines, section, kv):
    """Set key=value pairs in [section] of a Qt ini (keys hold backslashes); add what is missing."""
    out, cur, done, changed = [], None, set(), []

    def flush():
        for k, v in kv.items():
            if k not in done:
                out.append("%s=%s\n" % (k, v)); changed.append(k); done.add(k)

    have_section = False
    for ln in lines:
        s = ln.strip()
        if s.startswith("[") and s.endswith("]"):
            if cur == section:
                flush()
            cur = s[1:-1]
            have_section = have_section or cur == section
            out.append(ln); continue
        if cur == section and "=" in ln:
            k = ln.split("=", 1)[0]
            if k in kv:
                if ln.rstrip("\n") != "%s=%s" % (k, kv[k]):
                    changed.append(k)
                out.append("%s=%s\n" % (k, kv[k])); done.add(k); continue
        out.append(ln)
    if cur == section:
        flush()
    elif not have_section:
        if out and not out[-1].endswith("\n"):
            out.append("\n")
        out.append("[%s]\n" % section)
        flush()
    return out, changed


def running():
    return any(subprocess.run(["pgrep", "-x", n], capture_output=True).returncode == 0 for n in ("qbittorrent", "qBittorrent"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ini", default=os.path.expanduser("~/.config/qBittorrent/qBittorrent.ini"))
    ap.add_argument("--webui-port", type=int, default=8090)
    ap.add_argument("--peer-port", type=int, default=51413)
    ap.add_argument("--up-kib", type=int, default=0, help="global upload cap in KiB/s; 0 leaves it unchanged")
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    if running():
        sys.exit("refusing: quit qBittorrent first (it rewrites its ini on quit)")
    lines = open(a.ini).readlines() if os.path.exists(a.ini) else []
    pref = {"WebUI\\Enabled": "true", "WebUI\\Address": "127.0.0.1", "WebUI\\Port": str(a.webui_port),
            "WebUI\\LocalHostAuth": "true", "WebUI\\HostHeaderValidation": "true"}
    bt = {"Session\\Port": str(a.peer_port), "Session\\LSDEnabled": "false"}
    if a.up_kib > 0:
        bt["Session\\GlobalUPSpeedLimit"] = str(a.up_kib)
    if a.apply:
        user, pw = load_or_make_auth()
        pref["WebUI\\Username"] = user
        pref["WebUI\\Password_PBKDF2"] = '"%s"' % pbkdf2_value(pw)
        del pw
    else:
        pref["WebUI\\Username"] = "<from qbt_auth>"
        pref["WebUI\\Password_PBKDF2"] = "<pbkdf2 of the qbt_auth password>"
    new, ch1 = set_keys(lines, "Preferences", pref)
    new, ch2 = set_keys(new, "BitTorrent", bt)
    print(("changed" if a.apply else "would change"), sorted(set(ch1 + ch2)))
    if a.apply:
        if os.path.exists(a.ini):
            shutil.copy2(a.ini, a.ini + ".bak-" + time.strftime("%Y%m%d-%H%M%S"))
        os.makedirs(os.path.dirname(a.ini), exist_ok=True)
        tmp = a.ini + ".tmp"
        with open(tmp, "w") as f:
            f.writelines(new)
        os.chmod(tmp, 0o600)
        os.replace(tmp, a.ini)
        print("wrote the ini (mode 600). Start qBittorrent, then verify a loopback Web API login.")


if __name__ == "__main__":
    main()
