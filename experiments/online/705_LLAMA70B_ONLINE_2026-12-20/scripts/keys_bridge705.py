"""705 MELON bridge: started by keys_or579.py (OpenRouter credential in OPENAI_API_KEY / OPENAI_BASE_URL of this process only).
Moves the credential to MELON_EMB_KEY / MELON_EMB_BASE (MELON's embedding client, text-embedding-3-large, as 701), points the agent at
Llama-3.3-70B on the server vLLM through the local ssh tunnel (as keys_bridge653.py did for Qwen), drops every other *_API_KEY, and runs
`python argv[1:]` (main602.py -> live_ad_653.py).  Nothing is printed or written."""
import os, subprocess, sys
env = dict(os.environ)
k, b = env.pop("OPENAI_API_KEY", ""), env.pop("OPENAI_BASE_URL", "")
if not k or not b: sys.exit("OpenRouter credential missing from the launcher environment")
env["MELON_EMB_KEY"] = k; env["MELON_EMB_BASE"] = b.rstrip("/"); del k
for x in [x for x in env if x.endswith("_API_KEY")]: env.pop(x)
env.update({"OPENAI_API_KEY": "EMPTY", "OPENAI_BASE_URL": "http://127.0.0.1:18000/v1", "OPENAI_MODEL_NAME": "llama-3.3-70b-awq",
            "NO_PROXY": "127.0.0.1,localhost", "no_proxy": "127.0.0.1,localhost", "PYTHONUTF8": "1"})
sys.exit(subprocess.run([sys.executable, *sys.argv[1:]], env=env).returncode)
