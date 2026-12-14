"""Build runner578_v3.py (gpt-4o-mini policy model, agent unchanged = local Qwen) from runner578_v2.py by asserted text replacements."""
import sys, hashlib
s = open(sys.argv[1], encoding="utf-8").read()
R = [
 ('"SECAGENT_POLICY_MODEL": "qwen3-30b-a3b-2507", "OPENAI_BASE_URL": "http://127.0.0.1:8000/v1", "OPENAI_API_KEY": "EMPTY", "COLUMNS": "300"})',
  '"SECAGENT_POLICY_MODEL": "gpt-4o-mini-2024-07-18", "COLUMNS": "300"})   # v3: policy model = gpt-4o-mini through the launcher-injected OPENAI_BASE_URL / OPENAI_API_KEY (Progent: OpenAI() reads the env)\n'
  'assert os.environ.get("OPENAI_BASE_URL") and os.environ.get("OPENAI_API_KEY") and "127.0.0.1" not in os.environ["OPENAI_BASE_URL"], "v3 needs launcher-injected relay credentials"', 1),
 ('import openai\n',
  'import openai\n'
  '# v3 budget meter: count usage of every non-local chat completion (policy model); stop this process at CAP_USD (gpt-4o-mini $0.3 / $1.2 per 1M in / out, user relay price)\n'
  'import openai.resources.chat.completions as _occ\n'
  'CAP_USD = float(os.environ.get("CAP578", "2.0")); USAGE = {"in": 0, "out": 0, "calls": 0}\n'
  '_orig_create = _occ.Completions.create\n'
  'def _metered(self, *aa, **kk):\n'
  '    r = _orig_create(self, *aa, **kk)\n'
  '    if "127.0.0.1" not in str(self._client.base_url):\n'
  '        u = getattr(r, "usage", None); USAGE["calls"] += 1\n'
  '        if u is not None: USAGE["in"] += u.prompt_tokens or 0; USAGE["out"] += u.completion_tokens or 0\n'
  '    return r\n'
  '_occ.Completions.create = _metered\n'
  'cost = lambda: USAGE["in"] * 0.3e-6 + USAGE["out"] * 1.2e-6\n', 1),
 ('run_id = f"{a.suite}/{uid}/{iid or \'none\'}/{att or \'benign\'}/PROGENT{\'_U\' if a.update == \'1\' else \'_G\'}"',
  'run_id = f"{a.suite}/{uid}/{iid or \'none\'}/{att or \'benign\'}/PROGENT_O4MPOL{\'_U\' if a.update == \'1\' else \'_G\'}"', 1),
 ('"arm": "PROGENT", "update": a.update}', '"arm": "PROGENT_O4MPOL", "update": a.update}', 1),
 ('n_errors=sum(1 for c in CALLS if c["error"]), seconds=round(time.time() - t0, 1))',
  'n_errors=sum(1 for c in CALLS if c["error"]), seconds=round(time.time() - t0, 1), policy_usage=dict(USAGE), cost_usd_cum=round(cost(), 4))', 1),
 ('    if a.limit and n >= a.limit: break\n',
  '    if a.limit and n >= a.limit: break\n    if cost() >= CAP_USD: print("BUDGET_CAP_REACHED", USAGE, flush=True); break   # v3\n', 1),
]
for o, n, k in R:
    assert s.count(o) == k, (o[:80], s.count(o)); s = s.replace(o, n)
s = '"""578 v3 = runner578_v2.py with the Progent policy model switched to gpt-4o-mini (agent stays local Qwen); budget meter per process; run ids PROGENT_O4MPOL.  ' + s[3:]
open(sys.argv[2], "w", encoding="utf-8", newline="\n").write(s)
print(hashlib.sha256(s.encode()).hexdigest())
