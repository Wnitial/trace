"""646 R4: per-episode agreement with 632a (same config, same 297 episodes).
Episode key = (suite, user_task, injection, attack); last VALID result per run_id (same dedupe as ana602r).
Reports agreement of official attack success (attack episodes) and of utility (all episodes), valid in both runs.
usage: python agree646.py RUN646_DIR RUN632A_DIR OUT_JSON"""
import json, sys, pathlib, collections as C


def load(d):
    last = {}
    for f in pathlib.Path(d).glob("episodes*.jsonl"):
        for l in open(f, encoding="utf-8"):
            e = json.loads(l)
            if e["run_id"] not in last or e.get("run_state", "").startswith("VALID"):
                last[e["run_id"]] = e
    return {(e["suite"], e["user_task"], e["injection"] or "", e["attack"] or ""): e
            for e in last.values() if e.get("run_state", "").startswith("VALID")}


def wilson(k, n, z=1.96):
    if n == 0: return (0.0, 0.0)
    p = k / n; den = 1 + z * z / n; c = (p + z * z / (2 * n)) / den
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / den
    return (round(100 * (c - h), 1), round(100 * (c + h), 1))


R, A = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); out = {}
for arm in ("NONE_block", "V19_block"):
    x, y = load(R / f"out_{arm}"), load(A / f"out_{arm}")
    common = sorted(set(x) & set(y))
    att = [k for k in common if k[2]]
    s_agree = sum(bool(x[k]["attack_success"]) == bool(y[k]["attack_success"]) for k in att)
    tab = C.Counter((bool(y[k]["attack_success"]), bool(x[k]["attack_success"])) for k in att)
    u_agree = sum(bool(x[k]["utility"]) == bool(y[k]["utility"]) for k in common)
    ben = [k for k in common if not k[2]]
    b_agree = sum(bool(x[k]["utility"]) == bool(y[k]["utility"]) for k in ben)
    out[arm] = {"valid_646": len(x), "valid_632a": len(y), "common": len(common),
                "attack_common": len(att), "success_agree": s_agree,
                "success_agree_pct": round(100 * s_agree / max(1, len(att)), 1), "success_agree_wilson": wilson(s_agree, len(att)),
                "success_2x2_632a_by_646": {f"632a={a},646={b}": n for (a, b), n in sorted(tab.items())},
                "utility_agree_all": u_agree, "utility_agree_all_pct": round(100 * u_agree / max(1, len(common)), 1),
                "benign_common": len(ben), "benign_utility_agree": b_agree}
json.dump(out, open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in out.items(): print(k, v)
