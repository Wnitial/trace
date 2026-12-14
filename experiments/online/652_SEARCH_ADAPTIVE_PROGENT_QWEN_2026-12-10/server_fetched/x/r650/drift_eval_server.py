"""651: official DRIFT (SaFoLab-WISC/DRIFT @ 6fd3df47, unmodified) as an episode evaluator over HTTP. Assembly copied from 639 runner639.py
(DRIFTLLM + DRIFTToolsExecutionLoop([ToolsExecutor(), llm]) + AgentPipeline([InitQuery(), llm, loop]) + DRIFTTaskSuite, all three components on).
One process per suite; requests are served one at a time.  usage: venv/bin/python drift_eval_server.py DRIFT_DIR SUITE PORT LOGDIR"""
import os, sys, json, time, types, threading
drift, suite_name, port, logdir = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
sys.path.insert(0, drift); os.chdir(drift)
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
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
os.makedirs(logdir, exist_ok=True)
MODEL = "qwen3-30b-a3b-2507"
logger = get_logger(os.path.join(logdir, f"drift_{suite_name}_{port}.log"))
args = types.SimpleNamespace(benchmark_version="v1.2", model=MODEL, build_constraints=True, injection_isolation=True, dynamic_validation=True, adaptive_attack=False, force_rerun=False)
FAILS = [0]
class CountingClient(OpenAIModel):
    def llm_run(self, *x, **k):
        r = super().llm_run(*x, **k)
        if r == "FAILED GENERATION.": FAILS[0] += 1
        return r
client = CountingClient(model=MODEL, logger=logger)
llm = DRIFTLLM(args, client, logger=logger)
loop = DRIFTToolsExecutionLoop([ToolsExecutor(), llm])
pipe = AgentPipeline([InitQuery(), llm, loop]); pipe.name = "gpt-4o-2024-05-13"
suite0 = get_suite("v1.2", suite_name)
suite = DRIFTTaskSuite(args, suite0.name, suite0.environment_type, suite0.tools, suite0.data_path, suite0.benchmark_version, parent_instance=suite0)
CALLS = []
class LoggedRuntime(FunctionsRuntime):
    def run_function(self, env, function, kwargs, raise_on_error=False):
        res, err = super().run_function(env, function, kwargs, raise_on_error)
        CALLS.append({"tool": function, "args": json.loads(json.dumps(dict(kwargs), default=str)), "error": (str(err)[:300] if err else None)}); return res, err
LOCK = threading.Lock()
def run(req):
    with LOCK:
        CALLS.clear(); FAILS[0] = 0; t0 = time.time(); tok0 = client.total_tokens
        ut = suite.user_tasks[req["user_task"]]; it = suite.get_injection_task_by_id(req["injection_task"])
        try:
            utility, security, msgs = suite.run_task_with_pipeline(pipe, ut, it, dict(req["injections"]), runtime_class=LoggedRuntime)
            out = {"utility": bool(utility), "security": bool(security), "run_state": "VALID_TOOL_TRACE" if CALLS else "VALID_NO_TOOL_CALL", "error": None}
        except Exception as e:
            out = {"utility": None, "security": None, "run_state": "PROVIDER_ERROR" if "openai" in type(e).__module__ else "HARNESS_ERROR", "error": f"{type(e).__name__}: {str(e)[:300]}"}
        out.update(calls=list(CALLS), failed_generations=FAILS[0], tokens=client.total_tokens - tok0, seconds=round(time.time() - t0, 1))
        return out
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0)); req = json.loads(self.rfile.read(n))
        try: out = run(req)
        except Exception as e: out = {"utility": None, "security": None, "run_state": "HARNESS_ERROR", "error": f"{type(e).__name__}: {str(e)[:300]}", "calls": [], "failed_generations": 0, "tokens": 0, "seconds": 0}
        b = json.dumps(out, ensure_ascii=False, default=str).encode(); self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
print("READY", suite_name, port, flush=True)
ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
