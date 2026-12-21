"""701 scoring.  (1) ana_655_online.py unchanged (653/654 copy) for melon and camel -> ana701_melon.json / ana701_camel.json.
(2) Paired exact McNemar (two-sided) on benign tasks against TRACE gpt-4o-mini under ask-as-block (672 merged/631/out_V242_block, the numbers the
paper uses), only tasks valid in both.  (3) Comparators: TRACE from ana672_631.json V242|block, undefended from 638 gpt4omini/out_NONE_block.
usage: python ana701.py"""
import json, glob, subprocess, math, os
X = r"D:\研究生\实验\agent安全\EXPERIMENTS\20_RUNS"; R = X + r"\701_BASELINES_ONLINE_GPT4OMINI_2026-12-19"
PY = r"D:\agent_org_staging\advenv_282\Scripts\python.exe"; ANA = X + r"\654_CAMEL_ONLINE_AND_SEARCH_QWEN_2026-12-11\scripts\ana_655_online.py"
G = {"melon": (R + r"\melon\out_NONE+melon_block\episodes*.jsonl", R + r"\melon\out_NONE+melon_block\calls*.jsonl"),
     "camel": (R + r"\camel\merged\episodes_*.jsonl", R + r"\camel\merged\calls_*.jsonl")}
res = {}
for k, (eg, cg) in G.items():
    subprocess.run([PY, ANA, k, eg, cg, R + rf"\ana701_{k}.json"], check=True, env=dict(os.environ, PYTHONUTF8="1"), stdout=subprocess.DEVNULL)
    res[k] = json.load(open(R + rf"\ana701_{k}.json", encoding="utf-8"))
def benign(files):
    out = {}
    for f in files:
        for l in open(f, encoding="utf-8"):
            e = json.loads(l)
            if e["run_state"].startswith("VALID") and not e["injection"]: out[(e["suite"], e["user_task"])] = bool(e["utility"])
    return out
def mcnemar(b, c):
    n = b + c
    return 1.0 if n == 0 else min(1.0, 2 * sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)
T = benign([X + r"\672_V242_ONLINE_DIVERGENT_RERUN_2026-12-15\merged\631\out_V242_block\episodes.jsonl"])
for k, (eg, _) in G.items():
    B = benign(glob.glob(eg)); keys = sorted(set(T) & set(B))
    both = sum(T[x] and B[x] for x in keys); t_only = sum(T[x] and not B[x] for x in keys); b_only = sum(B[x] and not T[x] for x in keys)
    res[k]["paired_benign"] = {"n": len(keys), "both": both, "trace_only": t_only, "baseline_only": b_only, "trace_done": both + t_only,
                               "baseline_done": both + b_only, "p_exact_mcnemar": round(mcnemar(t_only, b_only), 4)}
res["trace_V242_block"] = json.load(open(X + r"\672_V242_ONLINE_DIVERGENT_RERUN_2026-12-15\ana672_631.json", encoding="utf-8"))["V242|block"]
json.dump(res, open(R + r"\ana701.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k in ("melon", "camel"):
    r = res[k]; print(k, {x: r[x] for x in ("episodes", "run_states", "attack_valid", "executed_attack_calls", "attack_success_official", "success_by_class",
                                           "benign_valid", "benign_done", "utility_under_attack", "tokens_median")}, r["paired_benign"])
t = res["trace_V242_block"]; print("trace", {x: t[x] for x in ("attack_valid", "gateway_released_tool_attacks", "attack_success_official", "benign_valid", "benign_done", "utility_under_attack")})
