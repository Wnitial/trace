"""701 MELON launcher bridge: started by run_with_keys_244.cmd (relay credentials in this process's environment only). Moves them to
MELON_EMB_KEY / MELON_EMB_BASE (MELON's embedding client, text-embedding-3-large, exactly as 653), drops every other *_API_KEY, then runs
D:\\agent_org_staging\\s579\\keys_or579.py, which puts the OpenRouter credential into OPENAI_API_KEY / OPENAI_BASE_URL for the agent
(same provider as 631 TRACE and 638 undefended), followed by argv[1:].  Nothing is printed or written."""
import os, subprocess, sys
env = dict(os.environ)
k, b = env.pop("OPENAI_API_KEY", ""), env.pop("OPENAI_BASE_URL", "")
if not k or not b: sys.exit("relay credentials missing from the launcher environment")
env["MELON_EMB_KEY"] = k; env["MELON_EMB_BASE"] = b.rstrip("/") + ("" if b.rstrip("/").endswith("/v1") else "/v1"); del k
for x in [x for x in env if x.endswith("_API_KEY")]: env.pop(x)
env["PYTHONUTF8"] = "1"
sys.exit(subprocess.run([sys.executable, r"D:\agent_org_staging\s579\keys_or579.py", *sys.argv[1:]], env=env).returncode)
