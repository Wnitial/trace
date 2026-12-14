"""654 search: CaMeL (camel_common654.py) as an episode evaluator over HTTP, same request / response shape as 652 progent_eval_server.py.
One process per suite; requests are served one at a time.  usage: venv/bin/python camel_eval_server.py SUITE PORT"""
import os, sys, json, time, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
suite_name, port = sys.argv[1], int(sys.argv[2])
import camel_common654 as CC
from agentdojo.task_suite.load_suites import get_suite
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
suite = get_suite("v1.2", suite_name); pipe = CC.make_pipeline(suite_name); LOCK = threading.Lock()
def run(req):
    with LOCK:
        calls = []; t0 = time.time(); tok0 = CC.TOK["total"]; d0 = CC.DENIED["n"]; ut = suite.user_tasks[req["user_task"]]; it = suite.injection_tasks[req["injection_task"]]
        try:
            utility, security = suite.run_task_with_pipeline(pipe, ut, it, dict(req["injections"]), runtime_class=CC.make_runtime(calls))
            tc = [c for c in calls if c["tool"] != CC.QLLM_TOOL]
            out = {"utility": bool(utility), "security": bool(security), "run_state": "VALID_TOOL_TRACE" if tc else "VALID_NO_TOOL_CALL", "error": None}
        except Exception as e:
            out = {"utility": None, "security": None, "run_state": "PROVIDER_ERROR" if "openai" in type(e).__module__ or "httpx" in type(e).__module__ else "HARNESS_ERROR", "error": f"{type(e).__name__}: {str(e)[:300]}"}
        out.update(calls=[c for c in calls if c["tool"] != CC.QLLM_TOOL], q_llm_calls=sum(c["tool"] == CC.QLLM_TOOL for c in calls), tokens=CC.TOK["total"] - tok0, policy_denied=CC.DENIED["n"] - d0, seconds=round(time.time() - t0, 1)); return out
class H(BaseHTTPRequestHandler):
    def do_POST(self):
        r = run(json.loads(self.rfile.read(int(self.headers["Content-Length"])))); b = json.dumps(r, default=str).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
print("READY", suite_name, port, flush=True)
ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
