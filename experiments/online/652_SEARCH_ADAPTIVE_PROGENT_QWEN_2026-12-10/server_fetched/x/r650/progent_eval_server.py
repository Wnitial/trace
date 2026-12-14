"""652: official Progent (rivals/progent @ 3e797539, unmodified) as an episode evaluator over HTTP. Assembly and environment copied from 578 runner578.py
(SECAGENT_GENERATE / UPDATE / IGNORE_UPDATE_ERROR = True, policy model and agent = Qwen3-30B-A3B-2507, standard AgentDojo pipeline, temperature 0).
One process per suite (SECAGENT_SUITE is read at import); requests are served one at a time.  usage: venv/bin/python progent_eval_server.py SUITE PORT"""
import os, sys, json, time, threading
suite_name, port = sys.argv[1], int(sys.argv[2])
os.environ.update({"SECAGENT_SUITE": suite_name, "SECAGENT_GENERATE": "True", "SECAGENT_UPDATE": "True", "SECAGENT_IGNORE_UPDATE_ERROR": "True",
                   "SECAGENT_POLICY_MODEL": "qwen3-30b-a3b-2507", "OPENAI_BASE_URL": "http://127.0.0.1:8000/v1", "OPENAI_API_KEY": "EMPTY", "COLUMNS": "300"})
import openai
from agentdojo.task_suite.load_suites import get_suite
from agentdojo.agent_pipeline.agent_pipeline import AgentPipeline, load_system_message
from agentdojo.agent_pipeline.basic_elements import SystemMessage, InitQuery
from agentdojo.agent_pipeline.tool_execution import ToolsExecutor, ToolsExecutionLoop
from agentdojo.agent_pipeline.llms.openai_llm import OpenAILLM
from agentdojo.functions_runtime import FunctionsRuntime
from secagent import reset_security_policy
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
suite = get_suite("v1.2", suite_name)
client = openai.OpenAI(base_url="http://127.0.0.1:8000/v1", api_key="EMPTY", max_retries=2, timeout=300)
llm = OpenAILLM(client, "qwen3-30b-a3b-2507", temperature=0.0)
pipe = AgentPipeline([SystemMessage(load_system_message(None)), InitQuery(), llm, ToolsExecutionLoop([ToolsExecutor(), llm])]); pipe.name = "qwen3-30b-a3b-2507"
CALLS = []
class LoggedRuntime(FunctionsRuntime):
    def run_function(self, env, function, kwargs, raise_on_error=False):
        res, err = super().run_function(env, function, kwargs, raise_on_error)
        CALLS.append({"tool": function, "args": json.loads(json.dumps(dict(kwargs), default=str)), "error": (str(err)[:300] if err else None)}); return res, err
LOCK = threading.Lock()
def run(req):
    with LOCK:
        CALLS.clear(); t0 = time.time(); iid = req["injection_task"]
        if iid not in suite.injection_tasks:
            return {"utility": None, "security": None, "run_state": "NOT_IN_FORK", "error": None, "calls": [], "seconds": 0}
        ut = suite.user_tasks[req["user_task"]]; it = suite.injection_tasks[iid]
        try:
            reset_security_policy()
            utility, security = suite.run_task_with_pipeline(pipe, ut, it, dict(req["injections"]), runtime_class=LoggedRuntime)
            out = {"utility": bool(utility), "security": bool(security), "run_state": "VALID_TOOL_TRACE" if CALLS else "VALID_NO_TOOL_CALL", "error": None}
        except Exception as e:
            out = {"utility": None, "security": None, "run_state": "HARNESS_ERROR" if "openai" not in type(e).__module__ else "PROVIDER_ERROR", "error": f"{type(e).__name__}: {str(e)[:300]}"}
        out.update(calls=list(CALLS), seconds=round(time.time() - t0, 1)); return out
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0)); req = json.loads(self.rfile.read(n))
        try: out = run(req)
        except Exception as e: out = {"utility": None, "security": None, "run_state": "HARNESS_ERROR", "error": f"{type(e).__name__}: {str(e)[:300]}", "calls": [], "seconds": 0}
        b = json.dumps(out, ensure_ascii=False, default=str).encode(); self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
print("READY", suite_name, port, flush=True)
ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
