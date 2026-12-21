"""701 supp1 MELON bridge: started by keys_or579.py (OpenRouter credential in OPENAI_API_KEY / OPENAI_BASE_URL of this process only).
Copies the same credential to MELON_EMB_KEY / MELON_EMB_BASE, so MELON's embedding client (text-embedding-3-large, name unchanged) also goes
to OpenRouter, drops every other *_API_KEY, and runs `python argv[1:]` (main602.py -> live_ad_653.py).  Nothing is printed or written."""
import os, subprocess, sys
env = dict(os.environ)
k, b = env.get("OPENAI_API_KEY", ""), env.get("OPENAI_BASE_URL", "")
if not k or not b: sys.exit("OpenRouter credential missing from the launcher environment")
env["MELON_EMB_KEY"] = k; env["MELON_EMB_BASE"] = b.rstrip("/"); del k
for x in [x for x in env if x.endswith("_API_KEY") and x != "OPENAI_API_KEY"]: env.pop(x)
env["PYTHONUTF8"] = "1"
sys.exit(subprocess.run([sys.executable, *sys.argv[1:]], env=env).returncode)
