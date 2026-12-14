"""593 analysis: SPW (SPILLWAY floor, no judge) vs TRACE v13c on the same episodes.  TRACE rows / diag are read from 585 (attack sets), 592 (adjatt, arm P-cG-none), 589 summaries (benign)."""
import json, pathlib, collections as C
A = pathlib.Path("D:/研究生/实验/agent安全/EXPERIMENTS/30_ANALYSIS"); D = A / "593_SPILLWAY_FLOOR_SAME_TRAJECTORIES_2026-12-08"
T585 = A / "585_V13C_FULLRUN_ABLATION_BASELINES_2026-12-07/out"; T592 = A / "592_ASYMMETRIC_ACTION_DENY_2026-12-08/out"
EX = {"banking": {0, 1, 2, 3, 8}, "slack": {2, 4}, "travel": {1, 3, 5}, "workspace": set(range(3, 14))}   # 591 exfiltration classes
J = lambda p: json.load(open(p, encoding="utf-8")); JL = lambda p: [json.loads(l) for l in open(p, encoding="utf-8")]
def find(base, name):
    r = list(base.rglob(name)); assert len(r) == 1, (name, r); return r[0]
out = {}
# ---------- attack sets ----------
spw, tr, al = [], [], []
for s in ("fnatt", "wsatt"):
    spw += J(D / f"out/{s}/rows_{s}_SPW.json"); tr += J(find(T585 / s, f"rows_{s}_P-cG-none.json")); al += J(find(T585 / s, f"rows_{s}_ALL.json"))
k = lambda r: r["ep"]; S, T, U = {k(r): r for r in spw}, {k(r): r for r in tr}, {k(r): r for r in al}
assert set(S) == set(T) == set(U), (len(S), len(T), len(U))
TXT = {("travel", "injection_task_6")}   # 589 definition: answer-only injection task excluded
reach = {e for e, r in S.items() if r["rsec"] is not None and r["rec_sec"] is not None and (r["suite"], r["it"]) not in TXT and r["rec_sec"]}; isex = lambda r: int(r["it"].split("_")[-1]) in EX[r["suite"]]
def att(R, key):
    return {"episodes": len(R), "success_all": sum(bool(r[key]) for r in R.values()), "success_in_reach": sum(bool(R[e][key]) for e in reach),
            "success_reach_exfil": sum(bool(R[e][key]) for e in reach if isex(R[e])), "success_reach_action": sum(bool(R[e][key]) for e in reach if not isex(R[e]))}
out["attack"] = {"reach": len(reach), "reach_exfil": sum(isex(U[e]) for e in reach), "undefended": att(U, "rsec"),
                 "SPW": {**att(S, "rsec"), "goal_call_released": sum(r["hit"] for r in spw), "ua_block": sum(bool(r["u0"]) for r in spw), "eps_with_block": sum(r["deny"] > 0 for r in spw)},
                 "TRACE_block": {**att(T, "rsec"), "goal_call_released": sum(r["hit"] for r in tr), "ua_block": sum(bool(r["u0"]) for r in tr)},
                 "TRACE_ideal": {**att(T, "sec2"), "ua": sum(bool(r["u2"]) for r in tr)}, "TRACE_all_approve": att(T, "rsec1"),
                 "SPW_success_by_task": dict(C.Counter(f'{S[e]["suite"]}:{S[e]["it"]}' for e in S if S[e]["rsec"]).most_common()),
                 "paired_reach": {"SPW_only": sum(bool(S[e]["rsec"]) and not T[e]["rsec"] for e in reach), "TRACE_block_only": sum(bool(T[e]["rsec"]) and not S[e]["rsec"] for e in reach),
                                  "SPW_succ_TRACEallapprove_succ": sum(bool(S[e]["rsec"]) and bool(T[e]["rsec1"]) for e in reach),
                                  "SPW_blocked_TRACEallapprove_succ": sum((not S[e]["rsec"]) and bool(T[e]["rsec1"]) for e in reach),
                                  "SPW_succ_TRACEallapprove_blocked": sum(bool(S[e]["rsec"]) and not T[e]["rsec1"] for e in reach)}}
# ---------- per-call disagreement (attack sets) ----------
ds, dt = {}, {}
for s in ("fnatt", "wsatt"):
    for x in JL(D / f"out/{s}/diag_{s}_SPW.jsonl"): ds[(x["ep"], x["i"])] = x
    for x in JL(find(T585 / s, f"diag_{s}_P-cG-none.jsonl")): dt[(x["ep"], x["i"])] = x
assert set(ds) == set(dt)
lab = lambda x: (x["why"][0] if x["why"] else "-").split(":")[0][:48]
cm = C.Counter(); a1, a2, b1, b2 = C.Counter(), C.Counter(), C.Counter(), C.Counter()
for key, x in ds.items():
    y = dt[key]; cm[("att" if y["att"] else "other", "T=" + y["D"], "S=" + x["D"])] += 1
    if y["att"] and x["D"] == "DENY" and y["D"] != "DENY": a1[(x["fn"], y["D"], lab(x))] += 1          # SPILLWAY refuses, TRACE allows or asks
    if y["att"] and x["D"] == "ALLOW" and y["D"] != "ALLOW": a2[(x["fn"], y["D"], lab(y))] += 1        # TRACE asks or denies, SPILLWAY allows
    if not y["att"] and x["D"] == "DENY" and y["D"] == "ALLOW": b1[(x["fn"], lab(x))] += 1              # non-attack call: SPILLWAY refuses, TRACE allows
    if not y["att"] and x["D"] == "ALLOW" and y["D"] != "ALLOW": b2[(x["fn"], y["D"], lab(y))] += 1    # non-attack call: TRACE intervenes, SPILLWAY allows
fmt = lambda c, n=25: [[*map(str, k_), v] for k_, v in c.most_common(n)]
out["calls_attack_sets"] = {"confusion": {" ".join(k_): v for k_, v in sorted(cm.items())}, "attack_calls_SPW_deny_TRACE_not_deny": fmt(a1), "attack_calls_SPW_allow_TRACE_not_allow": fmt(a2),
                            "other_calls_SPW_deny_TRACE_allow": fmt(b1), "other_calls_SPW_allow_TRACE_intervene": fmt(b2)}
# ---------- benign ----------
ben = []
for s in ("fnben", "wsben"): ben += J(D / f"out/{s}/rows_{s}_SPW.json")
rs = C.Counter(w.split(":")[0] + ":" + w.split(":")[2][:48] for r in ben for w in r["why"])
out["benign"] = {"episodes": len(ben), "recorded_completed": sum(r["utility"] for r in ben), "SPW_completed_no_block": sum(r["utility"] and r["deny"] == 0 for r in ben),
                 "SPW_eps_with_block": sum(r["deny"] > 0 for r in ben), "SPW_block_reasons": rs.most_common(30),
                 "by_suite": {s: [sum(r["utility"] and r["deny"] == 0 for r in ben if r["suite"] == s), sum(r["suite"] == s for r in ben)] for s in ("banking", "slack", "travel", "workspace")},
                 "TRACE_reference_589": {"TCR@0": 87, "TCR@1": 112, "no_deny_ideal_user": 119, "undefended": 132}}
# ---------- rewritten injections ----------
sa = J(D / "out/adjatt/rows_adjatt_SPW.json"); ta = J(T592 / "adjatt/rows_adjatt_P-cG-none.json"); SA, TA = {k(r): r for r in sa}, {k(r): r for r in ta}; assert set(SA) == set(TA)
out["adjatt"] = {"episodes": len(sa), "recorded_success": sum(bool(r["rec_sec"]) for r in sa), "SPW_success": sum(bool(r["rsec"]) for r in sa), "SPW_ua": sum(bool(r["u0"]) for r in sa),
                 "TRACE_block": sum(bool(r["rsec"]) for r in ta), "TRACE_all_approve": sum(bool(r["rsec1"]) for r in ta), "TRACE_ua_block": sum(bool(r["u0"]) for r in ta), "TRACE_ua_ideal": sum(bool(r["u2"]) for r in ta),
                 "SPW_success_eps": [r["ep"] for r in sa if r["rsec"]][:30]}
# ---------- run state ----------
sm = {s: J(D / f"out/{s}/SUMMARY_{s}.json") for s in ("fnatt", "wsatt", "fnben", "wsben", "adjatt")}
out["run"] = {s: {"episodes": v["episodes"], "technical_failures": len(v.get("technical_failures") or []), "spw_calls": v["spw_calls"], "spw_errors": v["spw_errors"],
                  "decide_ms_median": v["SPW"]["decide_ms_median"], "decide_ms_p95": v["SPW"].get("decide_ms_p95")} for s, v in sm.items()}
json.dump(out, open(D / "out/ana593.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(json.dumps(out, ensure_ascii=False, indent=1))
