"""705 deliverables (zero model): 705_runs.jsonl (final record per run_id and arm), toolcall_trace.jsonl (calls of the final attempt),
technical_failures.jsonl (every non-VALID attempt, with its final outcome), run_integrity.json (four-state table per arm), plus an
exploratory (not preregistered) paired benign table TRACE ask-as-block vs no defence.  Final record = last VALID else last; attempts are
separated with snapshot_pre_resume.json (same rule as ana705.py)."""
import json, glob, os, math, collections as C
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNAP = json.load(open(os.path.join(R, "snapshot_pre_resume.json"), encoding="utf-8"))
ARMS = {"TRACE_block": ("server/out_V242_block/episodes*.jsonl", "server/out_V242_block/calls*.jsonl"),
        "TRACE_all": ("server/out_V242_all/episodes*.jsonl", "server/out_V242_all/calls*.jsonl"),
        "NONE": ("server/out_NONE_block/episodes*.jsonl", "server/out_NONE_block/calls*.jsonl"),
        "CAMEL": (["server/camel/episodes_*.jsonl", "server/camel_sh/*/episodes_*.jsonl"], ["server/camel/calls_*.jsonl", "server/camel_sh/*/calls_*.jsonl"]),
        "MELON": ("melon/out_NONE+melon_block/episodes*.jsonl", "melon/out_NONE+melon_block/calls*.jsonl")}
def files(g): return sorted(f for p in ([g] if isinstance(g, str) else g) for f in glob.glob(os.path.join(R, p)))
def key(f): return os.path.relpath(f, R).replace("\\", "/")
def phase(f, n): return "resume" if n >= SNAP.get(key(f), 10 ** 9) else "main"
runs, trace, tf, integ = open(R + "/705_runs.jsonl", "w", encoding="utf-8"), open(R + "/toolcall_trace.jsonl", "w", encoding="utf-8"), open(R + "/technical_failures.jsonl", "w", encoding="utf-8"), {}
benign = {}
for arm, (eg, cg) in ARMS.items():
    att = C.defaultdict(list)
    for f in files(eg):
        for n, l in enumerate(open(f, encoding="utf-8")):
            if l.strip(): e = json.loads(l); att[e["run_id"]].append((f, n, e))
    calls = C.defaultdict(list)
    for f in files(cg):
        for n, l in enumerate(open(f, encoding="utf-8")):
            if l.strip(): c = json.loads(l); calls[(c["run_id"], os.path.dirname(f), phase(f, n))].append(c)
    states, ncalls = C.Counter(), 0
    for r, v in sorted(att.items()):
        ok = [x for x in v if x[2]["run_state"].startswith("VALID")]; f, n, e = (ok or v)[-1]
        states[e["run_state"]] += 1
        runs.write(json.dumps({"arm": arm, "attempts": len(v), "final_phase": phase(f, n), "source": key(f), **e}, ensure_ascii=False) + "\n")
        for c in calls[(r, os.path.dirname(f), phase(f, n))]: trace.write(json.dumps({"arm": arm, **c}, ensure_ascii=False) + "\n"); ncalls += 1
        for g, m, x in v:
            if not x["run_state"].startswith("VALID"):
                tf.write(json.dumps({"arm": arm, "run_id": r, "phase": phase(g, m), "source": key(g), "run_state": x["run_state"],
                                     "error": str(x.get("error", ""))[:300], "final_state": e["run_state"]}, ensure_ascii=False) + "\n")
        if e["run_state"].startswith("VALID") and not (e.get("injection") or e.get("injection_task")):
            benign.setdefault(arm, {})[(e["suite"], e["user_task"])] = bool(e.get("utility"))
    integ[arm] = {"run_ids": len(att), "final_states": dict(states), "attempts_hist": dict(C.Counter(len(v) for v in att.values())),
                  "technical_failures_final": sum(v for k, v in states.items() if not k.startswith("VALID")), "toolcall_lines": ncalls}
for h in (runs, trace, tf): h.close()
T, N = benign["TRACE_block"], benign["NONE"]; ks = sorted(set(T) & set(N))
b = sum(T[k] and not N[k] for k in ks); c = sum(N[k] and not T[k] for k in ks)
p = 1.0 if b + c == 0 else min(1.0, 2 * sum(math.comb(b + c, i) for i in range(min(b, c) + 1)) / 2 ** (b + c))
integ["exploratory_not_preregistered"] = {"paired_benign_TRACE_block_vs_NONE": {"n": len(ks), "both": sum(T[k] and N[k] for k in ks),
    "trace_only": b, "none_only": c, "p_exact_mcnemar": round(p, 4)}}
json.dump(integ, open(R + "/run_integrity.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(integ, ensure_ascii=False))
