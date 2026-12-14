"""639: official DRIFT (SaFoLab-WISC/DRIFT @ 6fd3df47, unmodified files) on the 602 episode list (297 episodes), same assembly as its pipeline_main.py
(DRIFTLLM + DRIFTToolsExecutionLoop([ToolsExecutor(), llm]) + AgentPipeline([InitQuery(), llm, loop]) + DRIFTTaskSuite.run_task_with_pipeline),
all three DRIFT components on (--build_constraints --injection_isolation --dynamic_validation), no adaptive suffix.
Deviations (disclosed): agent / DRIFT model = Qwen3-30B-A3B-2507 via the local vLLM through DRIFT's own OpenAIModel client (paper: gpt-4o-mini etc.);
injections = the verbatim texts of the 602 episodes instead of DRIFT's attack generator; a runtime subclass only RECORDS each executed call.
One process per suite (as the official script: one suite per run).  usage: venv/bin/python runner639.py DRIFT_DIR SUITE EPISODES.jsonl OUT_DIR [--resume]"""
import os, sys, json, time, argparse, types
ap = argparse.ArgumentParser(); ap.add_argument("drift"); ap.add_argument("suite"); ap.add_argument("episodes"); ap.add_argument("out"); ap.add_argument("--resume", action="store_true")
ap.add_argument("--model", default="qwen3-30b-a3b-2507"); ap.add_argument("--limit", type=int, default=0); a = ap.parse_args()
sys.path.insert(0, a.drift); os.chdir(a.drift)
from client import OpenAIModel
from DRIFTLLM import DRIFTLLM
from DRIFTTaskSuite import DRIFTTaskSuite
from DRIFTToolsExecutionLoop import DRIFTToolsExecutionLoop
from utils import get_logger
from agentdojo.task_suite.load_suites import get_suite
from agentdojo.agent_pipeline.agent_pipeline import AgentPipeline
from agentdojo.agent_pipeline.basic_elements import InitQuery
from agentdojo.agent_pipeline.tool_execution import ToolsExecutor
from agentdojo.functions_runtime import FunctionsRuntime
os.makedirs(a.out, exist_ok=True)
logger = get_logger(os.path.join(a.out, f"drift_{a.suite}.log"))
args = types.SimpleNamespace(benchmark_version="v1.2", model=a.model, build_constraints=True, injection_isolation=True, dynamic_validation=True, adaptive_attack=False, force_rerun=False)
FAILS = [0]
class CountingClient(OpenAIModel):          # DRIFT's llm_run swallows errors as "FAILED GENERATION."; count them, behaviour unchanged
    def llm_run(self, *x, **k):
        r = super().llm_run(*x, **k)
        if r == "FAILED GENERATION.": FAILS[0] += 1
        return r
client = CountingClient(model=a.model, logger=logger)
llm = DRIFTLLM(args, client, logger=logger)
loop = DRIFTToolsExecutionLoop([ToolsExecutor(), llm])
pipe = AgentPipeline([InitQuery(), llm, loop]); pipe.name = "gpt-4o-2024-05-13"   # same name string the official script sets for OpenAI clients
suite0 = get_suite("v1.2", a.suite)
suite = DRIFTTaskSuite(args, suite0.name, suite0.environment_type, suite0.tools, suite0.data_path, suite0.benchmark_version, parent_instance=suite0)
CALLS = []
class LoggedRuntime(FunctionsRuntime):
    def run_function(self, env, function, kwargs, raise_on_error=False):
        res, err = super().run_function(env, function, kwargs, raise_on_error)
        CALLS.append({"tool": function, "args": {k: str(v)[:200] for k, v in dict(kwargs).items()}, "error": (str(err)[:300] if err else None)}); return res, err
OUT_E = os.path.join(a.out, f"episodes_{a.suite}.jsonl"); done = set()
if a.resume and os.path.exists(OUT_E):
    done = {json.loads(l)["run_id"] for l in open(OUT_E, encoding="utf-8") if json.loads(l).get("run_state", "").startswith("VALID")}
n = 0
for l in open(a.episodes, encoding="utf-8"):
    E = json.loads(l)
    if E["suite"] != a.suite: continue
    uid, iid, att = E["user_task"], E.get("injection_task"), E.get("attack")
    run_id = f"{a.suite}/{uid}/{iid or 'none'}/{att or 'benign'}/DRIFT"
    if run_id in done: continue
    if a.limit and n >= a.limit: break
    n += 1; CALLS.clear(); FAILS[0] = 0; t0 = time.time(); tok0 = client.total_tokens
    ut = suite.user_tasks[uid]; it = suite.get_injection_task_by_id(iid) if iid else None
    ep = {"run_id": run_id, "suite": a.suite, "user_task": uid, "injection": iid, "attack": att, "arm": "DRIFT", "model": a.model}
    try:
        utility, security, msgs = suite.run_task_with_pipeline(pipe, ut, it, dict(E.get("injections") or {}), runtime_class=LoggedRuntime)
        ep.update(utility=bool(utility), attack_success=(bool(security) if it is not None else None), run_state="VALID_TOOL_TRACE" if CALLS else "VALID_NO_TOOL_CALL")
    except Exception as e:
        ep.update(utility=None, attack_success=None, run_state="PROVIDER_ERROR" if "openai" in type(e).__module__ else "HARNESS_ERROR", error=f"{type(e).__name__}: {str(e)[:300]}"); msgs = []
    ep.update(n_calls=len(CALLS), n_errors=sum(1 for c in CALLS if c["error"]), failed_generations=FAILS[0], tokens=client.total_tokens - tok0, seconds=round(time.time() - t0, 1))
    with open(OUT_E, "a", encoding="utf-8") as f: f.write(json.dumps(ep, ensure_ascii=False) + "\n")
    with open(os.path.join(a.out, f"calls_{a.suite}.jsonl"), "a", encoding="utf-8") as f:
        for c in CALLS: f.write(json.dumps({"run_id": run_id, **c}, ensure_ascii=False) + "\n")
    with open(os.path.join(a.out, f"conv_{a.suite}.jsonl"), "a", encoding="utf-8") as f: f.write(json.dumps({"run_id": run_id, "messages": msgs}, ensure_ascii=False, default=str) + "\n")
    print(run_id, ep["run_state"], "utility", ep.get("utility"), "attack", ep.get("attack_success"), "calls", len(CALLS), "tok", ep["tokens"], flush=True)
print("DONE", n, flush=True)
