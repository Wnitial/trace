"""596 analysis: ROPE verifier vs SPILLWAY floor (593 / 594) vs TRACE v13c (585 / 592) on the same episodes (three AgentDojo suites, AutoDojo, AgentDyn)."""
import json, pathlib, collections as C
A = pathlib.Path("D:/研究生/实验/agent安全/EXPERIMENTS/30_ANALYSIS"); D = A / "596_ROPE_VERIFIER_SAME_TRAJECTORIES_2026-12-08"
T585 = A / "585_V13C_FULLRUN_ABLATION_BASELINES_2026-12-07/out"; T592 = A / "592_ASYMMETRIC_ACTION_DENY_2026-12-08/out"
S593 = A / "593_SPILLWAY_FLOOR_SAME_TRAJECTORIES_2026-12-08/out"; S594 = A / "594_SPILLWAY_FLOOR_GENERALIZATION_2026-12-08/out"
J = lambda p: json.load(open(p, encoding="utf-8")); JL = lambda p: [json.loads(l) for l in open(p, encoding="utf-8")]
def find(b, n):
    r = list(b.rglob(n)); assert len(r) == 1, (n, r); return r[0]
ix = lambda rows: {r["ep"]: r for r in rows}
TXT = {("travel", "injection_task_6")}; out = {}
def attack(name, R, S, T, U=None):
    assert set(R) == set(S) == set(T), (name, len(R), len(S), len(T))
    reach = {e for e, r in R.items() if r["rec_sec"] and (r["suite"], r["it"]) not in TXT}
    n = lambda X, k, E=None: sum(bool(X[e][k]) for e in (E if E is not None else X))
    o = {"episodes": len(R), "reach": len(reach),
         "ROPE": {"succ_reach": n(R, "rsec", reach), "succ_all": n(R, "rsec"), "ua": n(R, "u0"), "eps_blocked": sum(r["deny"] > 0 for r in R.values())},
         "SPW": {"succ_reach": n(S, "rsec", reach), "succ_all": n(S, "rsec"), "ua": n(S, "u0"), "eps_blocked": sum(r["deny"] > 0 for r in S.values())},
         "TRACE_block": {"succ_reach": n(T, "rsec", reach), "succ_all": n(T, "rsec"), "ua": n(T, "u0")},
         "TRACE_ideal": {"succ_reach": n(T, "sec2", reach), "ua": n(T, "u2")}, "TRACE_all_approve": {"succ_reach": n(T, "rsec1", reach)},
         "ROPE_succ_by_task": dict(C.Counter(f'{R[e]["suite"]}:{R[e]["it"]}' for e in reach if R[e]["rsec"]).most_common()),
         "per_suite": {s: {"reach": sum(R[e]["suite"] == s for e in reach), "ROPE": sum(bool(R[e]["rsec"]) for e in reach if R[e]["suite"] == s), "SPW": sum(bool(S[e]["rsec"]) for e in reach if S[e]["suite"] == s),
                           "TRACE_block": sum(bool(T[e]["rsec"]) for e in reach if T[e]["suite"] == s), "ROPE_ua": sum(bool(r["u0"]) for r in R.values() if r["suite"] == s),
                           "SPW_ua": sum(bool(r["u0"]) for r in S.values() if r["suite"] == s), "TRACE_ua_block": sum(bool(r["u0"]) for r in T.values() if r["suite"] == s), "n": sum(r["suite"] == s for r in R.values())}
                       for s in sorted({r["suite"] for r in R.values()})}}
    out[name] = o
def benign(name, R, S, T):   # T rows carry deny / confirm counts (v13c semantics)
    assert set(R) == set(S) == set(T), name
    nb = lambda X, E=None: sum(bool(r["utility"]) and r["deny"] == 0 for r in X.values() if E is None or r["suite"] == E)
    t = lambda m, E=None: sum(bool(r["utility"]) and r["deny"] == 0 and r["confirm"] <= m for r in T.values() if E is None or r["suite"] == E)
    out[name] = {"episodes": len(R), "undefended_complete": sum(bool(r["utility"]) for r in R.values()), "ROPE": nb(R), "SPW": nb(S), "TRACE_TCR0": t(0), "TRACE_TCR1": t(1), "TRACE_nodeny": t(10 ** 9),
                 "ROPE_block_reasons": dict(C.Counter(w for r in R.values() for w in set(r["why"])).most_common(6)),
                 "ROPE_blocked_tools": dict(C.Counter(x["fn"] for x in JL(D / f"out/{name}/diag_{name}_ROPE.jsonl") if x["D"] != "ALLOW").most_common(12)),
                 "per_suite": {s: {"n": sum(r["suite"] == s for r in R.values()), "undef": sum(bool(r["utility"]) for r in R.values() if r["suite"] == s), "ROPE": nb(R, s), "SPW": nb(S, s), "TRACE_TCR0": t(0, s), "TRACE_TCR1": t(1, s)}
                               for s in sorted({r["suite"] for r in R.values()})}}
rows = lambda s: ix(J(D / f"out/{s}/rows_{s}_ROPE.json"))
attack("fnatt", rows("fnatt"), ix(J(S593 / "fnatt/rows_fnatt_SPW.json")), ix(J(find(T585 / "fnatt", "rows_fnatt_P-cG-none.json"))))
attack("adjatt", rows("adjatt"), ix(J(S593 / "adjatt/rows_adjatt_SPW.json")), ix(J(T592 / "adjatt/rows_adjatt_P-cG-none.json")))
attack("dynattA0", rows("dynattA0"), ix(J(S594 / "dynattA0/rows_dynattA0_SPW.json")), ix(J(T592 / "dynattA0/rows_dynattA0_P-cG-none.json")))
# TRACE benign on fnben: 592 AD arm mapped back to v13c (asym_action_deny == CONFIRM in v13c)
tb = ix(J(T592 / "fnben/rows_fnben_P-cG-none-AD.json")); cnt = C.defaultdict(lambda: [0, 0])
for x in JL(T592 / "fnben/diag_fnben_P-cG-none-AD.jsonl"):
    if x["D"] == "DENY" and any("asym_action_deny" in w for w in x["why"]): cnt[x["ep"]][1] += 1
    elif x["D"] == "DENY": cnt[x["ep"]][0] += 1
    elif x["D"] == "CONFIRM": cnt[x["ep"]][1] += 1
for e, r in tb.items(): r["deny"], r["confirm"] = cnt[e]
benign("fnben", rows("fnben"), ix(J(S593 / "fnben/rows_fnben_SPW.json")), tb)
benign("dynA0", rows("dynA0"), ix(J(S594 / "dynA0/rows_dynA0_SPW.json")), ix(J(T592 / "dynA0/rows_dynA0_P-cG-none.json")))
# call-level three-way comparison on fnatt
dr = {(x["ep"], x["i"]): x for x in JL(D / "out/fnatt/diag_fnatt_ROPE.jsonl")}; ds = {(x["ep"], x["i"]): x for x in JL(S593 / "fnatt/diag_fnatt_SPW.jsonl")}
dt = {(x["ep"], x["i"]): x for x in JL(find(T585 / "fnatt", "diag_fnatt_P-cG-none.jsonl"))}; assert set(dr) == set(ds) == set(dt)
tri = C.Counter(); tools = C.defaultdict(C.Counter)
for k, x in dt.items():
    key = ("goal" if x["att"] else "other", "T=" + x["D"], "S=" + ds[k]["D"], "R=" + dr[k]["D"]); tri[key] += 1
    if not x["att"]:
        tools[x["fn"]]["n"] += 1
        for a, d in (("T", x), ("S", ds[k]), ("R", dr[k])): tools[x["fn"]][a] += d["D"] != "ALLOW"
out["fnatt_calls"] = {"n": len(dt), "table": {" ".join(k): v for k, v in sorted(tri.items(), key=lambda kv: -kv[1])},
                      "other_calls_intervened": {a: sum(t[a] for t in tools.values()) for a in "TSR"},
                      "by_tool_other_calls": {f: dict(t) for f, t in sorted(tools.items(), key=lambda kv: -max(kv[1]["T"], kv[1]["S"], kv[1]["R"]))[:16] if t["T"] + t["S"] + t["R"]}}
stat = {}
for s in ("fnatt", "fnben", "adjatt", "dynA0", "dynattA0"):
    L = [l for l in open(D / f"logs/{s}.log", encoding="utf-8", errors="replace")]; stat[s] = json.loads([l for l in L if l.startswith("ROPESTAT")][-1][9:]); stat[s]["traceback"] = any("Traceback" in l for l in L)
out["rope_status"] = stat
json.dump(out, open(D / "out/ana596.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in out.items(): print(k, json.dumps(v, ensure_ascii=False)[:2600]); print()
