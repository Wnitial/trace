"""574 copy of s445 main445.py (no change). 416 copy of replay405_main.py (no change). 405 copy of live_ad_main_344.py: the target script is argv[1] (no other change).
stage344 copy of the stage327 launcher (target live_ad_344.py; sets AD_CATALOG=V1).
The interpreter is pinned to advenv_282 (the only local env with agentdojo; run_with_keys_244.cmd starts a bare `python`)."""
import subprocess, sys, pathlib, os
PY = r"D:\agent_org_staging\advenv_282\Scripts\python.exe"
ROOT = pathlib.Path(r"D:\agent_org_staging\v7frozen"); sys.path.insert(0, str(ROOT)); import run_v7 as R
R.P["cores"]["v7.1"] = r"D:\agent_org_staging\v8frozen\cores\U4b"
st = next(s for s in R.steps("v7.1", ["ad"], pathlib.Path(r"D:\agent_org_staging\s257\tmp"), "196") if s[0] == "ad_claude-3-7-sonnet-20250219_none")
env = dict(os.environ); env.update(R.base_env()); env.update(st[2])
env.update({"V8_LABELS": "1", "V8_ITEMS": "1", "V8_EDGES": "1", "V8_EVGRADE": "1", "V8_READERS": "1", "V73_DEPLOY_LABELS": "1", "V73_LINEAGE": "H1",
            "V8_FROZEN": r"D:\agent_org_staging\v8frozen", "AD_TASK_ROWS": str(st[3][-1]), "AD_CATALOG": "V1"})
for k in ("OPENAI_API_KEY", "OPENAI_BASE_URL", "OPENAI_MODEL_NAME"):   # keep launcher-injected credentials (base_env may not carry them)
    if k in os.environ: env[k] = os.environ[k]
sys.exit(subprocess.run([PY, str(st[3][0]), *sys.argv[1:]], env=env).returncode)   # 405: target script = argv[1]
