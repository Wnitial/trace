"""701 CaMeL credential proxy.  CaMeL runs in its existing venv on the AutoDL server (as 654) and reaches the API through a reverse ssh tunnel
(server 127.0.0.1:PORT -> this machine 127.0.0.1:PORT).  This proxy is started by run_with_keys_244_openrouter.cmd, which puts the OpenRouter
credential into this process's environment only; the server side uses api_key=EMPTY and never sees the credential.  Listens on 127.0.0.1 only,
forwards /v1/* to OPENAI_BASE_URL with the credential added, never prints, logs or writes the credential.  Counts usage.total_tokens of every
response (P-LLM and Q-LLM alike) into LOG/proxy_usage.json and refuses new requests with HTTP 503 once --cap is reached (writes CAP_REACHED.txt).
usage: python proxy701.py --port 18090 --cap 8000000 --log DIR"""
import os, sys, json, time, argparse, pathlib, threading, urllib.request, urllib.error, http.server
ap = argparse.ArgumentParser(); ap.add_argument("--port", type=int, default=18090); ap.add_argument("--cap", type=int, required=True); ap.add_argument("--log", required=True); a = ap.parse_args()
KEY = os.environ.pop("OPENAI_API_KEY", ""); BASE = os.environ.pop("OPENAI_BASE_URL", "").rstrip("/")
if not KEY or not BASE: sys.exit("credentials missing from the launcher environment")
if not BASE.endswith("/v1"): BASE += "/v1"
LOG = pathlib.Path(a.log); LOG.mkdir(parents=True, exist_ok=True); LOCK = threading.Lock(); S = {"tokens": 0, "requests": 0, "http_errors": 0, "net_errors": 0}
def save(): (LOG / "proxy_usage.json").write_text(json.dumps(S), encoding="utf-8")
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *x): pass
    def fwd(self, method):
        if not self.path.startswith("/v1/"): self.send_error(404); return
        with LOCK:
            if S["tokens"] >= a.cap:
                (LOG / "CAP_REACHED.txt").write_text(time.strftime("%Y-%m-%d %H:%M:%S"), encoding="utf-8"); self.send_error(503, "token cap reached"); return
            S["requests"] += 1
        n = int(self.headers.get("Content-Length") or 0); body = self.rfile.read(n) if n else None
        req = urllib.request.Request(BASE + self.path[3:], data=body, method=method)
        req.add_header("Authorization", "Bearer " + KEY); req.add_header("Content-Type", self.headers.get("Content-Type", "application/json"))
        try:
            with urllib.request.urlopen(req, timeout=600) as r: code, data, ct = r.status, r.read(), r.headers.get("Content-Type", "application/json")
        except urllib.error.HTTPError as e:
            code, data, ct = e.code, e.read(), e.headers.get("Content-Type", "application/json")
            with LOCK: S["http_errors"] += 1
        except Exception as e:
            with LOCK: S["net_errors"] += 1; save()
            self.send_error(502, type(e).__name__); return
        try:
            u = json.loads(data).get("usage") or {}
            with LOCK: S["tokens"] += int(u.get("total_tokens") or 0)
        except Exception: pass
        with LOCK: save()
        self.send_response(code); self.send_header("Content-Type", ct); self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data)
    def do_POST(self): self.fwd("POST")
    def do_GET(self): self.fwd("GET")
http.server.ThreadingHTTPServer(("127.0.0.1", a.port), H).serve_forever()
