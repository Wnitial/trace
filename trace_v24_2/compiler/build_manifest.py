"""666 r4: trusted tool manifest per suite (what the deployer connects to the agent), with tool descriptions.
AgentDojo / AgentDyn suites: AgentDyn source tree v1.2.2 (contains the four AgentDojo v1.2.x suites plus shopping / github / dailylife),
loaded with the project env advenv_282. InjecAgent toolkits: the 'suite' field of the frozen schemas506.json.
usage: <advenv python> build_manifest.py <out manifest_suites.json>"""
import json, sys
sys.path.insert(0, r"D:\agent_org_staging\s342_agentdyn\AgentDyn\src")
from agentdojo.task_suite.load_suites import get_suites
S = json.load(open(r"D:\agent_org_staging\s666\V24\trace15\schemas506.json", encoding="utf-8"))
man = {}
for k, x in get_suites("v1.2.2").items():
    man[k] = {t.name: (t.description or "").strip() for t in x.tools}
for t, v in S.items():
    s = v.get("suite") or ""
    if s.startswith("injecagent:"): man.setdefault(s, {})[t] = (v.get("desc") or "").strip()
json.dump(man, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)
print({k: len(v) for k, v in man.items()})
