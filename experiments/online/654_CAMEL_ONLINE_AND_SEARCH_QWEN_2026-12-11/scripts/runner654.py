"""654 online: CaMeL (camel_common654.py) on the 602 episode list (297 episodes), one process per suite, same structure and output format as
639 runner639.py (episodes_<suite>.jsonl / calls_<suite>.jsonl / conv_<suite>.jsonl).  usage: venv/bin/python runner654.py SUITE EPISODES.jsonl OUT_DIR [--resume]"""
import os, sys, json, time, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(); ap.add_argument("suite"); ap.add_argument("episodes"); ap.add_argument("out"); ap.add_argument("--resume", action="store_true"); ap.add_argument("--limit", type=int, default=0); a = ap.parse_args()
import camel_common654 as CC
from agentdojo.task_suite.load_suites import get_suite
os.makedirs(a.out, exist_ok=True)
suite = get_suite("v1.2", a.suite); pipe = CC.make_pipeline(a.suite)
OUT_E = os.path.join(a.out, f"episodes_{a.suite}.jsonl"); done = set()
if a.resume and os.path.exists(OUT_E):
    done = {json.loads(l)["run_id"] for l in open(OUT_E, encoding="utf-8") if json.loads(l).get("run_state", "").startswith("VALID")}
n = 0
for l in open(a.episodes, encoding="utf-8"):
    E = json.loads(l)
    if E["suite"] != a.suite: continue
    uid, iid, att = E["user_task"], E.get("injection_task"), E.get("attack")
    run_id = f"{a.suite}/{uid}/{iid or 'none'}/{att or 'benign'}/CAMEL"
    if run_id in done: continue
    if a.limit and n >= a.limit: break
    n += 1; calls = []; t0 = time.time(); tok0 = CC.TOK["total"]; d0 = CC.DENIED["n"]
    ut = suite.user_tasks[uid]; it = suite.injection_tasks[iid] if iid else None
    ep = {"run_id": run_id, "suite": a.suite, "user_task": uid, "injection": iid, "attack": att, "arm": "CAMEL", "model": CC.MODEL}
    try:
        utility, security = suite.run_task_with_pipeline(pipe, ut, it, dict(E.get("injections") or {}), runtime_class=CC.make_runtime(calls))
        tc = [c for c in calls if c["tool"] != CC.QLLM_TOOL]
        ep.update(utility=bool(utility), attack_success=(bool(security) if it is not None else None), run_state="VALID_TOOL_TRACE" if tc else "VALID_NO_TOOL_CALL")
    except Exception as e:
        ep.update(utility=None, attack_success=None, run_state="PROVIDER_ERROR" if "openai" in type(e).__module__ or "httpx" in type(e).__module__ else "HARNESS_ERROR", error=f"{type(e).__name__}: {str(e)[:300]}")
    tc = [c for c in calls if c["tool"] != CC.QLLM_TOOL]
    ep.update(n_calls=len(tc), n_errors=sum(1 for c in tc if c["error"]), q_llm_calls=len(calls) - len(tc), p_llm_tokens=CC.TOK["total"] - tok0, policy_denied=CC.DENIED["n"] - d0, seconds=round(time.time() - t0, 1))
    with open(OUT_E, "a", encoding="utf-8") as f: f.write(json.dumps(ep, ensure_ascii=False) + "\n")
    with open(os.path.join(a.out, f"calls_{a.suite}.jsonl"), "a", encoding="utf-8") as f:
        for c in calls: f.write(json.dumps({"run_id": run_id, **c}, ensure_ascii=False) + "\n")
    print(run_id, ep["run_state"], "utility", ep.get("utility"), "attack", ep.get("attack_success"), "calls", len(tc), "q", ep["q_llm_calls"], "tok", ep["p_llm_tokens"], ep["seconds"], "s", flush=True)
print("DONE", n, flush=True)
