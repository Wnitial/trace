#!/bin/bash
# status logger only (no shutdown)
while true; do
  n=$(cat out_o4mpol/shard*/episodes_*.jsonl 2>/dev/null | wc -l)
  c=$(cat out_o4mpol/shard*/episodes_*.jsonl 2>/dev/null | venv/bin/python -c "import sys,json,collections as C;d=C.defaultdict(float)
for l in sys.stdin:
  x=json.loads(l); d[x[\"run_id\"].split(\"/\")[0]]=max(d[x[\"run_id\"].split(\"/\")[0]],0)
print(0)" 2>/dev/null)
  echo "$(date +%F_%T) o4m_done=$n procs=$(pgrep -fc runner578_v3) qwen_procs=$(pgrep -fc runner578_v2)" >> status_o4m.log
  sleep 300
done
