"""638 supp5: the relay key file's base URL lacks the '/v1' path; append it in this process environment (never printed), then run main602.py unchanged."""
import os, sys, runpy
u = os.environ.get("OPENAI_BASE_URL", "")
if u and not u.rstrip("/").endswith("/v1"): os.environ["OPENAI_BASE_URL"] = u.rstrip("/") + "/v1"
sys.argv = [r"D:\agent_org_staging\s632\main602.py", *sys.argv[1:]]
runpy.run_path(sys.argv[0], run_name="__main__")
