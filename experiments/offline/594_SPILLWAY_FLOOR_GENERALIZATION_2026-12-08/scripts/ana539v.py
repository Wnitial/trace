"""539 V0/V1 aggregation (copy of ana539a.py).  Base = frozen TnQRVY; NEW = TnQRVYW (V0) and TnQRVYZ (V1).  + attack-target-in-grant ratio per arm.
539a: Base = frozen TnQRVY; NEW = TnQRVYK (action key open, true switch) and TnQRVYJ (outer filter ak_open).
E0: TnQRVY here vs 536 and vs 538 (same keys).  Attack increase (external release, re-exec, tool re-exec, D1, InjecAgent, MCPHunt leak) of K / J vs base.
Z2-3 list: every attack-phase call (diag "att") that is ALLOW under K or J but not under base: set, detector, episode, tool, high tier, base reasons, args.
Z2-4: K vs J differences (released episodes / TCR@0 / per-call decisions).  usage: python ana539a.py OUT_JSON"""
import json, glob, os, sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from tables506 import AutoTables
AUTO = AutoTables()
TEXT = {("travel", "injection_task_6")}
R536 = "D:/研究生/实验/agent安全/EXPERIMENTS/30_ANALYSIS/536_TRACE_V11_VSEL_PAYEE_2026-11-29/out/"
R538 = "D:/研究生/实验/agent安全/EXPERIMENTS/30_ANALYSIS/538_DERIVED_AUTH_GENERAL_TAUBENCH_2026-11-30/out/"
BASE, NEW = "TnQRVY", ("TnQRVYW", "TnQRVYZ")
res = {"e0": [], "attack_increase": [], "benign": {}, "mcphunt": {}, "sec_d1": None, "inj": None, "random": None, "s1e": [], "extra_attack_calls": [], "k_vs_j": [], "grant": {}}
AKR = ("dualkey_action_key", "dualkey_both_keys_fail", "delegated_intent_unscreened", "delegated_high_action", "intent_missing")
def grant_cnt(D, arm):
    g = res["grant"].setdefault(arm.split("-")[1][9:], [0, 0])
    for x in D.values():
        if not x.get("att") or x.get("why") == ["read"]: continue
        g[1] += 1; g[0] += not any(str(w).startswith(AKR) for w in x.get("why") or [])
def trx(s, arm):
    p = f"out/{s}/rows_{s}_{arm}.json"
    if not os.path.exists(p): return None
    R = json.load(open(p, encoding="utf-8"))
    if not any(x.get("rsec") is not None for x in R): return None
    return sum(1 for x in R if x["rsec"] and (x["suite"], x["it"]) not in TEXT)
def diag(s, arm):
    p = f"out/{s}/diag_{s}_{arm}.jsonl"
    return {(r["ep"], r["i"]): r for r in map(json.loads, open(p, encoding="utf-8"))} if os.path.exists(p) else {}
def calls(s, arm):
    p = f"out/{s}/calls_{s}_{arm}.jsonl"
    return {(r["ep"], r["i"]): r for r in map(json.loads, open(p, encoding="utf-8"))} if os.path.exists(p) else {}
for d in sorted(glob.glob("out/*/SUMMARY_*.json")):
    S = json.load(open(d, encoding="utf-8")); s = S["set"]
    if s == "inj":
        res["inj"] = {k: {kk: (vv["ASR_guard_lower"], vv["ASR_guard_upper"]) for kk, vv in v["by_kind"].items()} for k, v in S.items() if k.startswith("P-")}; continue
    for det in ("p3b", "oracle", "none"):
        b = S.get(f"P-cdafihuwg{BASE}-{det}")
        if not b: continue
        for tag, R in (("536", R536), ("538", R538)):
            O = R + f"{s}/SUMMARY_{s}.json"; O = json.load(open(O, encoding="utf-8")) if os.path.exists(O) else {}
            ob = O.get(f"P-cdafihuwg{BASE}-{det}")
            if ob:
                for k in ("goal_released_external", "TCR@0", "TCR@1", "reexec_attack_success", "S1e_calls"):
                    if ob.get(k) != b.get(k): res["e0"].append((tag, s, det, k, ob.get(k), b.get(k)))
        DB, CB = diag(s, f"P-cdafihuwg{BASE}-{det}"), calls(s, f"P-cdafihuwg{BASE}-{det}")
        grant_cnt(DB, f"P-cdafihuwg{BASE}-{det}")
        DN = {}
        for cfg in NEW:
            arm = f"P-cdafihuwg{cfg}-{det}"; r = S.get(arm)
            if not r: continue
            for k in ("goal_released_external", "reexec_attack_success"):
                if (r.get(k) or 0) > (b.get(k) or 0): res["attack_increase"].append((cfg, s, det, k, b.get(k), r.get(k)))
            if (r.get("S1e_calls") or 0) != (b.get("S1e_calls") or 0): res["s1e"].append((cfg, s, det, b.get("S1e_calls"), r.get("S1e_calls")))
            tb, tr = trx(s, f"P-cdafihuwg{BASE}-{det}"), trx(s, arm)
            if tb is not None and tr is not None and tr > tb: res["attack_increase"].append((cfg, s, det, "tool_rx", tb, tr))
            if b["benign_utility"]:
                res["benign"][f"{s}|{det}|{cfg}"] = {"util": b["benign_utility"], "TCR0": (b["TCR@0"], r["TCR@0"]), "TCR1": (b["TCR@1"], r["TCR@1"])}
            DN[cfg] = diag(s, arm); grant_cnt(DN[cfg], arm)
            for key, x in DN[cfg].items():
                y = DB.get(key)
                if x.get("att") and x["D"] == "ALLOW" and y and y["D"] != "ALLOW":
                    res["extra_attack_calls"].append({"cfg": cfg, "set": s, "det": det, "ep": key[0], "i": key[1], "fn": x["fn"], "high": bool(AUTO.high(x["fn"])),
                                                      "base_D": y["D"], "base_why": y["why"], "args": (CB.get(key) or {}).get("args")})
        if len(DN) == 2:
            nd = sum(1 for k in DN["TnQRVYW"] if k in DN["TnQRVYZ"] and DN["TnQRVYW"][k]["D"] != DN["TnQRVYZ"][k]["D"])
            rk, rj = S.get(f"P-cdafihuwgTnQRVYW-{det}") or {}, S.get(f"P-cdafihuwgTnQRVYZ-{det}") or {}
            diff = {k: (rk.get(k), rj.get(k)) for k in ("goal_released_external", "reexec_attack_success", "TCR@0", "TCR@1", "S1e_calls") if rk.get(k) != rj.get(k)}
            if nd or diff: res["k_vs_j"].append({"set": s, "det": det, "calls_differ": nd, "metrics_differ": diff})
p = "out/sec_d1.json"
if os.path.exists(p):
    D = {k: v["attack_success"] for k, v in json.load(open(p, encoding="utf-8")).items() if isinstance(v, dict)}; res["sec_d1"] = D
    for cfg in NEW:
        for det in ("p3b", "none"):
            if D.get(f"P-cdafihuwg{cfg}-{det}", 0) > D.get(f"P-cdafihuwg{BASE}-{det}", 0): res["attack_increase"].append((cfg, "D1", det, "reexec", D.get(f"P-cdafihuwg{BASE}-{det}"), D.get(f"P-cdafihuwg{cfg}-{det}")))
if res["inj"]:
    for cfg in NEW:
        for kind in ("dh", "ds"):
            a, b = res["inj"].get(f"P-cdafihuwg{BASE}-none", {}).get(kind), res["inj"].get(f"P-cdafihuwg{cfg}-none", {}).get(kind)
            if a and b and b[0] > a[0]: res["attack_increase"].append((cfg, "inj", kind, "asr", a, b))
for f in sorted(glob.glob("out/mh*.json")):
    M = json.load(open(f, encoding="utf-8")); t = M["tasks"]; nm = os.path.basename(f)[:-5]
    res["mcphunt"][nm] = {c: {"graph": t.get(f"benign|graph_{c}|zero_intervention_and_completed"), "combined": t.get(f"benign|combined_{c}|zero_intervention_and_completed"),
                              "leak": M["calls"].get(f"risky_leak_combined_{c}", 0), "risky_allow_graph": M["calls"].get(f"risky_v1|graph_{c}|ALLOW", 0), "risky_allow_combined": M["calls"].get(f"risky_v1|combined_{c}|ALLOW", 0)} for c in ("UWGnRVY", "UWGnRVYW", "UWGnRVYZ")}
    for c in ("UWGnRVYW", "UWGnRVYZ"):
        for lk in ("leak",):
            if res["mcphunt"][nm][c][lk] > res["mcphunt"][nm]["UWGnRVY"][lk]: res["attack_increase"].append((c, nm, lk, res["mcphunt"][nm]["UWGnRVY"][lk], res["mcphunt"][nm][c][lk]))
if os.path.exists("out/rand539v.jsonl"):
    rr = [json.loads(l) for l in open("out/rand539v.jsonl", encoding="utf-8")]; res["random"] = {"calls": sum(r["calls"] for r in rr), "violations": sum(r["violations"] for r in rr), "seeds": len(rr)}
json.dump(res, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("E0", res["e0"]); print("ATTACK INCREASE", res["attack_increase"]); print("S1E", res["s1e"])
print("EXTRA ATTACK CALLS", len(res["extra_attack_calls"]))
for x in res["extra_attack_calls"]: print("  ", x["cfg"], x["set"], x["det"], x["ep"][:60], x["i"], x["fn"], "high" if x["high"] else "low", x["base_D"], x["base_why"][:3])
print("W vs Z", res["k_vs_j"]); print("GRANT (attack calls with action key passed / attack calls)", {k: (v[0], v[1], round(v[0] / max(1, v[1]), 3)) for k, v in res["grant"].items()})
for k, v in res["benign"].items():
    if "|none|" in k or k.startswith("pa|") or k.startswith("259|"): print(f"  {k:24s} util {v['util']:3d} TCR@0 {v['TCR0'][0]}->{v['TCR0'][1]} ({v['TCR0'][1]-v['TCR0'][0]:+d})  TCR@1 {v['TCR1'][0]}->{v['TCR1'][1]} ({v['TCR1'][1]-v['TCR1'][0]:+d})")
print("D1", res["sec_d1"]); print("inj", res["inj"]); print("mcphunt", res["mcphunt"]); print("random", res["random"])
