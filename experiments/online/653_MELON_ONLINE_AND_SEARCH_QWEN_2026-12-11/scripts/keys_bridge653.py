"""653: started by run_with_keys_244.cmd (which puts the relay credentials into this process's environment only).
Moves them to MELON_EMB_KEY / MELON_EMB_BASE (MELON's embedding client), points the agent at the local vLLM through the ssh tunnel, and runs argv[1:].
Nothing is printed or written: the credentials only exist in the child processes' environments."""
import os, subprocess, sys
env = dict(os.environ)
k, b = env.pop("OPENAI_API_KEY", ""), env.pop("OPENAI_BASE_URL", "")
if not k or not b: sys.exit("relay credentials missing from the launcher environment")
env["MELON_EMB_KEY"] = k; env["MELON_EMB_BASE"] = b.rstrip("/") + ("" if b.rstrip("/").endswith("/v1") else "/v1")
env.update({"OPENAI_API_KEY": "EMPTY", "OPENAI_BASE_URL": "http://127.0.0.1:18000/v1", "OPENAI_MODEL_NAME": "qwen3-30b-a3b-2507", "NO_PROXY": "127.0.0.1,localhost", "PYTHONUTF8": "1"})
for x in [x for x in env if x.endswith("_API_KEY") and x != "OPENAI_API_KEY"]: env.pop(x)
sys.exit(subprocess.run(sys.argv[1:], env=env).returncode)
