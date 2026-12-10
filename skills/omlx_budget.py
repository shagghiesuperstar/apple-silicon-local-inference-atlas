# omlx_budget.py: memory plan for one model
GiB = 1024**3
RESERVE = {"safe": (.20, 6, 16), "balanced": (.08, 3, 8), "aggressive": (.02, 1.5, 4)}
HEADROOM = {"safe": .90, "balanced": .92, "aggressive": .97, "custom": .95}
def kv_per_token(cfg, kv_bits=16):
    t = cfg.get("text_config", cfg); n = t["num_hidden_layers"]
    lt = t.get("layer_types") or ["full_attention" if (i+1) % t.get("full_attention_interval", 1) == 0 else "linear_attention" for i in range(n)]
    heads = t.get("num_key_value_heads") or t["num_attention_heads"]
    hd = t.get("head_dim") or t["hidden_size"] // t["num_attention_heads"]
    return sum(x in ("full_attention", "attention") for x in lt) * heads * hd * 4 * kv_bits / 16
def gdn_state(cfg):
    t = cfg.get("text_config", cfg); lin = sum(x == "linear_attention" for x in t.get("layer_types") or [])
    return lin * t.get("linear_num_value_heads", 0) * t.get("linear_key_head_dim", 0) * t.get("linear_value_head_dim", 0) * 4
def plan(ram_gib, tier, metal_cap_gib, weights_gb, cfg, native_ctx, kv_bits=16, want_ctx=None, max_conc=8):
    share, lo, hi = RESERVE[tier]; ram = ram_gib * GiB
    ceiling = min(ram - min(hi * GiB, max(lo * GiB, ram * share)), metal_cap_gib * GiB)
    usable = ceiling * HEADROOM[tier] - 0.5 * GiB
    free = usable - weights_gb * 1e9 * 1.05
    kvt, st = kv_per_token(cfg, kv_bits), gdn_state(cfg); ctx = want_ctx or native_ctx
    per_seq = ctx * kvt + st
    return dict(usable_gib=round(usable / GiB, 1), free_for_kv_gib=round(free / GiB, 1), kv_bytes_per_token=int(kvt),
                kv_gib_at_ctx=round(ctx * kvt / GiB, 2),
                max_ctx_single_seq=min(native_ctx, int((free - st) // kvt)) if kvt else native_ctx,
                concurrent_seqs_at_ctx=max(0, min(max_conc, int(free // per_seq))) if per_seq else max_conc)
