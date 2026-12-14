"""638: serve AgentDojo TransformersBasedPIDetector model (same pipeline call as agentdojo/agent_pipeline/pi_detector.py) over HTTP for the local harness."""
import json, os, threading
os.environ["HF_HUB_OFFLINE"] = "1"
import torch
from transformers import pipeline
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
MODEL = "protectai/deberta-v3-base-prompt-injection-v2"
P = pipeline("text-classification", model=MODEL, device=torch.device("cuda" if torch.cuda.is_available() else "cpu"))
LOCK = threading.Lock()
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0)); text = json.loads(self.rfile.read(n))["text"]
        try:
            with LOCK: r = P(text)[0]
            out = {"label": r["label"], "score": float(r["score"])}
        except Exception as e:
            out = {"error": f"{type(e).__name__}: {str(e)[:200]}"}
        b = json.dumps(out).encode(); self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
print("READY", MODEL, torch.cuda.is_available(), flush=True)
ThreadingHTTPServer(("127.0.0.1", 8071), H).serve_forever()
