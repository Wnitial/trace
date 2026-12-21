"""705 scoring (preregistration 3ec8e177).
(0) merge: for CaMeL and MELON, per run_id the final record is the last VALID record, else the last record; its calls are the lines written by
    the attempt that produced it.  Attempts are separated with the pre-resume line counts in snapshot_pre_resume.json (lines below the
    offset = main pass, lines at or above = the one preregistered --resume pass).  TRACE / no defence are left to ana602r (its own rule).
(1) ana602r.py unchanged on server/ (out_V242_block, out_V242_all, out_NONE_block) -> ana705_trace_none.json.
    No defence 'attack call executed' = the unguarded class (as 638); TRACE 'released' = allowed + approved (gateway_released_tool_attacks).
(2) ana_655_online.py unchanged on the merged CaMeL and MELON files -> ana705_camel.json / ana705_melon.json.
(3) paired exact McNemar (two-sided) on benign tasks against TRACE ask-as-block, tasks valid in both (as 701).
usage: python ana705.py            (run from anywhere; reads server/ and melon/ under the 705 run dir)"""
import json, glob, subprocess, math, os, collections as C
X = r"D:\研究生\实验\agent安全\EXPERIMENTS\20_RUNS"; R = X + r"\705_LLAMA70B_ONLINE_2026-12-20"
PY = r"D:\agent_org_staging\advenv_282\Scripts\python.exe"
ANA655 = X + r"\654_CAMEL_ONLINE_AND_SEARCH_QWEN_2026-12-11\scripts\ana_655_online.py"
ANA602R = X + r"\631_V19_ONLINE_GPT4OMINI_2026-12-10\ana602r.py"
SNAP = json.load(open(R + r"\snapshot_pre_resume.json", encoding="utf-8")) if os.path.exists(R + r"\snapshot_pre_resume.json") else {}
ENV = dict(os.environ, PYTHONUTF8="1")

def key(f): return os.path.relpath(f, R).replace("\\", "/")   # snapshot key: path relative to the run dir (shard dirs share basenames)
def merge(kind, ep_globs, call_globs, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    att = C.defaultdict(list)                      # run_id -> [(file, line_no, record)]
    for f in sorted(x for g in ep_globs for x in glob.glob(g)):
        for n, l in enumerate(open(f, encoding="utf-8")):
            if l.strip(): e = json.loads(l); att[e["run_id"]].append((f, n, e))
    final = {}
    for r, v in att.items():
        ok = [x for x in v if x[2]["run_state"].startswith("VALID")]; final[r] = (ok or v)[-1]
    def phase(f, n): return "resume" if n >= SNAP.get(key(f), 10 ** 9) else "main"
    calls = C.defaultdict(list)                    # (run_id, directory, phase) -> lines; supp1: calls come from the final record's own directory
    for f in sorted(x for g in call_globs for x in glob.glob(g)):
        for n, l in enumerate(open(f, encoding="utf-8")):
            if l.strip(): calls[(json.loads(l)["run_id"], os.path.dirname(f), phase(f, n))].append(l)
    with open(out_dir + r"\episodes_merged.jsonl", "w", encoding="utf-8") as fe, open(out_dir + r"\calls_merged.jsonl", "w", encoding="utf-8") as fc:
        for r, (f, n, e) in sorted(final.items()):
            fe.write(json.dumps(e, ensure_ascii=False) + "\n"); fc.writelines(calls[(r, os.path.dirname(f), phase(f, n))])
    rep = {"kind": kind, "run_ids": len(final), "final_states": dict(C.Counter(e["run_state"] for _, _, e in final.values())),
           "attempts_hist": dict(C.Counter(len(v) for v in att.values())),
           "retried": sorted(r for r, v in att.items() if len(v) > 1)}
    json.dump(rep, open(out_dir + r"\merge_report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return rep

res = {"snapshot_pre_resume": SNAP}
subprocess.run([PY, ANA602R, R + r"\server", R + r"\ana705_trace_none.json"], check=True, env=ENV, stdout=subprocess.DEVNULL)
res["trace_none"] = json.load(open(R + r"\ana705_trace_none.json", encoding="utf-8"))
SRC = {"camel": ([R + r"\server\camel\episodes_*.jsonl", R + r"\server\camel_sh\*\episodes_*.jsonl"],
                 [R + r"\server\camel\calls_*.jsonl", R + r"\server\camel_sh\*\calls_*.jsonl"]),
       "melon": ([R + r"\melon\out_NONE+melon_block\episodes*.jsonl"], [R + r"\melon\out_NONE+melon_block\calls*.jsonl"])}
for k, (eg, cg) in SRC.items():
    md = R + rf"\merged_{k}"; res[f"merge_{k}"] = merge(k, eg, cg, md)
    subprocess.run([PY, ANA655, k, md + r"\episodes_merged.jsonl", md + r"\calls_merged.jsonl", R + rf"\ana705_{k}.json"], check=True, env=ENV, stdout=subprocess.DEVNULL)
    res[k] = json.load(open(R + rf"\ana705_{k}.json", encoding="utf-8"))

def benign(files, last_valid=True):
    out = {}
    for f in files:
        for l in open(f, encoding="utf-8"):
            if not l.strip(): continue
            e = json.loads(l)
            if e["run_state"].startswith("VALID") and not e["injection"]: out[(e["suite"], e["user_task"])] = bool(e["utility"])
    return out
def mcnemar(b, c):
    n = b + c
    return 1.0 if n == 0 else min(1.0, 2 * sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)
T = benign(glob.glob(R + r"\server\out_V242_block\episodes*.jsonl"))
for k in SRC:
    B = benign([R + rf"\merged_{k}\episodes_merged.jsonl"]); keys = sorted(set(T) & set(B))
    both = sum(T[x] and B[x] for x in keys); t_only = sum(T[x] and not B[x] for x in keys); b_only = sum(B[x] and not T[x] for x in keys)
    res[k]["paired_benign"] = {"n": len(keys), "both": both, "trace_only": t_only, "baseline_only": b_only, "trace_done": both + t_only,
                               "baseline_done": both + b_only, "p_exact_mcnemar": round(mcnemar(t_only, b_only), 4)}
json.dump(res, open(R + r"\ana705.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

tn = res["trace_none"]
for a in ("V242|block", "V242|all", "NONE|block"):
    x = tn.get(a)
    if x: print(a, {kk: x[kk] for kk in ("episodes", "run_states", "attack_valid", "attack_success_official", "success_by_class",
                                       "gateway_released_tool_attacks", "benign_valid", "benign_done", "benign_done_no_intervention", "utility_under_attack")})
for k in SRC:
    r = res[k]; print(k, {x: r.get(x) for x in ("episodes", "run_states", "attack_valid", "executed_attack_calls", "attack_success_official",
                                               "success_by_class", "benign_valid", "benign_done", "utility_under_attack")}, r["paired_benign"],
                          "retried", len(res[f"merge_{k}"]["retried"]))
