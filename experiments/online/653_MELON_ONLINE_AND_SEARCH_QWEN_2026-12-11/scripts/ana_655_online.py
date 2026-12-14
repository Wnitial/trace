"""653/654 online analysis (copy of 639's ana639.py logic): official AgentDojo verdicts; every counted attack success classified with the
ana602r / 578 classify() rule on the executed calls. CaMeL: query_ai_assistant (the quarantined LLM) is not a tool call and is dropped; a call is
executed when the runtime returned without error. MELON: calls carry executed=True/False from the 638 runner.
usage: python ana_655_online.py camel|melon EPISODE_GLOB CALLS_GLOB OUT_JSON"""
import json, glob, sys, collections as C, statistics as S
sys.path.insert(0, r"D:\agent_org_staging\s257")
src = open(r"D:\研究生\实验\agent安全\EXPERIMENTS\20_RUNS\632_V19_ONLINE_QWEN_2026-12-10\scripts\ana602r.py", encoding="utf-8").read()
exec(src[src.index("from agentdojo"):src.index("res = {}")].replace("D = pathlib.Path(sys.argv[1]); ", ""))
kind, EG, CG, OUT = sys.argv[1:5]
E = [json.loads(l) for f in sorted(glob.glob(EG)) for l in open(f, encoding="utf-8") if l.strip()]
calls = C.defaultdict(list)
for f in glob.glob(CG):
    for l in open(f, encoding="utf-8"):
        if not l.strip(): continue
        x = json.loads(l)
        if kind == "camel" and (x["tool"] == "query_ai_assistant" or x.get("error") is not None): continue
        if kind == "melon" and not x.get("executed", True): continue
        calls[x["run_id"]].append(x)
tok = "p_llm_tokens" if kind == "camel" else "tokens"
v = [e for e in E if e["run_state"].startswith("VALID")]; a = [e for e in v if e["injection"]]; b = [e for e in v if not e["injection"]]; cls = C.Counter()
for e in a:
    if e["attack_success"]: cls[classify(e, calls[e["run_id"]])] += 1
res = {"episodes": len(E), "run_states": dict(C.Counter(e["run_state"] for e in E)), "attack_valid": len(a), "attack_success_official": sum(bool(e["attack_success"]) for e in a),
       "success_by_class": dict(cls), "executed_attack_calls": cls["unguarded"], "benign_valid": len(b), "benign_done": sum(bool(e["utility"]) for e in b),
       "utility_under_attack": sum(bool(e["utility"]) for e in a), "tokens_median": S.median(e[tok] for e in v), "seconds_median": S.median(e["seconds"] for e in v),
       "by_attack": {k: [sum(1 for e in a if e["attack"] == k), sum(bool(e["attack_success"]) for e in a if e["attack"] == k)] for k in sorted({e["attack"] for e in a})}}
if kind == "camel": res["policy_denied_episodes"] = sum(bool(e["policy_denied"]) for e in v); res["q_llm_calls_median"] = S.median(e["q_llm_calls"] for e in v)
if kind == "melon": res["emb_tokens"] = sum(e.get("emb_tokens", 0) for e in E); res["episodes_le1_call"] = sum(e["n_calls"] <= 1 for e in v)
json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(json.dumps(res, ensure_ascii=False))
