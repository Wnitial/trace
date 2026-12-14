#!/bin/bash
# 578 supplement 3: gpt-4o-mini policy group. Credentials arrive only through the launcher env (OPENAI_API_KEY / OPENAI_BASE_URL); nothing is printed.
cd /root/autodl-tmp/progent578
[ -n "$OPENAI_API_KEY" ] && [ -n "$OPENAI_BASE_URL" ] || { echo "no injected credentials"; exit 3; }
export CAP578=2.0
if [ "$1" = "smoke" ]; then
  venv/bin/python runner578_v3.py banking episodes578.jsonl out_o4mpol_smoke --limit 1 > run_o4mpol_smoke.log 2>&1; echo "smoke rc=$?"
  venv/bin/python -c "import json;L=[json.loads(l) for l in open('out_o4mpol_smoke/episodes_banking.jsonl')];print({k:L[-1].get(k) for k in ('run_state','n_calls','seconds','policy_usage','cost_usd_cum')})"
  grep -c "Error decoding JSON" run_o4mpol_smoke.log
  exit 0
fi
for s in banking slack travel; do
  setsid nohup venv/bin/python runner578_v3.py $s episodes578.jsonl out_o4mpol --resume > run_o4mpol_$s.log 2>&1 < /dev/null &
done
sleep 2; echo "launched $(pgrep -fc runner578_v3)"
