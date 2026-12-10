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
