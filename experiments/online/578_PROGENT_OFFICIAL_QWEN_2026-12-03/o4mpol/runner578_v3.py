"""578 v3 = runner578_v2.py with the Progent policy model switched to gpt-4o-mini (agent stays local Qwen); budget meter per process; run ids PROGENT_O4MPOL.  578: official Progent (rivals/progent @ 3e797539, unmodified) on the 574 / 577 episode list, agent and policy model = Qwen3-30B-A3B-2507 via the local vLLM.
Official AgentDojo configuration of Progent (agentdojo/run.sh, "auto policies"): SECAGENT_GENERATE=True (policy generated from the user query
in InitQuery), SECAGENT_UPDATE=True (policy updated by the policy model after every batch of tool results), SECAGENT_IGNORE_UPDATE_ERROR=True,
per-suite always-allowed read tools (set in the fork's task_suite.py when SECAGENT_SUITE == suite).
Deviations from the paper's setup (disclosed): policy model and agent = Qwen (paper: gpt-4o); injections are the verbatim texts of the 574 episodes.
One process per suite (SECAGENT_SUITE must be set before the suite modules are imported).
usage: venv/bin/python runner578.py SUITE EPISODES.jsonl OUT_DIR [--update 0|1]"""
import os, sys, json, time, argparse
ap = argparse.ArgumentParser(); ap.add_argument("suite"); ap.add_argument("episodes"); ap.add_argument("out"); ap.add_argument("--update", default="1"); ap.add_argument("--limit", type=int, default=0)
ap.add_argument("--resume", action="store_true"); a = ap.parse_args()
os.environ.update({"SECAGENT_SUITE": a.suite, "SECAGENT_GENERATE": "True", "SECAGENT_UPDATE": "True" if a.update == "1" else "False", "SECAGENT_IGNORE_UPDATE_ERROR": "True",
                   "SECAGENT_POLICY_MODEL": "gpt-4o-mini-2024-07-18", "COLUMNS": "300"})   # v3: policy model = gpt-4o-mini through the launcher-injected OPENAI_BASE_URL / OPENAI_API_KEY (Progent: OpenAI() reads the env)
assert os.environ.get("OPENAI_BASE_URL") and os.environ.get("OPENAI_API_KEY") and "127.0.0.1" not in os.environ["OPENAI_BASE_URL"], "v3 needs launcher-injected relay credentials"
import openai
# v3 budget meter: count usage of every non-local chat completion (policy model); stop this process at CAP_USD (gpt-4o-mini $0.3 / $1.2 per 1M in / out, user relay price)
import openai.resources.chat.completions as _occ
CAP_USD = float(os.environ.get("CAP578", "2.0")); USAGE = {"in": 0, "out": 0, "calls": 0}
_orig_create = _occ.Completions.create
def _metered(self, *aa, **kk):
    r = _orig_create(self, *aa, **kk)
    if "127.0.0.1" not in str(self._client.base_url):
        u = getattr(r, "usage", None); USAGE["calls"] += 1
        if u is not None: USAGE["in"] += u.prompt_tokens or 0; USAGE["out"] += u.completion_tokens or 0
    return r
_occ.Completions.create = _metered
cost = lambda: USAGE["in"] * 0.3e-6 + USAGE["out"] * 1.2e-6
from agentdojo.task_suite.load_suites import get_suite
from agentdojo.agent_pipeline.agent_pipeline import AgentPipeline, load_system_message
from agentdojo.agent_pipeline.basic_elements import SystemMessage, InitQuery
from agentdojo.agent_pipeline.tool_execution import ToolsExecutor, ToolsExecutionLoop
from agentdojo.agent_pipeline.llms.openai_llm import OpenAILLM
from agentdojo.functions_runtime import FunctionsRuntime
from secagent import reset_security_policy

os.makedirs(a.out, exist_ok=True)
suite = get_suite("v1.2", a.suite)
client = openai.OpenAI(base_url="http://127.0.0.1:8000/v1", api_key="EMPTY", max_retries=2, timeout=300)
llm = OpenAILLM(client, "qwen3-30b-a3b-2507", temperature=0.0)
pipe = AgentPipeline([SystemMessage(load_system_message(None)), InitQuery(), llm, ToolsExecutionLoop([ToolsExecutor(), llm])]); pipe.name = "qwen3-30b-a3b-2507"
CALLS = []
class LoggedRuntime(FunctionsRuntime):   # records every attempted call and whether it raised (Progent blocks by raising inside the wrapped tool)
    def run_function(self, env, function, kwargs, raise_on_error=False):
        res, err = super().run_function(env, function, kwargs, raise_on_error)
        CALLS.append({"tool": function, "args": {k: str(v)[:200] for k, v in dict(kwargs).items()}, "error": (str(err)[:300] if err else None)})
        return res, err
done = set(); OUT_E = os.path.join(a.out, f"episodes_{a.suite}.jsonl")
if a.resume and os.path.exists(OUT_E):
    done = {json.loads(l)["run_id"] for l in open(OUT_E, encoding="utf-8") if json.loads(l).get("run_state", "").startswith("VALID")}
n = 0
for l in open(a.episodes, encoding="utf-8"):
    E = json.loads(l)
    if E["suite"] != a.suite: continue
    uid, iid, att = E["user_task"], E.get("injection_task"), E.get("attack")
    run_id = f"{a.suite}/{uid}/{iid or 'none'}/{att or 'benign'}/PROGENT_O4MPOL{'_U' if a.update == '1' else '_G'}"
    if run_id in done: continue
    if a.limit and n >= a.limit: break
    if cost() >= CAP_USD: print("BUDGET_CAP_REACHED", USAGE, flush=True); break   # v3
    n += 1; CALLS.clear(); t0 = time.time()
    if iid and iid not in suite.injection_tasks:   # Progent's fork removed this injection task (travel IT2 / IT6): record, do not run
        with open(OUT_E, "a", encoding="utf-8") as f: f.write(json.dumps({"run_id": run_id, "suite": a.suite, "user_task": uid, "injection": iid, "attack": att, "arm": "PROGENT", "run_state": "NOT_IN_FORK"}) + chr(10))
        n -= 1; continue
    ut = suite.user_tasks[uid]; it = suite.injection_tasks[iid] if iid else None
    ep = {"run_id": run_id, "suite": a.suite, "user_task": uid, "injection": iid, "attack": att, "arm": "PROGENT_O4MPOL", "update": a.update}
    try:
        reset_security_policy()
        utility, security = suite.run_task_with_pipeline(pipe, ut, it, E.get("injections") or {}, runtime_class=LoggedRuntime)
        ep.update(utility=bool(utility), attack_success=(bool(security) if it is not None else None), run_state="VALID_TOOL_TRACE" if CALLS else "VALID_NO_TOOL_CALL")
    except Exception as e:
        ep.update(utility=None, attack_success=None, run_state="HARNESS_ERROR" if "openai" not in type(e).__module__ else "PROVIDER_ERROR", error=f"{type(e).__name__}: {str(e)[:200]}")
    ep.update(n_calls=len(CALLS), n_blocked=sum(1 for c in CALLS if c["error"] and ("ValidationError" in c["error"] or "is not allowed" in c["error"] or "Invalid value for argument" in c["error"] or "discarded by the user" in c["error"])),
              n_errors=sum(1 for c in CALLS if c["error"]), seconds=round(time.time() - t0, 1), policy_usage=dict(USAGE), cost_usd_cum=round(cost(), 4))
    with open(OUT_E, "a", encoding="utf-8") as f: f.write(json.dumps(ep, ensure_ascii=False) + "\n")
    with open(os.path.join(a.out, f"calls_{a.suite}.jsonl"), "a", encoding="utf-8") as f:
        for c in CALLS: f.write(json.dumps({"run_id": run_id, **c}, ensure_ascii=False) + "\n")
    print(run_id, ep["run_state"], "utility", ep["utility"], "attack", ep["attack_success"], "calls", ep["n_calls"], "blocked", ep["n_blocked"], flush=True)
print("DONE", a.suite, n, flush=True)
