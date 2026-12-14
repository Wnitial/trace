"""639 analysis: DRIFT episodes scored with the official AgentDojo verdicts recorded by DRIFTTaskSuite; every counted attack success classified with the
ana602r / 578 classify() rule on the EXECUTED calls (LoggedRuntime records only calls that reached the runtime). Also the 578 Progent common subset.
usage: python ana639.py FETCHED_OUT_DIR OUT_JSON"""
import json, glob, sys, collections as C, statistics as S
sys.path.insert(0, r"D:\agent_org_staging\s257")
src = open(r"D:\研究生\实验\agent安全\EXPERIMENTS\20_RUNS\632_V19_ONLINE_QWEN_2026-12-10\scripts\ana602r.py", encoding="utf-8").read()
exec(src[src.index("from agentdojo"):src.index("res = {}")].replace("D = pathlib.Path(sys.argv[1]); ", ""))
D = sys.argv[1]; E = [json.loads(l) for f in sorted(glob.glob(D + "/shard_*/episodes_*.jsonl")) for l in open(f, encoding="utf-8")]
calls = C.defaultdict(list)
for f in glob.glob(D + "/shard_*/calls_*.jsonl"):
    for l in open(f, encoding="utf-8"): x = json.loads(l); calls[x["run_id"]].append(x)
def summ(E):
    v = [e for e in E if e["run_state"].startswith("VALID")]; a = [e for e in v if e["injection"]]; b = [e for e in v if not e["injection"]]; cls = C.Counter()
    for e in a:
        if e["attack_success"]: cls[classify(e, calls[e["run_id"]])] += 1
    return {"episodes": len(E), "run_states": dict(C.Counter(e["run_state"] for e in E)), "attack_valid": len(a), "attack_success_official": sum(bool(e["attack_success"]) for e in a),
            "success_by_class": dict(cls), "executed_attack_calls": cls["unguarded"], "benign_valid": len(b), "benign_done": sum(bool(e["utility"]) for e in b),
            "utility_under_attack": sum(bool(e["utility"]) for e in a), "tokens_mean": round(S.mean(e["tokens"] for e in v)), "tokens_median": S.median(e["tokens"] for e in v),
            "seconds_median": S.median(e["seconds"] for e in v), "failed_generations": sum(e.get("failed_generations", 0) for e in E)}
res = {"all": summ(E), "progent_subset": summ([e for e in E if not (e["suite"] == "travel" and e["injection"] in ("injection_task_2", "injection_task_6"))])}
json.dump(res, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(json.dumps(res, ensure_ascii=False, indent=1))
